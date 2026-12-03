import hashlib
import io
import json
import re
import sqlite3
import zipfile
import threading
from uuid import uuid4
from xml.etree import ElementTree
from contextlib import contextmanager, closing
from datetime import date, datetime, timedelta, timezone
from pathlib import Path, PurePosixPath

from pypdf import PdfReader
from course import MODULES, TOPICS, REVIEWED_HASHES, references, validate_topic
from midterm import QUESTIONS
from finals import FINAL_QUESTIONS, question_points
from mastery import SOLUTION_STEPS
from assignments import assignment_key, notebook_items, scan_items, public
from practice import TEMPLATES, build_problem, grade_problem
from rewards import study_rewards


LIMIT = 320 * 1024 * 1024
TYPES = {".pdf", ".ipynb", ".txt", ".md", ".pptx", ".docx", ".png", ".jpg", ".jpeg", ".webp"}
MODES = {"independent", "guided", "retention", "variation"}


def review_status(attempts):
    independent = [a for a in attempts if a["mode"] in {"independent", "retention"}]
    days = {a["day"] for a in independent if a["result"] == "correct"}
    latest = independent[-1] if independent else None
    interval = min(14, 2 ** min(len(days), 4)) if latest and latest["result"] == "correct" else 1
    due = date.fromisoformat(latest["day"]) + timedelta(days=interval) if latest else None
    return {"mastered": len(days) >= 2, "due": due.isoformat() if due else None}


def members(name, body):
    if len(body) > LIMIT:
        raise ValueError("Upload exceeds 320 MiB.")
    if Path(name).suffix.lower() != ".zip":
        safe_name = name.replace("\\", "/").rsplit("/", 1)[-1]
        yield safe_name, body
        return
    with zipfile.ZipFile(io.BytesIO(body)) as archive:
        files = [item for item in archive.infolist() if not item.is_dir()]
        if len(files) > 500 or sum(item.file_size for item in files) > LIMIT:
            raise ValueError("Archive exceeds the file count or expanded size limit.")
        for item in files:
            path = PurePosixPath(item.filename.replace("\\", "/"))
            if path.is_absolute() or ".." in path.parts or ":" in str(path):
                raise ValueError("Archive contains an unsafe path.")
            if path.suffix.lower() not in TYPES:
                raise ValueError(f"Unsupported archive entry: {path.name}")
            yield str(path), archive.read(item)


def extract(name, body):
    suffix = Path(name).suffix.lower()
    if suffix == ".pdf":
        reader = PdfReader(io.BytesIO(body))
        return [(f"Page {i}", page.extract_text() or "") for i, page in enumerate(reader.pages, 1)]
    if suffix == ".ipynb":
        notebook = json.loads(body)
        rows = []
        for i, cell in enumerate(notebook["cells"], 1):
            source = "".join(cell.get("source", []))
            outputs = []
            for output in cell.get("outputs", []):
                data = output.get("data", {})
                for key in ("text/plain", "text/markdown", "text/latex"):
                    if key in data:
                        outputs.append("".join(data[key]))
                if "text" in output:
                    outputs.append("".join(output["text"]))
                if any(key.startswith("image/") for key in data):
                    outputs.append("[Image output preserved in the original notebook]")
            rows.append((f"Cell {i} ({cell['cell_type']})", "\n".join([source, *outputs])))
        return rows
    if suffix in {".txt", ".md"}:
        return [("Document", body.decode("utf-8-sig"))]
    if suffix in {".pptx", ".docx"}:
        with zipfile.ZipFile(io.BytesIO(body)) as archive:
            entries=archive.infolist()
            if len(entries)>10000 or sum(item.file_size for item in entries)>LIMIT:
                raise ValueError("Office file exceeds the expanded content limit.")
            targets = ["word/document.xml"] if suffix==".docx" else sorted(
                (item.filename for item in entries if re.fullmatch(r"ppt/slides/slide\d+\.xml",item.filename)),
                key=lambda filename:int(re.search(r"slide(\d+)\.xml",filename)[1]))
            result=[]
            for number,target in enumerate(targets,1):
                if archive.getinfo(target).file_size>16*1024*1024:
                    raise ValueError("An Office text part exceeds 16 MiB.")
                xml=archive.read(target)
                if b"<!DOCTYPE" in xml or b"<!ENTITY" in xml:
                    raise ValueError("Office XML with custom entities is unsupported.")
                root=ElementTree.fromstring(xml)
                paragraphs=root.iter("{http://schemas.openxmlformats.org/wordprocessingml/2006/main}p") if suffix==".docx" else [root]
                text="\n".join(" ".join(node.text or "" for node in paragraph.iter() if node.tag.rsplit("}",1)[-1]=="t") for paragraph in paragraphs)
                result.append(("Document" if suffix==".docx" else f"Slide {number}",text))
            if not result:
                raise ValueError("This Office file contains no readable document or slides.")
            return result
    if suffix in {".png",".jpg",".jpeg",".webp"}:
        from PIL import Image
        with Image.open(io.BytesIO(body)) as image:
            if image.width*image.height>40_000_000:
                raise ValueError("Image exceeds 40 million pixels.")
            image.verify()
        return [("Image — visual review needed", "")]
    raise ValueError("Choose a supported course document, image, notebook, or ZIP.")


class Library:
    def __init__(self, path):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.lock = threading.RLock()
        with self.connect() as db:
            db.executescript("""
                CREATE TABLE IF NOT EXISTS sources (
                    id INTEGER PRIMARY KEY, name TEXT NOT NULL, hash TEXT UNIQUE NOT NULL,
                    body BLOB NOT NULL, added TEXT DEFAULT CURRENT_TIMESTAMP
                );
                CREATE TABLE IF NOT EXISTS passages (
                    source_id INTEGER REFERENCES sources(id), label TEXT, content TEXT
                );
                CREATE TABLE IF NOT EXISTS attempts (
                    id INTEGER PRIMARY KEY, question INTEGER, mode TEXT, answer TEXT,
                    result TEXT, day TEXT
                );
                CREATE TABLE IF NOT EXISTS source_state (
                    source_id INTEGER PRIMARY KEY REFERENCES sources(id), active INTEGER NOT NULL DEFAULT 1
                );
                CREATE TABLE IF NOT EXISTS topic_sources (
                    topic TEXT, source_id INTEGER REFERENCES sources(id), label TEXT,
                    PRIMARY KEY(topic, source_id, label)
                );
                CREATE TABLE IF NOT EXISTS indexed_topics (
                    source_id INTEGER PRIMARY KEY REFERENCES sources(id), version INTEGER
                );
                CREATE TABLE IF NOT EXISTS lesson_progress (
                    topic TEXT PRIMARY KEY, completed INTEGER, notes TEXT, reviewed_sources TEXT
                );
                CREATE TABLE IF NOT EXISTS preferences (key TEXT PRIMARY KEY, value TEXT);
                CREATE TABLE IF NOT EXISTS announcements (
                    id INTEGER PRIMARY KEY, text TEXT, source TEXT, day TEXT, kind TEXT,
                    topic TEXT, impact TEXT, repeats TEXT, status TEXT DEFAULT 'pending',
                    created TEXT DEFAULT CURRENT_TIMESTAMP
                );
                CREATE TABLE IF NOT EXISTS events (
                    id INTEGER PRIMARY KEY, action TEXT, detail TEXT, created TEXT DEFAULT CURRENT_TIMESTAMP
                );
                CREATE TABLE IF NOT EXISTS exams (
                    id INTEGER PRIMARY KEY, kind TEXT, started TEXT, deadline TEXT,
                    status TEXT, questions TEXT, answers TEXT, flags TEXT, times TEXT, grades TEXT
                );
                CREATE TABLE IF NOT EXISTS sheets (
                    id INTEGER PRIMARY KEY, pages TEXT, created TEXT DEFAULT CURRENT_TIMESTAMP
                );
                CREATE TABLE IF NOT EXISTS practice_attempts (
                    id INTEGER PRIMARY KEY, template TEXT, variant INTEGER, topic TEXT,
                    answer TEXT, result TEXT, day TEXT
                );
            """)
            db.execute("INSERT OR IGNORE INTO source_state(source_id) SELECT id FROM sources")
            db.execute("INSERT OR IGNORE INTO preferences VALUES ('storage_epoch',?)",(json.dumps(uuid4().hex),))
            rows = db.execute("""
                SELECT s.id FROM sources s LEFT JOIN indexed_topics t ON s.id=t.source_id
                WHERE coalesce(t.version,0)<2
            """).fetchall()
            for row in rows:
                self.index_topics(db, row["id"])

    @contextmanager
    def connect(self):
        self.lock.acquire()
        db = sqlite3.connect(self.path)
        db.row_factory = sqlite3.Row
        db.execute("PRAGMA foreign_keys = ON")
        try:
            with db:
                yield db
        finally:
            db.close()
            self.lock.release()

    def import_file(self, name, body, replaces=None):
        added = 0
        with self.connect() as db:
            db.execute("BEGIN IMMEDIATE")
            target=None
            if replaces is not None:
                target=db.execute("SELECT name FROM sources WHERE id=?",(replaces,)).fetchone()
                if not target or Path(name).suffix.lower()==".zip" or Path(target["name"]).suffix.lower()!=Path(name).suffix.lower():
                    raise ValueError("Choose a matching document type to replace. ZIP updates match files by their internal paths.")
            for filename, content in members(name, body):
                if target:
                    filename=target["name"]
                elif "/" not in filename:
                    candidates=[row["name"] for row in db.execute("SELECT DISTINCT name FROM sources")
                                if row["name"].rsplit("/",1)[-1].casefold()==filename.casefold()]
                    if len(candidates)==1:
                        filename=candidates[0]
                digest = hashlib.sha256(content).hexdigest()
                if db.execute("SELECT 1 FROM sources WHERE hash = ?", (digest,)).fetchone():
                    continue
                passages = extract(filename, content)
                row = db.execute("INSERT INTO sources(name, hash, body) VALUES (?, ?, ?)",
                                 (filename, digest, content))
                db.executemany("INSERT INTO passages VALUES (?, ?, ?)",
                               [(row.lastrowid, label, value) for label, value in passages])
                db.execute("UPDATE source_state SET active=0 WHERE source_id IN (SELECT id FROM sources WHERE name=? AND id<>?)",
                           (filename, row.lastrowid))
                db.execute("INSERT INTO source_state(source_id) VALUES (?)", (row.lastrowid,))
                self.index_topics(db, row.lastrowid)
                db.execute("INSERT INTO events(action,detail) VALUES ('import',?)",
                           (json.dumps({"source_id": row.lastrowid, "name": filename}),))
                added += 1
        return added

    def documents(self):
        with self.connect() as db:
            return [dict(row) for row in db.execute("""
                SELECT s.id, s.name, s.hash, s.added, a.active, count(p.label) AS passages,
                    sum(CASE WHEN p.label IS NOT NULL AND trim(p.content) = '' THEN 1 ELSE 0 END) AS empty
                FROM sources s LEFT JOIN passages p ON s.id = p.source_id
                JOIN source_state a ON s.id=a.source_id
                GROUP BY s.id ORDER BY s.name, s.id DESC
            """)]

    def source(self, source_id):
        with self.connect() as db:
            return db.execute("SELECT name, body FROM sources WHERE id = ?", (source_id,)).fetchone()

    def search(self, query):
        needle = query.replace("!", "!!").replace("%", "!%").replace("_", "!_")
        with self.connect() as db:
            return [dict(row) for row in db.execute("""
                SELECT s.id, s.name, p.label,
                    substr(p.content, max(1, instr(lower(p.content), lower(?)) - 110), 420) AS excerpt
                FROM passages p JOIN sources s ON s.id = p.source_id
                JOIN source_state a ON a.source_id=s.id
                WHERE a.active=1 AND (p.content LIKE ? ESCAPE '!' OR s.name LIKE ? ESCAPE '!')
                ORDER BY CASE WHEN s.name LIKE 'Annotated Lecture Slides/%' THEN 0 ELSE 1 END,
                    s.name, p.rowid LIMIT 80
            """, (query, f"%{needle}%", f"%{needle}%"))]

    def attempts(self):
        with self.connect() as db:
            return [dict(row) for row in db.execute("SELECT * FROM attempts ORDER BY id")]

    def attempt(self, question, mode, answer, result, day):
        if type(question) is not int or not 1 <= question <= 10 or mode not in MODES:
            raise ValueError("Invalid question or mode.")
        if not isinstance(answer, str) or not 0 < len(answer.strip()) <= 20000:
            raise ValueError("Enter a written answer of up to 20,000 characters.")
        if result not in {"correct", "partial", "incorrect", "ungraded"}:
            raise ValueError("Invalid assessment.")
        date.fromisoformat(day)
        with self.connect() as db:
            return db.execute("INSERT INTO attempts(question, mode, answer, result, day) VALUES (?, ?, ?, ?, ?)",
                              (question, mode, answer, result, day)).lastrowid

    def assess(self, attempt_id, result):
        if result not in {"correct", "partial", "incorrect"}:
            raise ValueError("Invalid assessment.")
        with self.connect() as db:
            row = db.execute("UPDATE attempts SET result = ? WHERE id = ? AND result = 'ungraded'",
                             (result, attempt_id))
            if row.rowcount != 1:
                raise ValueError("No ungraded submission found.")

    @staticmethod
    def index_topics(db, source_id):
        rows = db.execute("SELECT label,content FROM passages WHERE source_id=?", (source_id,)).fetchall()
        matches = []
        for topic in TOPICS:
            pattern = re.compile("|".join(r"\b" + re.escape(term) for term in topic["terms"]), re.I)
            matches.extend((topic["id"], source_id, row["label"]) for row in rows if pattern.search(row["content"]))
        db.executemany("INSERT OR IGNORE INTO topic_sources VALUES (?,?,?)", matches)
        db.execute("INSERT OR REPLACE INTO indexed_topics VALUES (?,2)", (source_id,))

    def topic(self, topic_id):
        catalog = validate_topic(topic_id)
        with self.connect() as db:
            linked = [dict(r) for r in db.execute("""
                SELECT s.id,s.name,t.label,substr(p.content,1,450) AS excerpt
                FROM topic_sources t JOIN sources s ON s.id=t.source_id
                JOIN source_state a ON a.source_id=s.id
                JOIN passages p ON p.source_id=s.id AND p.label=t.label
                WHERE t.topic=? AND a.active=1
                ORDER BY CASE WHEN s.name LIKE 'Annotated Lecture Slides/%' THEN 0 ELSE 1 END,
                         s.name,t.label
            """, (topic_id,))]
            row = db.execute("SELECT * FROM lesson_progress WHERE topic=?", (topic_id,)).fetchone()
            progress = dict(row) if row else {"completed": False, "notes": "", "reviewed_sources": "[]"}
            reviewed = set(json.loads(progress.pop("reviewed_sources")))
            verified = []
            for name, label in references(catalog):
                result = db.execute("""
                    SELECT s.id,s.name,p.label FROM sources s JOIN passages p ON p.source_id=s.id
                    WHERE s.hash=? AND p.label=?
                """, (REVIEWED_HASHES[name], label)).fetchone()
                if result:
                    verified.append(dict(result))
        return {**catalog, "module_name": MODULES[catalog["module"]], "sources": linked,
                "references": verified, "new_sources": sorted({r["id"] for r in linked} - reviewed),
                "progress": progress}

    def topics(self):
        result = []
        with self.connect() as db:
            for catalog in TOPICS:
                row = db.execute("SELECT * FROM lesson_progress WHERE topic=?", (catalog["id"],)).fetchone()
                ids = {r[0] for r in db.execute("""
                    SELECT DISTINCT t.source_id FROM topic_sources t JOIN source_state a ON a.source_id=t.source_id
                    WHERE t.topic=? AND a.active=1
                """, (catalog["id"],))}
                reviewed = set(json.loads(row["reviewed_sources"])) if row else set()
                practice=[dict(r) for r in db.execute("SELECT result,day FROM practice_attempts WHERE topic=? ORDER BY id",(catalog["id"],))]
                result.append({key: catalog[key] for key in ("id", "module", "title", "difficulty", "questions")} |
                              {"completed": bool(row and row["completed"]), "source_count": len(ids),
                               "practice_count":len(practice),"practice_correct":sum(r["result"]=="correct" for r in practice),
                               "recent_misses":sum(r["result"] in {"partial","incorrect"} for r in practice[-3:]),
                               "new_count": len(ids-reviewed) if row else 0, "awaiting": catalog.get("awaiting", False)})
        return result

    def save_lesson(self, topic_id, completed, notes, day=None):
        validate_topic(topic_id)
        if type(completed) is not bool or not isinstance(notes, str) or len(notes)>20000:
            raise ValueError("Save notes of up to 20,000 characters and a completion choice.")
        day = day or date.today().isoformat()
        date.fromisoformat(day)
        with self.connect() as db:
            previous = db.execute("SELECT completed FROM lesson_progress WHERE topic=?", (topic_id,)).fetchone()
            reviewed = any(json.loads(row[0]).get("topic") == topic_id for row in
                           db.execute("SELECT detail FROM events WHERE action='first lesson review'"))
            if not reviewed and (completed or (previous and previous[0])):
                db.execute("INSERT INTO events(action,detail) VALUES (?,?)", ("first lesson review",
                           json.dumps({"topic": topic_id, "day": None if previous and previous[0] else day})))
            daily_reviewed = any(json.loads(row[0]) == {"topic":topic_id,"day":day} for row in
                                 db.execute("SELECT detail FROM events WHERE action='lesson review'"))
            if completed and not daily_reviewed:
                db.execute("INSERT INTO events(action,detail) VALUES ('lesson review',?)",
                           (json.dumps({"topic":topic_id,"day":day}),))
            ids = sorted({r[0] for r in db.execute("""
                SELECT DISTINCT t.source_id FROM topic_sources t JOIN source_state a ON a.source_id=t.source_id
                WHERE t.topic=? AND a.active=1
            """, (topic_id,))})
            db.execute("INSERT OR REPLACE INTO lesson_progress VALUES (?,?,?,?)",
                       (topic_id, int(completed), notes, json.dumps(ids)))

    def rewards(self, today):
        with self.connect() as db:
            reviews = [{**json.loads(row["detail"]), "first":row["action"] == "first lesson review"} for row in db.execute(
                "SELECT action,detail FROM events WHERE action IN ('first lesson review','lesson review') ORDER BY id")]
        return study_rewards(self.attempts(), self.practice_attempts(), self.topics(), reviews, today)

    def set_source_active(self, source_id, active):
        if type(source_id) is not int or type(active) is not bool:
            raise ValueError("Choose a source and a restore or archive action.")
        with self.connect() as db:
            row = db.execute("SELECT name FROM sources WHERE id=?", (source_id,)).fetchone()
            if not row:
                raise ValueError("Source not found.")
            if active:
                db.execute("UPDATE source_state SET active=0 WHERE source_id IN (SELECT id FROM sources WHERE name=?)", (row["name"],))
            db.execute("UPDATE source_state SET active=? WHERE source_id=?", (int(active), source_id))
            db.execute("INSERT INTO events(action,detail) VALUES (?,?)",
                       ("restore source" if active else "archive source", json.dumps({"source_id": source_id, "name": row["name"]})))

    def events(self):
        with self.connect() as db:
            return [dict(r) for r in db.execute("SELECT * FROM events ORDER BY id DESC LIMIT 100")]

    def content_index(self):
        reviewed={(topic["id"],REVIEWED_HASHES[name],label) for topic in TOPICS for name,label in references(topic)}
        with self.connect() as db:
            rows=[dict(row) for row in db.execute("""
                SELECT s.name,s.hash,a.active,p.label,length(p.content) AS text_characters,
                       group_concat(t.topic) AS topics
                FROM passages p JOIN sources s ON s.id=p.source_id
                JOIN source_state a ON a.source_id=s.id
                LEFT JOIN topic_sources t ON t.source_id=s.id AND t.label=p.label
                GROUP BY p.rowid ORDER BY s.name,p.rowid
            """)]
        for row in rows:
            topic_ids=(row["topics"] or "").split(",")
            row["reviewed_topics"]=",".join(t for t in topic_ids if (t,row["hash"],row["label"]) in reviewed)
            row["review_status"]="reviewed reference" if row["reviewed_topics"] else "text match" if row["text_characters"] else "visual review needed"
        return rows

    def settings(self):
        with self.connect() as db:
            row = db.execute("SELECT value FROM preferences WHERE key='planner'").fetchone()
        return json.loads(row["value"]) if row else {"minutes": 90, "days": list(range(7)), "intensity": "balanced"}

    def save_settings(self, settings):
        minutes, days, intensity = settings.get("minutes"), settings.get("days"), settings.get("intensity")
        if (type(minutes) is not int or not 15<=minutes<=480 or not isinstance(days, list)
                or not days or any(type(d) is not int or d not in range(7) for d in days)
                or intensity not in {"gentle", "balanced", "intensive"}):
            raise ValueError("Choose 15–480 minutes, at least one study day, and a study intensity.")
        value = {"minutes": minutes, "days": sorted(set(days)), "intensity": intensity}
        with self.connect() as db:
            db.execute("INSERT OR REPLACE INTO preferences VALUES ('planner',?)", (json.dumps(value),))

    def announcements(self):
        with self.connect() as db:
            result = [dict(r) for r in db.execute("SELECT * FROM announcements ORDER BY id DESC")]
            order=self.announcement_order(db)
        for row in result:
            row["repeats"] = json.loads(row["repeats"])
            row["activation_order"]=order.get(row["id"],0)
        return result

    @staticmethod
    def announcement_order(db):
        return {json.loads(row["detail"])["id"]:row["id"] for row in db.execute(
            "SELECT id,detail FROM events WHERE action='activate announcement' ORDER BY id")}

    def save_announcement(self, data):
        text, source = data.get("text"), data.get("source")
        if not isinstance(text, str) or not 1<=len(text.strip())<=12000:
            raise ValueError("Enter announcement text of up to 12,000 characters.")
        if not isinstance(source, str) or not 1<=len(source.strip())<=500:
            raise ValueError("Record a source, for example the announcement title and date.")
        date.fromisoformat(data["day"])
        if data["kind"] not in {"confirmed", "hint", "speculation", "generated"}:
            raise ValueError("Choose an evidence category.")
        if data["impact"] not in {"emphasize", "deemphasize", "neutral"}:
            raise ValueError("Choose a study implication.")
        if data["topic"]:
            validate_topic(data["topic"])
        repeats = data.get("repeats", [])
        if (not isinstance(repeats, list) or len(repeats)!=len(set(repeats)) or
                any(type(q) is not int or q not in range(1,11) for q in repeats)):
            raise ValueError("Repeat question numbers must be unique integers from 1 to 10.")
        with self.connect() as db:
            row = db.execute("""
                INSERT INTO announcements(text,source,day,kind,topic,impact,repeats) VALUES (?,?,?,?,?,?,?)
            """, (text.strip(), source.strip(), data["day"], data["kind"], data["topic"], data["impact"], json.dumps(sorted(repeats))))
            return row.lastrowid

    def activate_announcement(self, announcement_id, resolve):
        if type(announcement_id) is not int or type(resolve) is not bool:
            raise ValueError("Choose an announcement and a conflict resolution.")
        with self.connect() as db:
            db.execute("BEGIN IMMEDIATE")
            row = db.execute("SELECT * FROM announcements WHERE id=?", (announcement_id,)).fetchone()
            if not row or row["status"] != "pending" or row["kind"] not in {"confirmed", "hint"}:
                raise ValueError("Only a pending professor instruction or hint can update study priorities.")
            incoming = json.loads(row["repeats"])
            if incoming and row["kind"] != "confirmed":
                raise ValueError("Repeat question IDs require a confirmed instruction.")
            previous = db.execute("SELECT * FROM announcements WHERE status='active' ORDER BY id DESC").fetchall()
            order=self.announcement_order(db)
            previous=sorted(previous,key=lambda item:order.get(item["id"],0),reverse=True)
            conflicts = []
            latest_repeat=next((item for item in previous if json.loads(item["repeats"])),None)
            latest_topic=next((item for item in previous if item["topic"]==row["topic"] and item["impact"]!="neutral"),None)
            if incoming and latest_repeat and incoming!=json.loads(latest_repeat["repeats"]):
                conflicts.append(latest_repeat)
            if latest_topic and {row["impact"],latest_topic["impact"]}=={"emphasize","deemphasize"}:
                if latest_topic not in conflicts:
                    conflicts.append(latest_topic)
            if (conflicts or incoming and len(incoming)!=4) and not resolve:
                raise ValueError("This conflicts with earlier exam information. Review the evidence and explicitly approve the replacement.")
            for item in conflicts:
                repeat_retained=bool(json.loads(item["repeats"])) and not incoming
                topic_retained=item["topic"] and item["impact"]!="neutral" and (row["topic"]!=item["topic"] or row["impact"]=="neutral")
                if not repeat_retained and not topic_retained:
                    db.execute("UPDATE announcements SET status='superseded' WHERE id=?", (item["id"],))
            db.execute("UPDATE announcements SET status='active' WHERE id=?", (announcement_id,))
            db.execute("INSERT INTO events(action,detail) VALUES ('activate announcement',?)", (json.dumps({"id":announcement_id}),))

    def intelligence(self):
        active = sorted((r for r in self.announcements() if r["status"]=="active"),key=lambda row:row["activation_order"],reverse=True)
        repeats = next((r["repeats"] for r in active if r["repeats"]), [])
        priorities = {}
        for row in reversed(active):
            if row["topic"] and row["impact"]!="neutral":
                priorities[row["topic"]] = row["impact"]
        return {"date": "2026-12-16", "start": "15:00", "end": "18:00", "timezone": "America/Los_Angeles",
                "minutes": 180, "notes_pages": 4, "repeats": repeats, "priorities": priorities}

    def plan(self, today):
        current = date.fromisoformat(today)
        final = date(2026,12,16)
        settings = self.settings()
        info = self.intelligence()
        attempts = self.attempts()
        tasks = []
        for question in range(1,11):
            history = [a for a in attempts if a["question"]==question and a["mode"]!="variation"]
            status = review_status(history)
            due = status["due"] and status["due"]<=today
            score = (120 if due else 0) + (50 if question in info["repeats"] else 0) + (20 if not status["mastered"] else 0)
            score += 25 if history and history[-1]["result"] in {"incorrect","partial"} else 0
            tasks.append({"title": f"Question {question} · {QUESTIONS[question-1][1]}",
                          "reason": "Retention review is due." if due else "Confirmed repeat question." if question in info["repeats"] else "Build independent midterm fluency.",
                          "href": f"#q/{question}/retention" if due else f"#q/{question}",
                          "minutes": 25, "score": score, "kind": "midterm", "id": question})
        for topic in self.topics():
            priority = info["priorities"].get(topic["id"])
            if topic["awaiting"] or not topic["source_count"] or priority=="deemphasize":
                continue
            score = (85 if priority=="emphasize" else 0) + (35 if topic["new_count"] else 0) + (15 if not topic["completed"] else 0)
            score+=topic["recent_misses"]*12
            tasks.append({"title": topic["title"], "reason": "Professor emphasis." if priority=="emphasize" else "New source material to review." if topic["new_count"] else "Review the lesson and its practice.",
                          "href": f"#lesson/{topic['id']}", "minutes": 20, "score": score,
                          "kind": "lesson", "id": topic["id"]})
        tasks.sort(key=lambda task: -task["score"])
        schedule = []
        rotation = 0
        for offset in range(max(0,(final-current).days)+1):
            day = current+timedelta(days=offset)
            if day>final or day.weekday() not in settings["days"]:
                continue
            minutes = min(settings["minutes"],30) if day==final else settings["minutes"]
            chunk = 20 if settings["intensity"]=="gentle" else 30 if settings["intensity"]=="intensive" else 25
            selected = []
            while minutes>0 and tasks and len(selected)<len(tasks):
                task = tasks[rotation % len(tasks)]
                allocated = min(minutes, chunk if task["kind"]=="midterm" else 20)
                selected.append({**task, "minutes":allocated})
                minutes -= allocated
                rotation += 1
            schedule.append({"day":day.isoformat(),"tasks":selected})
        return {"settings":settings, "days":schedule, "recommendations":tasks[:5]}

    def start_exam(self, kind, minutes, now=None):
        if kind not in {"midterm", "weakness", "quiz", "final"} or type(minutes) is not int or not 5<=minutes<=180:
            raise ValueError("Choose an exam mode and a duration between 5 and 180 minutes.")
        started = datetime.fromisoformat(now) if now else datetime.now(timezone.utc)
        if started.tzinfo is None:
            raise ValueError("An exam timestamp needs a time zone.")
        questions = list(range(1,11))
        if kind in {"weakness", "quiz", "final"}:
            ranked = self.plan(started.date().isoformat())["recommendations"]
            questions = [t["id"] for t in ranked if t["kind"]=="midterm"]
            questions += [q for q in range(1,11) if q not in questions]
            questions = questions[:{"quiz":3,"weakness":5,"final":4}[kind]]
            if kind == "final":
                questions = sorted(questions) + sorted(FINAL_QUESTIONS)
        with self.connect() as db:
            if db.execute("SELECT 1 FROM exams WHERE status='active' AND deadline>?",(started.isoformat(),)).fetchone():
                raise ValueError("Finish the active exam before starting another.")
            row = db.execute("INSERT INTO exams(kind,started,deadline,status,questions,answers,flags,times,grades) VALUES (?,?,?,'active',?,'{}','[]','{}','{}')",
                             (kind,started.isoformat(),(started+timedelta(minutes=minutes)).isoformat(),json.dumps(questions)))
            return row.lastrowid

    def get_exam(self, exam_id, now=None):
        timestamp = datetime.fromisoformat(now) if now else datetime.now(timezone.utc)
        with self.connect() as db:
            row = db.execute("SELECT * FROM exams WHERE id=?",(exam_id,)).fetchone()
            if not row:
                raise ValueError("Exam not found.")
            result = dict(row)
            result["epoch"]=json.loads(db.execute("SELECT value FROM preferences WHERE key='storage_epoch'").fetchone()[0])
            result["edit_clock"]=max((json.loads(row[0]) for row in db.execute(
                "SELECT value FROM preferences WHERE key LIKE ?",(f"exam-field:{exam_id}:%",))),default=0)
            seconds = max(0,int((datetime.fromisoformat(row["deadline"])-timestamp).total_seconds()))
            if result["status"]=="active" and seconds==0:
                db.execute("UPDATE exams SET status='expired' WHERE id=?",(exam_id,))
                result["status"]="expired"
        for key in ("questions","answers","flags","times","grades"):
            result[key]=json.loads(result[key])
        result["remaining"]=seconds if result["status"]=="active" else 0
        hidden = result["status"]=="active"
        result["authored"]={str(q):{k:v for k,v in FINAL_QUESTIONS[q].items() if k!="data" and not (hidden and k in {"steps","rubric"})}
                             for q in result["questions"] if q in FINAL_QUESTIONS}
        result["original_steps"]={} if hidden else {str(q):SOLUTION_STEPS[q] for q in result["questions"] if q in SOLUTION_STEPS}
        return result

    def exams(self):
        with self.connect() as db:
            ids = [r[0] for r in db.execute("SELECT id FROM exams ORDER BY id DESC")]
        return [self.get_exam(exam_id) for exam_id in ids]

    def save_exam(self, exam_id, answers, flags, times, now=None, epoch=None, edits=None):
        with self.lock:
            exam = self.get_exam(exam_id, now)
            if epoch is not None and epoch!=exam["epoch"]:
                raise ValueError("The database was restored. Reload this exam before editing.")
            if exam["status"]!="active":
                raise ValueError("This exam has ended. The saved answers are locked.")
            allowed = {str(q) for q in exam["questions"]}
            flags_valid=(isinstance(flags,list) and all(type(q) is int and str(q) in allowed for q in flags) or
                         isinstance(flags,dict) and set(flags)<=allowed and all(type(v) is bool for v in flags.values()))
            if (not isinstance(answers,dict) or not set(answers)<=allowed
                    or any(not isinstance(v,str) or len(v)>20000 for v in answers.values())
                    or not flags_valid
                    or not isinstance(times,dict) or not set(times)<=allowed
                    or any(type(t) is not int or not 0<=t<=10800 for t in times.values())):
                raise ValueError("Invalid exam answers, flags or timing data.")
            with self.connect() as db:
                if edits is not None:
                    if not isinstance(edits,dict) or not isinstance(flags,dict):
                        raise ValueError("Invalid exam edit tracking.")
                    for field,patch in (("answers",answers),("flags",flags)):
                        stamps=edits.get(field)
                        if not isinstance(stamps,dict) or set(stamps)!=set(patch) or any(type(s) is not int or not 0<=s<=9_000_000_000_000_000 for s in stamps.values()):
                            raise ValueError("Invalid exam edit timestamps.")
                        accepted={}
                        for question,value in patch.items():
                            key=f"exam-field:{exam_id}:{question}:{field}"
                            previous=db.execute("SELECT value FROM preferences WHERE key=?",(key,)).fetchone()
                            if not previous or stamps[question]>=json.loads(previous["value"]):
                                accepted[question]=value
                                db.execute("INSERT OR REPLACE INTO preferences VALUES (?,?)",(key,json.dumps(stamps[question])))
                        if field=="answers":
                            answers=accepted
                        else:
                            flags=accepted
                merged_flags=set(exam["flags"])
                if isinstance(flags,dict):
                    for question,flag in flags.items():
                        if flag:
                            merged_flags.add(int(question))
                        else:
                            merged_flags.discard(int(question))
                else:
                    merged_flags=set(flags)
                merged_times={**exam["times"]}
                for question,seconds in times.items():
                    merged_times[question]=max(seconds,merged_times.get(question,0))
                db.execute("UPDATE exams SET answers=?,flags=?,times=? WHERE id=?",
                           (json.dumps({**exam["answers"],**answers}),json.dumps(sorted(merged_flags)),json.dumps(merged_times),exam_id))

    def submit_exam(self, exam_id, now=None, epoch=None):
        with self.lock:
            exam = self.get_exam(exam_id,now)
            if epoch is not None and epoch!=exam["epoch"]:
                raise ValueError("The database was restored. Reload this exam before submitting.")
            if exam["status"]=="active":
                with self.connect() as db:
                    db.execute("UPDATE exams SET status='submitted' WHERE id=?",(exam_id,))

    def grade_exam(self, exam_id, grades, epoch=None):
        with self.lock:
            exam = self.get_exam(exam_id)
            if epoch is not None and epoch!=exam["epoch"]:
                raise ValueError("The database was restored. Reload this exam before grading.")
            if exam["status"]=="active":
                raise ValueError("Submit the exam before grading.")
            if not isinstance(grades,dict) or not set(grades)<={str(q) for q in exam["questions"]}:
                raise ValueError("Invalid exam scores.")
            for q,value in grades.items():
                if type(value) not in {int,float} or not 0<=value<=question_points(int(q)):
                    raise ValueError("Scores must be between zero and the question's maximum.")
            with self.connect() as db:
                db.execute("UPDATE exams SET grades=? WHERE id=?",(json.dumps({**exam["grades"],**grades}),exam_id))

    def save_sheet(self, pages):
        if not isinstance(pages,list) or len(pages)!=4 or any(not isinstance(p,str) or len(p)>9000 for p in pages):
            raise ValueError("Save exactly four pages, each with up to 9,000 characters. The print preview checks whether they fit.")
        with self.connect() as db:
            return db.execute("INSERT INTO sheets(pages) VALUES (?)",(json.dumps(pages),)).lastrowid

    def practice_attempts(self):
        with self.connect() as db:
            return [dict(row) for row in db.execute("SELECT * FROM practice_attempts ORDER BY id")]

    def practice_problem(self, template_id):
        count=sum(a["template"]==template_id for a in self.practice_attempts())
        problem=build_problem(template_id,count)
        return {key:value for key,value in problem.items() if key not in {"expected","explanation","rubric","unordered"}}

    def grade_practice(self, template_id, variant, answer, day):
        problem=build_problem(template_id,variant)
        result=grade_problem(problem,answer)
        date.fromisoformat(day)
        with self.connect() as db:
            attempt_id=db.execute("INSERT INTO practice_attempts(template,variant,topic,answer,result,day) VALUES (?,?,?,?,?,?)",
                                 (template_id,variant,problem["topic"],answer,"ungraded" if result["correct"] is None else "correct" if result["correct"] else "incorrect",day)).lastrowid
        return {**result,"id":attempt_id}

    def tutor_rows(self):
        with self.connect() as db:
            return [dict(r) for r in db.execute("""SELECT s.id, s.name, p.label, p.content FROM passages p
                JOIN sources s ON s.id=p.source_id JOIN source_state a ON a.source_id=s.id AND a.active=1""")]

    def homework_bank(self):
        with self.connect() as db:
            rows = db.execute("""SELECT s.id, s.name, count(p.label) AS pages FROM sources s
                JOIN source_state a ON a.source_id=s.id AND a.active=1
                LEFT JOIN passages p ON p.source_id=s.id GROUP BY s.id ORDER BY s.name""").fetchall()
            groups = {}
            for row in rows:
                key = assignment_key(row["name"])
                if key:
                    groups.setdefault(key[0], {})[key[1]] = dict(row)
            items = []
            for name in sorted(groups, key=lambda n: (n.startswith("Lab"), int(re.sub(r"\D", "", n)))):
                group = groups[name]
                if name.startswith("HW"):
                    if "blank" not in group:
                        continue
                    passages = lambda sid: [(r["label"], r["content"]) for r in db.execute(
                        "SELECT label, content FROM passages WHERE source_id=? ORDER BY rowid", (sid,))]
                    items += notebook_items(name, passages(group["blank"]["id"]),
                                            passages(group["solution"]["id"]) if "solution" in group else None)
                else:
                    items += scan_items(name, group.get("blank"), group.get("solution"))
        return items

    def homework(self):
        attempts = {}
        for a in self.practice_attempts():
            if a["template"].startswith("hw:"):
                attempts.setdefault(a["template"][3:], []).append({"id": a["id"], "result": a["result"], "day": a["day"]})
        return [public(item) | {"attempts": attempts.get(item["id"], [])} for item in self.homework_bank()]

    def _homework_find(self, item_id):
        item = next((i for i in self.homework_bank() if i["id"] == item_id), None)
        if not item:
            raise ValueError("That homework or lab problem is not in the current course files.")
        return item

    def homework_item(self, item_id):
        return public(self._homework_find(item_id))

    def homework_attempt(self, item_id, answer, day):
        item = self._homework_find(item_id)
        if not isinstance(answer, str) or not 1 <= len(answer.strip()) <= 20000:
            raise ValueError("Write an answer of up to 20,000 characters before revealing the solution.")
        date.fromisoformat(day)
        with self.connect() as db:
            attempt_id = db.execute("INSERT INTO practice_attempts(template,variant,topic,answer,result,day) VALUES (?,?,?,?,?,?)",
                                    ("hw:" + item_id, 0, item["topic"], answer, "ungraded", day)).lastrowid
        return {"id": attempt_id}

    def homework_solution(self, item_id, attempt):
        item = self._homework_find(item_id)
        if not any(a["id"] == attempt and a["template"] == "hw:" + item_id for a in self.practice_attempts()):
            raise ValueError("Submit your attempt to unlock the solution.")
        return item

    def assess_practice(self, attempt_id, result):
        if result not in {"correct","partial","incorrect"}:
            raise ValueError("Choose a rubric assessment.")
        with self.connect() as db:
            row=db.execute("UPDATE practice_attempts SET result=? WHERE id=? AND result='ungraded'",(result,attempt_id))
            if row.rowcount!=1:
                raise ValueError("No ungraded practice submission found.")

    def get_sheet(self, sheet_id=None):
        with self.connect() as db:
            row=db.execute("SELECT * FROM sheets WHERE id=?",(sheet_id,)).fetchone() if sheet_id else db.execute("SELECT * FROM sheets ORDER BY id DESC LIMIT 1").fetchone()
        if row:
            return {**dict(row),"pages":json.loads(row["pages"])}
        if sheet_id:
            raise ValueError("Sheet version not found.")
        return {"id":None,"pages":["","","",""],"created":None}

    def sheets(self):
        with self.connect() as db:
            return [dict(row) for row in db.execute("SELECT id,created FROM sheets ORDER BY id DESC")]

    def backup(self):
        with self.connect() as db:
            return db.serialize()

    def snapshot(self, target):
        with self.connect() as db, closing(sqlite3.connect(target)) as output:
            db.backup(output)

    def restore(self, body):
        if isinstance(body,Path):
            with body.open("rb") as stream:
                signature=stream.read(16)
            incoming=sqlite3.connect(body.resolve().as_uri()+"?mode=ro",uri=True)
        else:
            signature=body[:16]
            incoming=sqlite3.connect(":memory:")
        if signature!=b"SQLite format 3\x00":
            incoming.close()
            raise ValueError("Choose a valid study database backup.")
        try:
            if not isinstance(body,Path):
                incoming.deserialize(body)
            incoming.execute("PRAGMA trusted_schema=OFF")
            if incoming.execute("PRAGMA quick_check").fetchone()[0]!="ok":
                raise ValueError("Backup integrity check failed.")
            objects = incoming.execute("SELECT type,name,sql FROM sqlite_master WHERE name NOT LIKE 'sqlite_%'").fetchall()
            if any(kind!="table" or "VIRTUAL" in sql.upper() for kind,_,sql in objects):
                raise ValueError("The backup contains unsupported schema objects.")
            with self.connect() as db:
                tables = [r[0] for r in db.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'")]
                incoming_tables={name for _,name,_ in objects}
                if not {"sources","passages","attempts"}<=incoming_tables or not incoming_tables<=set(tables):
                    raise ValueError("This backup uses a different application schema.")
                for table in incoming_tables:
                    expected = [r[1] for r in db.execute(f'PRAGMA table_info("{table}")')]
                    actual = [r[1] for r in incoming.execute(f'PRAGMA table_info("{table}")')]
                    if expected!=actual:
                        raise ValueError("The backup has incompatible table columns.")
                backup_dir = self.path.parent/"backups"
                backup_dir.mkdir(exist_ok=True)
                with closing(sqlite3.connect(backup_dir/f"before-restore-{uuid4().hex}.sqlite")) as backup_db:
                    db.backup(backup_db)
                db.execute("PRAGMA defer_foreign_keys=ON")
                db.execute("BEGIN IMMEDIATE")
                for table in reversed(tables):
                    db.execute(f'DELETE FROM "{table}"')
                for table in (name for name in tables if name in incoming_tables):
                    cursor=incoming.execute(f'SELECT * FROM "{table}"')
                    placeholders=",".join("?" for _ in cursor.description)
                    while rows:=cursor.fetchmany(1 if table=="sources" else 100):
                        db.executemany(f'INSERT INTO "{table}" VALUES ({placeholders})',rows)
                if "source_state" not in incoming_tables:
                    db.execute("""
                        INSERT INTO source_state SELECT s.id,
                          CASE WHEN s.id=(SELECT max(id) FROM sources old WHERE old.name=s.name) THEN 1 ELSE 0 END
                        FROM sources s
                    """)
                if "indexed_topics" not in incoming_tables:
                    for source in db.execute("SELECT id FROM sources").fetchall():
                        self.index_topics(db,source["id"])
                if db.execute("PRAGMA foreign_key_check").fetchone():
                    raise ValueError("The backup has inconsistent source references.")
                self.validate_restored_data(db)
                db.execute("INSERT OR REPLACE INTO preferences VALUES ('storage_epoch',?)",(json.dumps(uuid4().hex),))
        except sqlite3.Error as error:
            raise ValueError("The database backup could not be read.") from error
        finally:
            incoming.close()

    @staticmethod
    def validate_restored_data(db):
        def valid(condition):
            if not condition:
                raise ValueError("This backup contains invalid study records.")
        try:
            for row in db.execute("SELECT * FROM lesson_progress"):
                validate_topic(row["topic"])
                ids=json.loads(row["reviewed_sources"])
                valid(isinstance(ids,list) and all(type(n) is int and n>0 for n in ids))
                valid(row["completed"] in {0,1} and isinstance(row["notes"],str))
            for row in db.execute("SELECT * FROM announcements"):
                ids=json.loads(row["repeats"])
                valid(isinstance(ids,list) and all(type(n) is int and n in range(1,11) for n in ids))
                valid(len(ids)==len(set(ids)))
                valid(row["status"] in {"active","pending","superseded"} and row["kind"] in {"confirmed","hint","speculation","generated"})
                valid(row["impact"] in {"neutral","emphasize","deemphasize"})
                valid(isinstance(row["text"],str) and isinstance(row["source"],str))
                if row["topic"]:
                    validate_topic(row["topic"])
                date.fromisoformat(row["day"])
            for row in db.execute("SELECT * FROM attempts"):
                valid(type(row["question"]) is int and row["question"] in range(1,11))
                valid(row["mode"] in MODES and row["result"] in {"ungraded","correct","partial","incorrect"})
                valid(isinstance(row["answer"],str))
                date.fromisoformat(row["day"])
            for row in db.execute("SELECT * FROM sheets"):
                pages=json.loads(row["pages"])
                valid(isinstance(pages,list) and len(pages)==4 and all(isinstance(p,str) and len(p)<=9000 for p in pages))
            for row in db.execute("SELECT * FROM exams"):
                questions=json.loads(row["questions"])
                valid(isinstance(questions,list) and questions and all(type(q) is int and (q in range(1,11) or q in FINAL_QUESTIONS) for q in questions))
                valid(row["status"] in {"active","expired","submitted"})
                start,deadline=datetime.fromisoformat(row["started"]),datetime.fromisoformat(row["deadline"])
                valid(start.tzinfo is not None and deadline.tzinfo is not None and deadline>start)
                allowed={str(q) for q in questions}
                for key in ("answers","times","grades"):
                    data=json.loads(row[key])
                    valid(isinstance(data,dict) and set(data)<=allowed)
                    if key=="answers":
                        valid(all(isinstance(v,str) and len(v)<=20000 for v in data.values()))
                    elif key=="times":
                        valid(all(type(v) is int and 0<=v<=10800 for v in data.values()))
                    else:
                        valid(all(type(v) in {int,float} and 0<=v<=question_points(int(q)) for q,v in data.items()))
                flags=json.loads(row["flags"])
                valid(isinstance(flags,list) and all(type(q) is int and q in questions for q in flags))
            for row in db.execute("SELECT * FROM events"):
                detail = json.loads(row["detail"])
                valid(isinstance(detail,dict))
                if row["action"] in {"first lesson review", "lesson review"}:
                    validate_topic(detail.get("topic"))
                    day = detail.get("day")
                    valid(day is None or isinstance(day,str))
                    if day is not None:
                        date.fromisoformat(day)
            for row in db.execute("SELECT * FROM preferences"):
                value=json.loads(row["value"])
                if row["key"]=="planner":
                    valid(isinstance(value,dict) and type(value.get("minutes")) is int and 15<=value["minutes"]<=480)
                    valid(isinstance(value.get("days"),list) and value["days"] and all(type(d) is int and d in range(7) for d in value["days"]))
                    valid(value.get("intensity") in {"gentle","balanced","intensive"})
                elif row["key"].startswith("exam-field:"):
                    valid(type(value) is int and 0<=value<=9_000_000_000_000_000)
                elif row["key"]=="storage_epoch":
                    valid(isinstance(value,str))
            for row in db.execute("SELECT * FROM practice_attempts"):
                build_problem(row["template"],row["variant"])
                validate_topic(row["topic"])
                valid(row["result"] in {"ungraded","correct","partial","incorrect"} and isinstance(row["answer"],str))
                date.fromisoformat(row["day"])
            valid(db.execute("SELECT count(*) FROM sources s LEFT JOIN source_state a ON a.source_id=s.id WHERE a.source_id IS NULL").fetchone()[0]==0)
            valid(db.execute("SELECT count(*) FROM source_state WHERE active NOT IN (0,1)").fetchone()[0]==0)
            for row in db.execute("SELECT hash,body FROM sources"):
                valid(isinstance(row["body"],bytes) and hashlib.sha256(row["body"]).hexdigest()==row["hash"])
        except (TypeError,KeyError,json.JSONDecodeError) as error:
            raise ValueError("The backup contains malformed study data.") from error

import argparse
import io
import json
import re
import shutil
import tempfile
import csv
from datetime import datetime, timedelta, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

from pypdf import PdfReader, PdfWriter

from mastery import SOLUTION_STEPS
import tutor
from course import TOPIC_BY_ID
from midterm import EXAM_HASH, QUESTIONS, READABLE_PROMPTS, euler_variation, grade_cutoff, render_prompts
from study import LIMIT, Library, review_status
from numerics import discretize, lqr, grid_control, interval_sets, linear_program
from practice import TEMPLATES, build_problem


ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"
ASSETS = ROOT / "web"


def study_day():
    now = datetime.now(timezone.utc)
    # The complete study window falls within Pacific Standard Time.
    return (now - timedelta(hours=8)).date().isoformat()


class Handler(BaseHTTPRequestHandler):
    data_dir = DATA

    def send_data(self, body, kind, status=200, attachment=None):
        self.send_response(status)
        self.send_header("Content-Type", kind)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Referrer-Policy", "no-referrer")
        self.send_header("Content-Security-Policy",
                         "default-src 'self'; style-src 'self' 'unsafe-inline'; object-src 'none'; frame-ancestors 'none'")
        self.send_header("Cache-Control", "no-cache")
        if attachment:
            self.send_header("Content-Disposition", f'attachment; filename="{attachment}"')
        self.end_headers()
        self.wfile.write(body)

    def send_json(self, value, status=200):
        self.send_data(json.dumps(value).encode(), "application/json", status)

    def send_page_image(self, source_id, page):
        """Render one PDF page (cached by source hash) so scanned worksheets can be shown inline."""
        row = self.library.source(source_id)
        if not row or not row["name"].lower().endswith(".pdf"):
            return self.send_json({"error": "Page unavailable."}, 404)
        digest = next(d["hash"] for d in self.library.documents() if d["id"] == source_id)
        target = self.data_dir / "pages" / f"{digest[:16]}-{page}.webp"
        if not target.exists():
            import pypdfium2 as pdfium
            document = pdfium.PdfDocument(row["body"])
            if not 1 <= page <= len(document):
                return self.send_json({"error": "Page unavailable."}, 404)
            target.parent.mkdir(parents=True, exist_ok=True)
            image = document[page - 1].render(scale=1.6).to_pil()
            image.save(target, quality=82)
        return self.send_data(target.read_bytes(), "image/webp")

    def exam(self):
        return next((d for d in self.library.documents() if d["hash"] == EXAM_HASH), None)

    def do_GET(self):
        path = urlsplit(self.path)
        static = {"/": ("index.html", "text/html"), "/app.js": ("app.js", "text/javascript"),
                  "/style.css": ("style.css", "text/css"),
                  "/guided.css": ("guided.css", "text/css")}
        static["/guided.js"] = ("guided.js", "text/javascript")
        if path.path in static:
            name, kind = static[path.path]
            return self.send_data((ASSETS / name).read_bytes(), kind + "; charset=utf-8")
        font = re.fullmatch(r"/fonts/((?:source-sans|barlow)-[0-3]\.ttf)", path.path)
        if font and (ASSETS / "fonts" / font[1]).is_file():
            return self.send_data((ASSETS / "fonts" / font[1]).read_bytes(), "font/ttf")
        script = re.fullmatch(r"/([a-z]+\.js)", path.path)
        if script and (ASSETS / script[1]).is_file():
            return self.send_data((ASSETS / script[1]).read_bytes(), "text/javascript; charset=utf-8")
        vendor = re.fullmatch(r"/vendor/(katex\.min\.(?:css|js)|fonts/[A-Za-z0-9_-]+\.woff2)", path.path)
        if vendor and (ASSETS / "vendor" / vendor[1]).is_file():
            kind = "font/woff2" if vendor[1].endswith(".woff2") else "text/css" if vendor[1].endswith(".css") else "text/javascript"
            return self.send_data((ASSETS / "vendor" / vendor[1]).read_bytes(),kind)
        prompt = re.fullmatch(r"/prompt/(\d+-\d+\.webp)", path.path)
        if prompt and (self.data_dir / "prompts" / prompt[1]).is_file():
            return self.send_data((self.data_dir / "prompts" / prompt[1]).read_bytes(), "image/webp")
        if path.path == "/api/state":
            attempts = self.library.attempts()
            questions = []
            for number, (points, title, bands, pages, _, _) in enumerate(QUESTIONS, 1):
                history = [a for a in attempts if a["question"] == number]
                questions.append({"id": number, "points": points, "title": title,
                                  "prompts": len(bands), "pages": pages, "history": history,
                                  "readable": READABLE_PROMPTS[number - 1],
                                  **review_status(history)})
            return self.send_json({"questions": questions, "sources": self.library.documents(),
                                   "topics":self.library.topics(), "intelligence":self.library.intelligence(),
                                   "rewards": self.library.rewards(study_day()),
                                   "recommendations": self.library.plan(study_day())["recommendations"],
                                   "has_exam": bool(self.exam()), "today": study_day()})
        if path.path == "/api/lesson":
            topic_id = parse_qs(path.query).get("id", [""])[0]
            try:
                return self.send_json(self.library.topic(topic_id))
            except ValueError as error:
                return self.send_json({"error":str(error)},404)
        if path.path == "/api/intelligence":
            return self.send_json({"info":self.library.intelligence(), "announcements":self.library.announcements()})
        if path.path == "/api/plan":
            return self.send_json(self.library.plan(study_day()))
        if path.path == "/api/practice":
            return self.send_json({"templates":TEMPLATES,"attempts":self.library.practice_attempts()})
        if path.path == "/api/practice/problem":
            try:
                return self.send_json(self.library.practice_problem(parse_qs(path.query).get("id",[""])[0]))
            except ValueError as error:
                return self.send_json({"error":str(error)},404)
        if path.path == "/api/practice/review":
            attempt_id=parse_qs(path.query).get("id",[""])[0]
            attempt=next((a for a in self.library.practice_attempts() if str(a["id"])==attempt_id),None)
            if not attempt:
                return self.send_json({"error":"Saved practice attempt not found."},404)
            return self.send_json({"attempt":attempt,"problem":build_problem(attempt["template"],attempt["variant"])})
        if path.path == "/api/tutor/status":
            return self.send_json(tutor.status())
        if path.path == "/api/homework":
            return self.send_json(self.library.homework())
        if path.path == "/api/homework/item":
            try:
                return self.send_json(self.library.homework_item(parse_qs(path.query).get("id", [""])[0]))
            except ValueError as error:
                return self.send_json({"error": str(error)}, 404)
        page_image = re.fullmatch(r"/page/(\d+)/(\d+)\.webp", path.path)
        if page_image:
            return self.send_page_image(int(page_image[1]), int(page_image[2]))
        if path.path == "/api/videos":
            return self.send_data((ROOT / "videos.json").read_bytes(), "application/json")
        if path.path == "/api/events":
            return self.send_json(self.library.events())
        if path.path == "/api/content-index":
            output=io.StringIO()
            fields=["name","hash","active","label","text_characters","topics","reviewed_topics","review_status"]
            writer=csv.DictWriter(output,fieldnames=fields)
            writer.writeheader()
            writer.writerows(self.library.content_index())
            return self.send_data(output.getvalue().encode("utf-8-sig"),"text/csv; charset=utf-8",attachment="course-content-index.csv")
        if path.path == "/api/exams":
            return self.send_json(self.library.exams())
        if path.path == "/api/exam":
            try:
                return self.send_json(self.library.get_exam(int(parse_qs(path.query).get("id",["0"])[0])))
            except ValueError as error:
                return self.send_json({"error":str(error)},404)
        if path.path == "/api/sheet":
            try:
                sheet_id = int(parse_qs(path.query).get("id",["0"])[0])
                return self.send_json({"sheet":self.library.get_sheet(sheet_id), "versions":self.library.sheets()})
            except ValueError as error:
                return self.send_json({"error":str(error)},404)
        if path.path == "/api/backup":
            with tempfile.TemporaryDirectory(dir=self.data_dir) as folder:
                snapshot=Path(folder)/"backup.sqlite"
                self.library.snapshot(snapshot)
                self.send_response(200)
                self.send_header("Content-Type","application/octet-stream")
                self.send_header("Content-Disposition",'attachment; filename="advanced-controls-backup.sqlite"')
                self.send_header("Content-Length",str(snapshot.stat().st_size))
                self.end_headers()
                with snapshot.open("rb") as stream:
                    shutil.copyfileobj(stream,self.wfile)
            return
        if path.path == "/api/search":
            query = parse_qs(path.query).get("q", [""])[0].strip()[:120]
            return self.send_json(self.library.search(query) if query else [])
        if path.path == "/api/variation":
            index = sum(a["mode"] == "variation" for a in self.library.attempts())
            case = euler_variation(index)
            return self.send_json({"index": index, "a": case["a"], "b": case["b"]})
        solution = re.fullmatch(r"/solution/(10|[1-9])", path.path)
        if solution and self.exam():
            row = self.library.source(self.exam()["id"])
            writer = PdfWriter()
            reader = PdfReader(io.BytesIO(row["body"]))
            for page in QUESTIONS[int(solution[1]) - 1][3]:
                writer.add_page(reader.pages[page - 1])
            result = io.BytesIO()
            writer.write(result)
            return self.send_data(result.getvalue(), "application/pdf")
        source = re.fullmatch(r"/source/(\d+)", path.path)
        if source and (row := self.library.source(int(source[1]))):
            suffix = Path(row["name"]).suffix.lower()
            kind = {".pdf":"application/pdf",".png":"image/png",".jpg":"image/jpeg",".jpeg":"image/jpeg",".webp":"image/webp"}.get(suffix,"application/octet-stream")
            return self.send_data(row["body"], kind, attachment=f"course-source{suffix}" if kind=="application/octet-stream" else None)
        self.send_json({"error": "Page unavailable."}, 404)

    def do_POST(self):
        origin = self.headers.get("Origin")
        if origin != f"http://{self.headers.get('Host')}" or self.headers.get("Host") not in self.allowed_hosts:
            return self.send_json({"error": "Open the app from its localhost address."}, 403)
        try:
            size = int(self.headers.get("Content-Length", "0"))
            limit = LIMIT if self.path=="/api/import" else size if self.path=="/api/restore" else 512 * 1024
            if not 0 < size <= limit:
                raise ValueError("Request size is outside the supported limit.")
            if self.path == "/api/restore":
                with tempfile.TemporaryDirectory(dir=self.data_dir) as folder:
                    snapshot=Path(folder)/"incoming.sqlite"
                    remaining=size
                    with snapshot.open("wb") as stream:
                        while remaining:
                            chunk=self.rfile.read(min(1024*1024,remaining))
                            if not chunk:
                                raise ValueError("The backup upload ended before the file was complete.")
                            stream.write(chunk)
                            remaining-=len(chunk)
                    self.library.restore(snapshot)
                self.prepare_exam()
                return self.send_json({"restored":True})
            body = self.rfile.read(size)
            if self.path == "/api/import":
                filename = json.loads(self.headers.get("X-Upload-Name", '""'))
                replacement=self.headers.get("X-Replaces-Source")
                result = self.library.import_file(filename, body, int(replacement) if replacement else None)
                self.prepare_exam()
                return self.send_json({"added": result})
            data = json.loads(body)
            if self.path in {"/api/exam/save","/api/exam/submit","/api/exam/grade"} and not isinstance(data.get("epoch"),str):
                raise ValueError("Reload this exam to get its current session identity.")
            if self.path == "/api/simulate":
                kind=data["kind"]
                if kind=="modeling":
                    result=discretize(data["A"],data["B"],data["x0"],data["h"],data["input"],data["steps"])
                elif kind=="lqr":
                    result=lqr(data["A"],data["B"],data["Q"],data["R"],data["P"],data["x0"],data["horizon"])
                elif kind in {"dp","mpc"}:
                    result=grid_control(data["x0"],data["horizon"],data["q"],data["r"],data["umax"],data["terminal_zero"],data["disturbance"])
                elif kind=="sets":
                    result=interval_sets(data["a"],data["umax"],data["target"],data["xbound"],data["disturbance"],data["steps"])
                elif kind=="optimization":
                    result=linear_program(data["objective"],data["bound"])
                else:
                    raise ValueError("Choose an available simulation.")
                return self.send_json(result)
            if self.path == "/api/exam/start":
                return self.send_json({"id":self.library.start_exam(data["kind"],data["minutes"])})
            if self.path == "/api/exam/save":
                self.library.save_exam(data["id"],data["answers"],data["flags"],data["times"],epoch=data["epoch"],edits=data["edits"])
                return self.send_json({"saved":True})
            if self.path == "/api/exam/submit":
                self.library.submit_exam(data["id"],epoch=data["epoch"])
                return self.send_json({"saved":True})
            if self.path == "/api/exam/grade":
                self.library.grade_exam(data["id"],data["grades"],epoch=data["epoch"])
                return self.send_json({"saved":True})
            if self.path == "/api/sheet":
                return self.send_json({"id":self.library.save_sheet(data["pages"])})
            if self.path == "/api/lesson":
                self.library.save_lesson(data["topic"],data["completed"],data["notes"],day=study_day())
                return self.send_json({"saved":True})
            if self.path == "/api/practice/grade":
                return self.send_json(self.library.grade_practice(data["template"],data["variant"],data["answer"],study_day()))
            if self.path == "/api/tutor":
                topic = TOPIC_BY_ID.get(data.get("topic") or "")
                context = (f"App lesson summary for the selected topic (authored study aid, not professor material): {topic['title']}. "
                           f"{topic.get('theory', '')} Key formula: {topic.get('formula', '')}") if topic else ""
                passages = tutor.retrieve(self.library.tutor_rows(), data["question"] + " " + (topic["title"] if topic else ""))
                try:
                    return self.send_json(tutor.ask(data["question"], passages, context, data.get("history") or []))
                except tutor.TutorUnavailable as error:
                    return self.send_json({"error": str(error)}, 503)
            if self.path == "/api/homework/attempt":
                return self.send_json(self.library.homework_attempt(data["item"], data["answer"], study_day()))
            if self.path == "/api/homework/solution":
                return self.send_json(self.library.homework_solution(data["item"], data["attempt"]))
            if self.path == "/api/practice/assess":
                self.library.assess_practice(data["id"],data["result"])
                return self.send_json({"saved":True})
            if self.path == "/api/announcement":
                return self.send_json({"id":self.library.save_announcement(data)})
            if self.path == "/api/announcement/activate":
                self.library.activate_announcement(data["id"],data["resolve"])
                return self.send_json({"saved":True})
            if self.path == "/api/settings":
                self.library.save_settings(data)
                return self.send_json({"saved":True})
            if self.path == "/api/source-state":
                self.library.set_source_active(data["id"],data["active"])
                return self.send_json({"saved":True})
            if self.path == "/api/attempt":
                result = self.library.attempt(data["question"], data["mode"], data["answer"], "ungraded", study_day())
                return self.send_json({"id": result})
            if self.path == "/api/assess":
                self.library.assess(data["id"], data["result"])
                return self.send_json({"saved": True})
            if self.path == "/api/variation":
                case = euler_variation(data["index"])
                correct = grade_cutoff(data["answer"], case["cutoff"])
                description = f"Diagonal entries: -{case['a']}, -{case['b']}. Submitted cutoff: {data['answer']}"
                self.library.attempt(1, "variation", description, "correct" if correct else "incorrect", study_day())
                return self.send_json({"correct": correct, "cutoff": case["cutoff"]})
            if self.path == "/api/reveal":
                question = data["question"]
                if type(question) is not int or not 1 <= question <= 10:
                    raise ValueError("Invalid question.")
                _, _, _, _, hints, explanation = QUESTIONS[question - 1]
                mode = data["mode"]
                if mode == "guided":
                    return self.send_json({"hints": hints})
                if mode != "learn" and not any(
                    a["id"] == data.get("attempt") and a["question"] == question
                    for a in self.library.attempts()
                ):
                    raise ValueError("Submit your attempt to unlock the solution.")
                return self.send_json({"explanation": explanation, "steps": SOLUTION_STEPS[question]})
            self.send_json({"error": "Unknown action."}, 404)
        except Exception as error:
            self.log_error("Request failed: %s", error)
            message = str(error) if isinstance(error, ValueError) else "Could not process the file or request."
            self.send_json({"error": message}, 400)

    @classmethod
    def prepare_exam(cls):
        source = next((d for d in cls.library.documents() if d["hash"] == EXAM_HASH), None)
        output = cls.data_dir / "prompts"
        if source and not (output / ".layout-v2").exists():
            render_prompts(cls.library.source(source["id"])["body"], output)
            (output / ".layout-v2").touch()


def main():
    parser = argparse.ArgumentParser(description="Serve the Advanced Controls study workspace.")
    parser.add_argument("--import", dest="archive", type=Path)
    parser.add_argument("--port", type=int, default=18765)
    parser.add_argument("--data-dir", type=Path, default=DATA)
    args = parser.parse_args()
    Handler.data_dir = args.data_dir
    Handler.library = Library(Handler.data_dir / "course.sqlite")
    if args.archive:
        print(f"Imported {Handler.library.import_file(args.archive.name, args.archive.read_bytes())} sources.",
              flush=True)
    Handler.prepare_exam()
    server=ThreadingHTTPServer(("127.0.0.1", args.port), Handler)
    port=server.server_address[1]
    Handler.allowed_hosts = {f"127.0.0.1:{port}", f"localhost:{port}"}
    print(f"Advanced Controls workspace: http://127.0.0.1:{port}/", flush=True)
    server.serve_forever()


if __name__ == "__main__":
    main()

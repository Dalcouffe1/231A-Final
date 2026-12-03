import tempfile
import unittest
import sqlite3
from pathlib import Path
from study import Library


class ExamTests(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.library = Library(Path(self.folder.name) / "course.sqlite")

    def tearDown(self):
        self.folder.cleanup()

    def test_exam_timer_persistence_and_locked_submission(self):
        exam_id = self.library.start_exam("midterm", 180, "2026-11-18T12:00:00+00:00")
        self.library.save_exam(exam_id, {"1":"working"}, [1], {"1":42}, "2026-11-18T12:01:00+00:00")
        exam = self.library.get_exam(exam_id, "2026-11-18T12:02:00+00:00")
        self.assertEqual(exam["remaining"], 178*60)
        self.assertEqual(exam["answers"]["1"], "working")
        self.library.submit_exam(exam_id, "2026-11-18T14:59:00+00:00")
        self.assertEqual(self.library.get_exam(exam_id)["status"], "submitted")
        with self.assertRaises(ValueError):
            self.library.save_exam(exam_id, {"1":"edited"}, [], {}, "2026-11-18T15:01:00+00:00")
        self.assertEqual(self.library.attempts(), [])

    def test_expired_exam_rejects_late_answers(self):
        exam_id = self.library.start_exam("quiz", 15, "2026-11-18T12:00:00+00:00")
        with self.assertRaises(ValueError):
            self.library.save_exam(exam_id, {"1":"late"}, [], {}, "2026-11-18T12:16:00+00:00")
        self.assertEqual(self.library.get_exam(exam_id)["answers"], {})

    def test_four_page_sheet_export_and_version_restore(self):
        first = self.library.save_sheet(["Euler model", "KKT conditions", "LQR", "Terminal invariant set"])
        second = self.library.save_sheet(["Revised first page", "KKT conditions", "LQR", "Terminal invariant set"])
        self.assertGreater(second, first)
        self.assertEqual(len(self.library.get_sheet(first)["pages"]), 4)
        self.assertEqual(self.library.get_sheet(first)["pages"][0], "Euler model")
        with self.assertRaises(ValueError):
            self.library.save_sheet(["Only one page"])
        with self.assertRaises(ValueError):
            self.library.save_sheet(["long paragraph " * 5000, "", "", ""])

    def test_restore_is_validated_and_keeps_a_previous_backup(self):
        self.library.import_file("Before.txt", b"Euler model")
        backup = self.library.backup()
        self.library.import_file("After.txt", b"Riccati equation")
        self.library.restore(backup)
        self.assertEqual(len(self.library.documents()), 1)
        self.assertTrue(list((Path(self.folder.name)/"backups").glob("*.sqlite")))
        with self.assertRaises(ValueError):
            self.library.restore(b"not a database")
        self.assertEqual(len(self.library.documents()), 1)

    def test_same_schema_backup_with_bad_json_is_rejected_atomically(self):
        self.library.save_lesson("euler",True,"Valid notes")
        corrupt=sqlite3.connect(":memory:")
        corrupt.deserialize(self.library.backup())
        corrupt.execute("UPDATE lesson_progress SET reviewed_sources='oops'")
        corrupt.commit()
        body=corrupt.serialize()
        corrupt.close()
        with self.assertRaises(ValueError):
            self.library.restore(body)
        self.assertEqual(self.library.topic("euler")["progress"]["notes"],"Valid notes")

    def test_restore_accepts_initial_release_database(self):
        legacy=sqlite3.connect(":memory:")
        legacy.executescript("""
            CREATE TABLE sources(id INTEGER PRIMARY KEY,name TEXT NOT NULL,hash TEXT UNIQUE NOT NULL,body BLOB NOT NULL,added TEXT DEFAULT CURRENT_TIMESTAMP);
            CREATE TABLE passages(source_id INTEGER REFERENCES sources(id),label TEXT,content TEXT);
            CREATE TABLE attempts(id INTEGER PRIMARY KEY,question INTEGER,mode TEXT,answer TEXT,result TEXT,day TEXT);
            INSERT INTO attempts VALUES(1,1,'independent','A saved answer','correct','2026-11-16');
        """)
        body=legacy.serialize()
        legacy.close()
        self.library.restore(body)
        self.assertEqual(self.library.attempts()[0]["answer"],"A saved answer")

    def test_stale_exam_tab_cannot_mutate_a_restored_exam(self):
        from datetime import datetime,timezone
        now=datetime.now(timezone.utc).isoformat()
        exam_id=self.library.start_exam("midterm",180,now)
        record=self.library.get_exam(exam_id,now)
        snapshot=self.library.backup()
        self.library.restore(snapshot)
        with self.assertRaises(ValueError):
            self.library.save_exam(exam_id,{"1":"Stale edit"},{},{},now,epoch=record["epoch"])
        with self.assertRaises(ValueError):
            self.library.submit_exam(exam_id,now,epoch=record["epoch"])

    def test_disjoint_exam_patches_preserve_other_answers(self):
        exam_id=self.library.start_exam("midterm",180,"2026-11-18T12:00:00+00:00")
        self.library.save_exam(exam_id,{"1":"First tab"},[],{"1":25},"2026-11-18T12:01:00+00:00")
        self.library.save_exam(exam_id,{"2":"Second tab"},[],{"2":10},"2026-11-18T12:02:00+00:00")
        record=self.library.get_exam(exam_id,"2026-11-18T12:03:00+00:00")
        self.assertEqual(record["answers"],{"1":"First tab","2":"Second tab"})

    def test_out_of_order_network_save_keeps_the_newer_edit(self):
        now="2026-11-18T12:00:00+00:00"
        exam_id=self.library.start_exam("midterm",180,now)
        self.library.save_exam(exam_id,{"1":"Final edit"},{},{},now,edits={"answers":{"1":200},"flags":{}})
        self.library.save_exam(exam_id,{"1":"Older edit"},{},{},now,edits={"answers":{"1":100},"flags":{}})
        self.assertEqual(self.library.get_exam(exam_id,now)["answers"]["1"],"Final edit")


if __name__ == "__main__":
    unittest.main()

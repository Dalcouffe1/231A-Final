import tempfile
import unittest
import io
import zipfile
from pathlib import Path

from study import Library, extract


class LearningTests(unittest.TestCase):
    def test_office_import_reads_document_text_without_running_embedded_content(self):
        document = io.BytesIO()
        with zipfile.ZipFile(document,"w") as archive:
            archive.writestr("word/document.xml",
                             '<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"><w:body><w:p><w:r><w:t>KKT stationarity</w:t></w:r></w:p></w:body></w:document>')
        self.assertIn("KKT stationarity",extract("notes.docx",document.getvalue())[0][1])
        deck = io.BytesIO()
        with zipfile.ZipFile(deck,"w") as archive:
            archive.writestr("ppt/slides/slide2.xml",'<p xmlns:a="urn:a"><a:t>Recursive feasibility</a:t></p>')
            archive.writestr("ppt/slides/slide1.xml",'<p xmlns:a="urn:a"><a:t>MPC</a:t></p>')
        self.assertEqual([label for label,_ in extract("slides.pptx",deck.getvalue())],["Slide 1","Slide 2"])

    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.library = Library(Path(self.folder.name) / "course.sqlite")

    def tearDown(self):
        self.folder.cleanup()

    def test_ingestion_links_new_sources_and_preserves_lesson_revision(self):
        self.library.import_file("Lecture.txt", b"Recursive feasibility and terminal invariant sets.")
        topic = self.library.topic("mpc-feasibility")
        self.assertEqual(len(topic["sources"]), 1)
        self.library.save_lesson("mpc-feasibility", True, "Remember the shifted candidate.")
        self.library.import_file("New lecture.txt", b"Recursive feasibility under tightened constraints.")
        topic = self.library.topic("mpc-feasibility")
        self.assertTrue(topic["progress"]["completed"])
        self.assertEqual(topic["progress"]["notes"], "Remember the shifted candidate.")
        self.assertEqual(len(topic["new_sources"]), 1)
        self.assertEqual(self.library.attempts(), [])

    def test_direct_revised_upload_matches_a_unique_archive_filename(self):
        package=io.BytesIO()
        with zipfile.ZipFile(package,"w") as archive:
            archive.writestr("Annotated Lecture Slides/Review.txt","Euler old content")
        self.library.import_file("bundle.zip",package.getvalue())
        self.library.import_file("Review.txt",b"Euler updated content")
        self.assertEqual(len(self.library.search("old content")),0)
        active=[d for d in self.library.documents() if d["active"]]
        self.assertEqual([d["name"] for d in active],["Annotated Lecture Slides/Review.txt"])

    def test_announcement_preview_conflict_and_explicit_resolution(self):
        first = self.library.save_announcement({
            "text": "The final includes Questions 2, 4, 7, and 10 from the midterm.",
            "source": "Professor announcement", "day": "2026-11-18",
            "kind": "confirmed", "topic": "", "impact": "emphasize", "repeats": [2, 4, 7, 10],
        })
        self.assertEqual(self.library.intelligence()["repeats"], [])
        self.library.activate_announcement(first, False)
        self.assertEqual(self.library.intelligence()["repeats"], [2, 4, 7, 10])
        second = self.library.save_announcement({
            "text": "The final includes Questions 1, 3, 5, and 6.",
            "source": "Professor correction", "day": "2026-11-19",
            "kind": "confirmed", "topic": "", "impact": "emphasize", "repeats": [1, 3, 5, 6],
        })
        with self.assertRaises(ValueError):
            self.library.activate_announcement(second, False)
        self.library.activate_announcement(second, True)
        self.assertEqual(self.library.intelligence()["repeats"], [1, 3, 5, 6])
        self.assertEqual(len(self.library.announcements()), 2)

    def test_speculation_does_not_change_priorities(self):
        announcement = self.library.save_announcement({
            "text": "Maybe Question 1 returns.", "source": "Personal guess", "day": "2026-11-18",
            "kind": "speculation", "topic": "euler", "impact": "emphasize", "repeats": [],
        })
        with self.assertRaises(ValueError):
            self.library.activate_announcement(announcement, False)
        self.assertEqual(self.library.intelligence()["priorities"], {})

    def test_replacing_topic_emphasis_keeps_repeat_claim_and_record_only_is_neutral(self):
        def add(topic, impact, repeats):
            return self.library.save_announcement({"text":"Professor information","source":"Course announcement",
                "day":"2026-11-18","kind":"confirmed","topic":topic,"impact":impact,"repeats":repeats})
        self.library.activate_announcement(add("kkt","emphasize",[1,2,3,4]),False)
        self.library.activate_announcement(add("kkt","deemphasize",[]),True)
        self.library.activate_announcement(add("kkt","neutral",[]),False)
        self.assertEqual(self.library.intelligence()["repeats"],[1,2,3,4])
        self.assertEqual(self.library.intelligence()["priorities"]["kkt"],"deemphasize")

    def test_effective_announcement_uses_approval_order(self):
        older=self.library.save_announcement({"text":"Reduce KKT","source":"First","day":"2026-11-18",
            "kind":"confirmed","topic":"kkt","impact":"deemphasize","repeats":[]})
        newer=self.library.save_announcement({"text":"Increase KKT and identify repeats","source":"Second","day":"2026-11-18",
            "kind":"confirmed","topic":"kkt","impact":"emphasize","repeats":[1,2,3,4]})
        self.library.activate_announcement(newer,False)
        self.library.activate_announcement(older,True)
        self.assertEqual(self.library.intelligence()["priorities"]["kkt"],"deemphasize")
        self.assertEqual(self.library.intelligence()["repeats"],[1,2,3,4])

    def test_rollback_restores_previous_document_without_losing_attempts(self):
        self.library.import_file("Lecture.txt", b"Euler discretization")
        self.library.import_file("Lecture.txt", b"Euler discretization revised with an example")
        self.library.attempt(1, "independent", "Answer", "correct", "2026-11-18")
        current = next(s for s in self.library.documents() if s["active"])
        self.library.set_source_active(current["id"], False)
        self.assertEqual(len(self.library.search("revised")), 0)
        self.assertEqual(len(self.library.attempts()), 1)
        self.library.set_source_active(current["id"], True)
        self.assertEqual(len(self.library.search("revised")), 1)

    def test_plan_respects_available_days_budget_and_priorities(self):
        self.library.save_settings({"minutes": 45, "days": [2, 4], "intensity": "balanced"})
        plan = self.library.plan("2026-11-18")
        self.assertTrue(plan["days"])
        self.assertEqual(plan["days"][0]["day"], "2026-11-18")
        for day in plan["days"]:
            from datetime import date
            self.assertIn(date.fromisoformat(day["day"]).weekday(), [2, 4])
            self.assertLessEqual(sum(t["minutes"] for t in day["tasks"]), 45)
        self.assertEqual(plan["days"][0]["tasks"][0]["kind"], "midterm")


if __name__ == "__main__":
    unittest.main()

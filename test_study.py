import io
import tempfile
import unittest
import zipfile
from pathlib import Path

from study import Library, review_status
from midterm import euler_variation, grade_cutoff


class StudyTests(unittest.TestCase):
    def test_euler_variation_strict_cutoffs(self):
        self.assertEqual(euler_variation(0)["cutoff"], 2)
        self.assertEqual(euler_variation(1)["cutoff"], 5)
        self.assertTrue(grade_cutoff("10/2", 5))
        self.assertTrue(grade_cutoff("5.0000001", 5))
        self.assertFalse(grade_cutoff("4.99", 5))
        with self.assertRaises(ValueError):
            grade_cutoff("0/0", 5)

    def test_updates_preserve_history_and_skip_duplicate_content(self):
        with tempfile.TemporaryDirectory() as folder:
            library = Library(Path(folder) / "course.sqlite")
            library.import_file("Lecture.txt", b"Euler discretization")
            library.attempt(1, "independent", "0 < h < 4", "correct", "2026-11-16")
            self.assertEqual(library.import_file("Copy.txt", b"Euler discretization"), 0)
            self.assertEqual(library.import_file("Lecture.txt", b"Zero-order hold"), 1)
            self.assertEqual(len(library.documents()), 2)
            self.assertEqual(len(library.attempts()), 1)

    def test_rejects_unsafe_zip_without_partial_import(self):
        stream = io.BytesIO()
        with zipfile.ZipFile(stream, "w") as archive:
            archive.writestr("Lecture.txt", "LQR")
            archive.writestr("../outside.txt", "unsafe")
        with tempfile.TemporaryDirectory() as folder:
            library = Library(Path(folder) / "course.sqlite")
            with self.assertRaises(ValueError):
                library.import_file("Bundle.zip", stream.getvalue())
            self.assertEqual(library.documents(), [])

    def test_guidance_and_same_day_repeats_do_not_count_as_mastery(self):
        guided = {"mode": "guided", "result": "correct", "day": "2026-11-16"}
        independent = {**guided, "mode": "independent"}
        self.assertFalse(review_status([guided, independent, independent])["mastered"])
        next_day = {**independent, "day": "2026-11-17"}
        self.assertTrue(review_status([independent, next_day])["mastered"])


if __name__ == "__main__":
    unittest.main()

import unittest
from unittest import mock

import tutor


ROWS = [
    {"id": 1, "name": "Annotated Lecture Slides/MPC.pdf", "label": "Page 55", "content": "Recursive feasibility: shift the optimal sequence and append zero; terminal constraint x_N = 0."},
    {"id": 2, "name": "Homeworks/HW2.ipynb", "label": "Cell 3 (markdown)", "content": "Linear program with norms and epigraph variables."},
    {"id": 3, "name": "Blank Lecture Slides/MPC.pdf", "label": "Page 55", "content": "Recursive feasibility terminal constraint."},
    {"id": 4, "name": "Labs/Lab1.pdf", "label": "Page 2", "content": ""},
]


class RetrievalTests(unittest.TestCase):
    def test_ranks_relevant_passages_and_prefers_annotated(self):
        hits = tutor.retrieve(ROWS, "How do I prove recursive feasibility with a terminal constraint?", k=2)
        self.assertEqual([h["id"] for h in hits], [1, 3])

    def test_no_terms_returns_nothing(self):
        self.assertEqual(tutor.retrieve(ROWS, "what is it?"), [])

    def test_context_labels_sources(self):
        text = tutor.source_block(tutor.retrieve(ROWS, "epigraph linear program", k=1))
        self.assertIn("[S1] Homeworks/HW2.ipynb · Cell 3 (markdown)", text)


class AvailabilityTests(unittest.TestCase):
    def test_unavailable_without_sdk_or_credentials(self):
        with mock.patch.object(tutor, "anthropic", None):
            status = tutor.status()
            self.assertFalse(status["available"])
            self.assertIn("pip install anthropic", status["reason"])
            with self.assertRaises(tutor.TutorUnavailable):
                tutor.ask("What is KKT?", [], "")

    def test_rejects_empty_or_huge_questions(self):
        with self.assertRaises(ValueError):
            tutor.ask("   ", [], "")
        with self.assertRaises(ValueError):
            tutor.ask("x" * 5000, [], "")


if __name__ == "__main__":
    unittest.main()

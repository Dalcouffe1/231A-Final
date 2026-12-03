import io
import json
import tempfile
import unittest
from pathlib import Path

from pypdf import PdfWriter

from assignments import notebook_items, assignment_key
from study import Library


def notebook(cells):
    return json.dumps({"cells": [{"cell_type": kind, "source": [text], "outputs": []} if kind == "code"
                                 else {"cell_type": kind, "source": [text]} for kind, text in cells]}).encode()


BLANK = [
    ("markdown", "# Assignment 6: MPC"),
    ("markdown", "# 1. Stability\nConsider $x_{k+1}=x_k+u_k$."),
    ("markdown", "**Part (a)** For $T=1$ find $u_0^\\star$."),
    ("markdown", "### <font color=red> Deliverable 1a (3 pts): Write your answer below."),
    ("markdown", "**Part (b)** Simulate it."),
    ("markdown", "### <font color=red> Deliverable 1b (5 pts): write your answer in the code cell below </font>"),
    ("code", "# YOUR CODE HERE"),
]
SOLUTION = BLANK[:4] + [("markdown", "$u_0^\\star=-\\frac{P}{1+P}x_0$")] + BLANK[4:6] + [("code", "x = simulate()")]


def pdf(pages, width=612):
    writer = PdfWriter()
    for _ in range(pages):
        writer.add_blank_page(width, 792)
    out = io.BytesIO()
    writer.write(out)
    return out.getvalue()


class NotebookSplitTests(unittest.TestCase):
    def rows(self, cells):
        return [(f"Cell {i} ({kind})", text) for i, (kind, text) in enumerate(cells, 1)]

    def test_deliverables_become_items_with_matching_solutions(self):
        items = notebook_items("HW6", self.rows(BLANK), self.rows(SOLUTION))
        self.assertEqual([i["id"] for i in items], ["HW6:1a", "HW6:1b"])
        written, code = items
        self.assertEqual((written["kind"], written["points"]), ("written", 3))
        self.assertEqual(code["kind"], "code")
        self.assertIn("Part (a)", " ".join(c["text"] for c in written["prompt"]))
        self.assertIn("Stability", " ".join(c["text"] for c in written["prompt"]))
        self.assertNotIn("Part (b)", " ".join(c["text"] for c in written["prompt"]))
        self.assertIn("frac{P}{1+P}", " ".join(c["text"] for c in written["solution"]))
        self.assertIn("simulate", " ".join(c["text"] for c in code["solution"]))

    def test_real_notebook_layouts(self):
        blank = [("markdown", "# 5. KKT practice"), ("markdown", "**Part (a)** min z1"),
                 ("markdown", "### <font color=red> Deliverable 5 (5 pts): submit your written answer </font>"),
                 ("markdown", "**Part (b)** min 3z1+z2"), ("markdown", "**Part (c)** min z1^2"),
                 ("markdown", "### <font color=red> Deliverable 6a (1 pts): write your answer below </font>"),
                 ("markdown", "**Part b:** Explain ZOH."),
                 ("markdown", "### <font color=red> Deliverable 6b (2 pts): write your answer below </font>")]
        solution = [blank[0], blank[1], ("markdown", "### <font color=red> Deliverable 5a (5 pts): submit your written answer </font>"),
                    ("markdown", "**Stationarity (a):** u = 2"), blank[3], ("markdown", "**Stationarity (b):** u = 3"), blank[4],
                    ("markdown", "### <font color=red> Deliverable 6a (1 pts): write your answer below </font> The policy is greedy."),
                    blank[6], blank[7], ("markdown", "**Part b:** ZOH is exact at samples.")]
        items = {i["id"]: i for i in notebook_items("HW3", self.rows(blank), self.rows(solution))}
        parent = items["HW3:5"]
        prompt = " ".join(c["text"] for c in parent["prompt"])
        self.assertTrue(all(part in prompt for part in ("Part (a)", "Part (b)", "Part (c)")))
        answer = " ".join(c["text"] for c in parent["solution"])
        self.assertIn("Stationarity (a)", answer)
        self.assertIn("Stationarity (b)", answer)
        self.assertNotIn("min 3z1", answer)
        self.assertIn("greedy", " ".join(c["text"] for c in items["HW3:6a"]["solution"]))
        self.assertIn("exact at samples", " ".join(c["text"] for c in items["HW3:6b"]["solution"]))
        self.assertNotIn("Explain ZOH", " ".join(c["text"] for c in items["HW3:6a"]["prompt"]))
        self.assertNotIn("min 3z1", " ".join(c["text"] for c in items["HW3:6a"]["prompt"]))

    def test_heading_first_layout_and_wrapper_skipped(self):
        blank = [("markdown", "# Question 4. ZOH\nPart a: derive the ZOH model."),
                 ("markdown", "### <font color=red> Deliverable 4b (5 pts): write your answer in your pdf submission </font>"),
                 ("markdown", "**Part b:** What differs between Euler and ZOH?"), ("markdown", "--------------"),
                 ("markdown", "# Question 6. HW3 Summary/Wrapper\nRate your confidence in your homework solutions."),
                 ("markdown", "### <font color=red> Deliverable 5 (5 pts): Write your answer in a text cell here </font>")]
        items = {i["id"]: i for i in notebook_items("HW1", self.rows(blank), None)}
        self.assertIn("What differs", " ".join(c["text"] for c in items["HW1:4b"]["prompt"]))
        self.assertNotIn("HW1:5", items)

    def test_missing_solution_is_reported(self):
        items = notebook_items("HW7", self.rows(BLANK), None)
        self.assertTrue(all(i["solution"] is None for i in items))

    def test_assignment_keys(self):
        self.assertEqual(assignment_key("Homeworks/HW6_MPC_blank_F26.ipynb"), ("HW6", "blank"))
        self.assertEqual(assignment_key("Homeworks/HW5_DP_solution_F26.ipynb"), ("HW5", "solution"))
        self.assertEqual(assignment_key("Homeworks/HW1_modeling_F26.ipynb"), ("HW1", "blank"))
        self.assertEqual(assignment_key("Labs/lab4_optimizationIII_blank.pdf"), ("Lab4", "blank"))
        self.assertEqual(assignment_key("Labs/Lab2_opitmizationI_written_solution.pdf"), ("Lab2", "solution"))
        self.assertIsNone(assignment_key("Labs/Lab2_optimizationI_F26.ipynb"))


class HomeworkLibraryTests(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.library = Library(Path(self.folder.name) / "db.sqlite")
        self.library.import_file("Homeworks/HW6_MPC_blank_F26.ipynb", notebook(BLANK))
        self.library.import_file("Homeworks/HW6_MPC_solution_F26.ipynb", notebook(SOLUTION))
        self.library.import_file("Labs/Lab8_DP_F26_blank.pdf", pdf(2))
        self.library.import_file("Labs/Lab8_DP_F26_solution.pdf", pdf(2, width=600))

    def tearDown(self):
        self.folder.cleanup()

    def test_listing_includes_notebook_and_scanned_items(self):
        ids = {i["id"] for i in self.library.homework()}
        self.assertTrue({"HW6:1a", "HW6:1b", "Lab8:p1", "Lab8:p2"} <= ids)
        lab = next(i for i in self.library.homework() if i["id"] == "Lab8:p1")
        self.assertEqual((lab["kind"], lab["topic"]), ("written", "dp"))

    def test_solution_requires_an_attempt_and_attempt_counts_as_practice(self):
        item = self.library.homework_item("HW6:1a")
        self.assertNotIn("solution", item)
        with self.assertRaises(ValueError):
            self.library.homework_solution("HW6:1a", attempt=None)
        result = self.library.homework_attempt("HW6:1a", "u0 = -P/(1+P) x0", "2026-12-01")
        solution = self.library.homework_solution("HW6:1a", attempt=result["id"])
        self.assertIn("frac{P}{1+P}", json.dumps(solution["solution"]))
        self.library.assess_practice(result["id"], "partial")
        attempt = self.library.practice_attempts()[-1]
        self.assertEqual((attempt["template"], attempt["topic"], attempt["result"]), ("hw:HW6:1a", "lyapunov", "partial"))

    def test_scanned_item_points_at_paired_pages(self):
        item = self.library.homework_item("Lab8:p2")
        self.assertEqual(item["blank_page"]["page"], 2)
        attempt = self.library.homework_attempt("Lab8:p2", "my work", "2026-12-01")
        solution = self.library.homework_solution("Lab8:p2", attempt=attempt["id"])
        self.assertEqual(solution["solution_page"]["page"], 2)

    def test_unknown_item(self):
        with self.assertRaises(ValueError):
            self.library.homework_item("HW99:1a")


if __name__ == "__main__":
    unittest.main()

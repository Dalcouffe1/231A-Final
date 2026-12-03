import tempfile
import unittest
from pathlib import Path

from rewards import study_rewards
from study import Library


class RewardTests(unittest.TestCase):
    def rewards(self, attempts=(), practice=(), topics=(), reviews=(), today="2026-11-18"):
        return study_rewards(list(attempts), list(practice), list(topics), list(reviews), today)

    def attempt(self, day="2026-11-18", result="correct", mode="independent", question=1):
        return dict(day=day, result=result, mode=mode, question=question)

    def test_ungraded_work_and_future_records_earn_nothing(self):
        result = self.rewards([self.attempt(result="ungraded"), self.attempt(day="2026-11-19")])
        self.assertEqual(result["xp"], 0)
        self.assertEqual(result["streak"], 0)

    def test_future_lesson_is_not_reclassified_as_undated_legacy_progress(self):
        topics = [dict(id="euler", completed=True, module=0)]
        reviews = [dict(topic="euler", day="2026-11-19")]
        self.assertEqual(self.rewards(topics=topics, reviews=reviews)["xp"], 0)

    def test_same_question_awards_best_result_once_per_day(self):
        attempts = [self.attempt(result="incorrect"), self.attempt(mode="guided"),
                    self.attempt(), self.attempt()]
        self.assertEqual(self.rewards(attempts)["xp"], 30)
        attempts.append(self.attempt(day="2026-11-17", mode="retention"))
        result = self.rewards(attempts)
        self.assertEqual(result["xp"], 70)
        self.assertEqual(result["streak"], 2)

    def test_practice_caps_across_variants(self):
        records = [dict(template="lqr-gain", result="correct", day="2026-11-18", variant=i) for i in range(8)]
        self.assertEqual(self.rewards(practice=records)["xp"], 20)

    def test_daily_quests_and_historical_lessons(self):
        topics = [dict(id="euler", completed=True, module=0), dict(id="zoh", completed=True, module=0)]
        reviews = [dict(topic="euler", day="2026-11-18")]
        practice = [dict(template="lqr-gain", result="correct", day="2026-11-18")]
        result = self.rewards([self.attempt()], practice, topics, reviews)
        self.assertEqual(result["xp"], 140)  # 50 lessons + 30 midterm + 20 practice + 40 quest bonus
        self.assertEqual(result["today_xp"], 115)  # legacy lesson has no invented study day
        self.assertTrue(all(q["done"] for q in result["quests"]))
        self.assertEqual(self.rewards(topics=topics)["streak"], 0)

    def test_streak_allows_today_to_be_incomplete_and_breaks_after_a_gap(self):
        attempts = [self.attempt(day="2026-11-16"), self.attempt(day="2026-11-17")]
        self.assertEqual(self.rewards(attempts)["streak"], 2)
        self.assertEqual(self.rewards(attempts, today="2026-11-19")["streak"], 0)

    def test_only_independent_correct_days_unlock_mastery_badge(self):
        guided = [self.attempt(day="2026-11-17", mode="guided"), self.attempt(mode="guided")]
        badges = {b["id"]: b["earned"] for b in self.rewards(guided)["badges"]}
        self.assertFalse(badges["mastery"])
        independent = [self.attempt(day="2026-11-17"), self.attempt()]
        badges = {b["id"]: b["earned"] for b in self.rewards(independent)["badges"]}
        self.assertTrue(badges["mastery"])

    def test_lesson_rewards_survive_toggle_and_backup_restore(self):
        with tempfile.TemporaryDirectory() as folder:
            library = Library(Path(folder) / "course.sqlite")
            library.save_lesson("euler", True, "Recall the stability bound", day="2026-11-17")
            library.save_lesson("euler", False, "Revisiting it", day="2026-11-18")
            library.save_lesson("euler", True, "Reviewed again", day="2026-11-18")
            result = library.rewards("2026-11-18")
            self.assertEqual(result["xp"], 25)
            self.assertEqual(result["today_xp"], 0)
            self.assertTrue(result["quests"][0]["done"])
            self.assertEqual(result["streak"], 2)
            backup = library.backup()
            library.restore(backup)
            self.assertEqual(library.rewards("2026-11-18")["xp"], 25)


if __name__ == "__main__":
    unittest.main()

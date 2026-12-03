"""Study experience derived from saved work; independent mastery stays separate."""
from collections import defaultdict
from datetime import date, timedelta


def study_rewards(attempts, practice, topics, reviews, today):
    current = date.fromisoformat(today)
    awards = {}
    midterm_days, practice_days, lesson_days = set(), set(), set()
    correct_methods = set()
    independent = defaultdict(set)

    def award(key, day, points):
        awards[(key, day)] = max(awards.get((key, day), 0), points)

    for attempt in attempts:
        day, result = attempt["day"], attempt["result"]
        if day > today or result not in {"correct", "partial", "incorrect"}:
            continue
        if attempt["mode"] == "variation":
            award("practice:euler-variation", day, 20 if result == "correct" else 10)
            if result == "correct":
                practice_days.add(day)
                correct_methods.add("euler-variation")
            continue
        points = 15 + (15 if result == "correct" else 0)
        if attempt["mode"] == "guided":
            points = 10 + (10 if result == "correct" else 0)
        elif attempt["mode"] == "retention":
            points += 10
        award(f"midterm:{attempt['question']}", day, points)
        midterm_days.add(day)
        if attempt["mode"] in {"independent", "retention"} and result == "correct":
            independent[attempt["question"]].add(day)

    for attempt in practice:
        day, result = attempt["day"], attempt["result"]
        if day > today or result not in {"correct", "partial", "incorrect"}:
            continue
        award("practice:" + attempt["template"], day, 20 if result == "correct" else 10)
        if result == "correct":
            practice_days.add(day)
            correct_methods.add(attempt["template"])

    first_reviews = {}
    recorded_first_reviews = {review["topic"] for review in reviews if review.get("first", True)}
    for review in reviews:
        day = review.get("day")
        if day is not None and day > today:
            continue
        if day:
            lesson_days.add(day)
        if review.get("first", True):
            first_reviews.setdefault(review["topic"], day)
    for topic in topics:
        if topic["completed"] and topic["id"] not in recorded_first_reviews:
            first_reviews.setdefault(topic["id"], None)
    for topic, day in first_reviews.items():
        award("lesson:" + topic, day, 25)
        if day:
            lesson_days.add(day)
    for day in midterm_days & practice_days & lesson_days:
        award("daily-quests", day, 40)

    active_days = {day for (_, day) in awards if day} | lesson_days
    cursor = current if today in active_days else current - timedelta(days=1)
    streak = 0
    while cursor.isoformat() in active_days:
        streak += 1
        cursor -= timedelta(days=1)
    xp = sum(awards.values())
    level = xp // 200 + 1
    mastered = sum(len(days) >= 2 for days in independent.values())
    reviewed_modules = []
    for module in range(4):
        eligible = [t for t in topics if t["module"] == module and not t.get("awaiting")]
        if eligible and all(t["id"] in first_reviews for t in eligible):
            reviewed_modules.append(module)
    badges = [
        ("first", "First step", "Save your first lesson review or assessed attempt.", xp > 0),
        ("rhythm", "Finding your rhythm", "Study on three different days.", len(active_days) >= 3),
        ("methods", "Method explorer", "Correctly practice five different generated methods.", len(correct_methods) >= 5),
        ("module", "Module complete", "Review every available lesson in one module.", bool(reviewed_modules)),
        ("mastery", "Retrieval ready", "Master one original question on two independent study days.", mastered >= 1),
        ("all", "Ten for ten", "Master all ten original midterm questions.", mastered == 10),
    ]
    return {
        "xp": xp, "today_xp": sum(points for (_, day), points in awards.items() if day == today),
        "level": level, "level_xp": xp % 200, "level_target": 200,
        "next_level_xp": 200 - xp % 200, "streak": streak, "active_days": len(active_days),
        "week": [{"day": (current - timedelta(days=offset)).isoformat(),
                  "active": (current - timedelta(days=offset)).isoformat() in active_days}
                 for offset in range(6, -1, -1)],
        "quests": [
            {"id": "lesson", "title": "Review a lesson", "detail": "Review a lesson and save your notes.",
             "done": today in lesson_days, "href": "#curriculum"},
            {"id": "midterm", "title": "Reflect on an original problem", "detail": "Submit and assess a midterm attempt.",
             "done": today in midterm_days, "href": "#midterm"},
            {"id": "practice", "title": "Solve a practice variation", "detail": "Get a generated practice problem correct.",
             "done": today in practice_days, "href": "#practice"},
        ],
        "badges": [{"id": key, "title": title, "description": description, "earned": earned}
                   for key, title, description, earned in badges],
    }

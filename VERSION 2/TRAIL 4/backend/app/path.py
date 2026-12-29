"""The learning path: which steps are done, what is unlocked, and what to review.

A unit has five steps. Passing its test finishes the unit, whatever else is done, so nobody has to
repeat what they already know. Finishing a unit unlocks the next one. Passing a level test finishes
every unit in that level.
"""

from datetime import timedelta

from sqlalchemy.orm import Session

from .content import LEVELS, UNIT_BY_ID, UNIT_OF, UNITS
from .models import Activity, ItemMemory, Learner, utcnow

ACTIVITY_KINDS = ("lesson", "match", "listening", "speaking", "test", "checkpoint", "review", "quiz", "conversation")
STEPS = ("learn", "match", "listen", "speak", "test")
PASS_PERCENT = 80
SPEAK_GOAL = 4
TEST_SIZE = 8
CHECKPOINT_SIZE = 12
REVIEW_SIZE = 10

# Days until an item is asked again, by box. A right answer moves it up one box, a wrong one back to the start.
REVIEW_DAYS = (0, 1, 3, 7, 14, 30)


def test_size(unit_id: str) -> int:
    return min(TEST_SIZE, len(UNIT_BY_ID[unit_id]["phrases"]))


def speak_goal(unit_id: str) -> int:
    return min(SPEAK_GOAL, len(UNIT_BY_ID[unit_id]["phrases"]))


def path_view(learner: Learner, db: Session) -> dict:
    rows = db.query(Activity).filter_by(learner_id=learner.id, language=learner.target_language).all()
    finished = {(row.kind, row.ref) for row in rows}
    passed = {(row.kind, row.ref) for row in rows if row.score is not None and row.score >= PASS_PERCENT}
    best_test: dict[str, int] = {}
    for row in rows:
        if row.kind == "test" and row.score is not None:
            best_test[row.ref] = max(row.score, best_test.get(row.ref, 0))

    levels, next_step, open_next = [], None, True
    for level in LEVELS:
        level_passed = ("checkpoint", level["id"]) in passed
        level_unlocked = open_next
        units = []
        for unit_id in level["units"]:
            unit = UNIT_BY_ID[unit_id]
            spoken = sum(("speaking", phrase_id) in passed for phrase_id in unit["phrases"])
            steps = {
                "learn": ("lesson", unit_id) in finished,
                "match": ("match", unit_id) in finished,
                "listen": ("listening", unit_id) in finished,
                "speak": spoken >= speak_goal(unit_id),
                "test": ("test", unit_id) in passed,
            }
            completed = steps["test"] or level_passed
            unlocked = open_next or completed
            if unlocked and not completed and next_step is None:
                next_step = {"unit_id": unit_id, "step": next(step for step in STEPS if not steps[step])}
            units.append({
                "id": unit_id, "title": unit["title"], "summary": unit["summary"], "kind": unit["kind"],
                "size": len(unit["phrases"]), "unlocked": unlocked, "completed": completed, "steps": steps,
                "spoken": min(spoken, speak_goal(unit_id)), "speak_goal": speak_goal(unit_id),
                "best_test": best_test.get(unit_id),
            })
            open_next = completed
        levels.append({
            "id": level["id"], "title": level["title"], "summary": level["summary"], "scenario": level["scenario"],
            "unlocked": level_unlocked or any(unit["unlocked"] for unit in units),
            "completed": all(unit["completed"] for unit in units), "units": units,
        })

    memory = db.query(ItemMemory).filter_by(learner_id=learner.id, language=learner.target_language).all()
    now = utcnow()
    done = sum(unit["completed"] for level in levels for unit in level["units"])
    return {
        "levels": levels, "next": next_step, "units_done": done, "units_total": len(UNITS),
        "review_due": sum(item.due_at <= now and item.phrase_id in UNIT_OF for item in memory),
        "items_known": sum(item.box > 0 for item in memory),
        "pass_percent": PASS_PERCENT,
    }


def _memory(learner: Learner, phrase_ids: list[str], db: Session) -> dict[str, ItemMemory]:
    rows = db.query(ItemMemory).filter(
        ItemMemory.learner_id == learner.id, ItemMemory.language == learner.target_language,
        ItemMemory.phrase_id.in_(phrase_ids)).all()
    return {row.phrase_id: row for row in rows}


def introduce(learner: Learner, unit_id: str, db: Session) -> None:
    """New items from a lesson come up for review the next day."""
    phrase_ids = UNIT_BY_ID[unit_id]["phrases"]
    known = _memory(learner, phrase_ids, db)
    for phrase_id in phrase_ids:
        if phrase_id not in known:
            db.add(ItemMemory(learner_id=learner.id, language=learner.target_language, phrase_id=phrase_id,
                              box=0, due_at=utcnow() + timedelta(days=1)))


def remember(learner: Learner, results: dict[str, bool], db: Session) -> None:
    now = utcnow()
    known = _memory(learner, list(results), db)
    for phrase_id, correct in results.items():
        item = known.get(phrase_id)
        if item is None:
            item = ItemMemory(learner_id=learner.id, language=learner.target_language, phrase_id=phrase_id, box=0, due_at=now)
            db.add(item)
        if not correct:
            item.box, item.due_at = 0, now
        elif item.box == 0 or item.due_at <= now:
            # Answering again before it is due does not move it further, so cramming does not count as remembering.
            item.box = min(item.box + 1, len(REVIEW_DAYS) - 1)
            item.due_at = now + timedelta(days=REVIEW_DAYS[item.box])


def due_items(learner: Learner, db: Session) -> list[str]:
    rows = (db.query(ItemMemory)
            .filter(ItemMemory.learner_id == learner.id, ItemMemory.language == learner.target_language,
                    ItemMemory.due_at <= utcnow())
            .order_by(ItemMemory.box, ItemMemory.due_at).all())
    return [row.phrase_id for row in rows if row.phrase_id in UNIT_OF][:REVIEW_SIZE]

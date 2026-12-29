from datetime import timedelta

import pytest

from app.content import LEVELS, PHRASES, UNIT_BY_ID
from app.models import ItemMemory

LEARNER = {"name": "Asha", "base_language": "en-IN", "target_language": "te-IN"}


@pytest.fixture()
def learner_id(client):
    return client.post("/learners", json=LEARNER).json()["id"]


def path(client, learner_id):
    data = client.get(f"/path/{learner_id}").json()
    data["units"] = {unit["id"]: unit for level in data["levels"] for unit in level["units"]}
    return data


def finish(client, learner_id, kind, ref, wrong=0):
    questions = client.get("/exercises", params={"target": "te-IN", "base": "en-IN", "kind": kind, "ref": ref}).json()["questions"]
    answers = [{"phrase_id": q["phrase"]["id"], "chosen_id": "" if i < wrong else q["phrase"]["id"]}
               for i, q in enumerate(questions)]
    return client.post("/exercises/complete", json={"learner_id": learner_id, "kind": kind, "ref": ref, "answers": answers})


def test_new_learner_starts_at_the_first_unit(client, learner_id):
    data = path(client, learner_id)
    assert data["next"] == {"unit_id": "greetings", "step": "learn"}
    assert [unit for unit, view in data["units"].items() if view["unlocked"]] == ["greetings"]
    assert [level["unlocked"] for level in data["levels"]] == [True, False, False]
    assert data["units_total"] == 13 and data["review_due"] == 0


def test_steps_are_ticked_in_order_and_the_test_unlocks_the_next_unit(client, learner_id):
    client.post("/lessons/complete", json={"learner_id": learner_id, "unit_id": "greetings"})
    assert path(client, learner_id)["next"]["step"] == "match"
    client.post("/match/complete", json={"learner_id": learner_id, "unit_id": "greetings", "mistakes": 2})
    assert path(client, learner_id)["next"]["step"] == "listen"
    finish(client, learner_id, "listening", "greetings")
    assert path(client, learner_id)["next"]["step"] == "speak"
    for phrase_id in UNIT_BY_ID["greetings"]["phrases"][:4]:
        text = PHRASES["te-IN"][phrase_id]["text"]
        client.post("/speaking/check", json={"learner_id": learner_id, "target": text, "transcript": text, "phrase_id": phrase_id})
    assert path(client, learner_id)["next"]["step"] == "test"
    assert not path(client, learner_id)["units"]["introductions"]["unlocked"]
    assert finish(client, learner_id, "test", "greetings").json()["passed"] is True
    data = path(client, learner_id)
    assert data["units"]["greetings"]["completed"] and data["units"]["introductions"]["unlocked"]
    assert data["next"] == {"unit_id": "introductions", "step": "learn"}


def test_failed_test_does_not_unlock_and_misses_come_up_for_review(client, learner_id):
    assert finish(client, learner_id, "test", "greetings", wrong=2).json()["passed"] is False
    data = path(client, learner_id)
    assert not data["units"]["greetings"]["completed"] and data["units"]["greetings"]["best_test"] == 60
    assert data["review_due"] == 2
    questions = client.get(f"/review/{learner_id}").json()["questions"]
    answers = [{"phrase_id": q["phrase"]["id"], "chosen_id": q["phrase"]["id"]} for q in questions]
    client.post("/exercises/complete", json={"learner_id": learner_id, "kind": "review", "answers": answers})
    assert path(client, learner_id)["review_due"] == 0
    assert path(client, learner_id)["items_known"] == 5


def test_level_test_finishes_the_level(client, learner_id):
    assert finish(client, learner_id, "checkpoint", "first_steps").json()["total"] == 12
    data = path(client, learner_id)
    assert data["levels"][0]["completed"] and data["levels"][1]["unlocked"]
    assert data["next"] == {"unit_id": "food_words", "step": "learn"}
    for level in LEVELS[1:]:
        finish(client, learner_id, "checkpoint", level["id"])
    done = path(client, learner_id)
    assert done["next"] is None and done["units_done"] == 13


def test_a_test_cannot_be_passed_with_part_of_it(client, learner_id):
    def submit(answers, ref="greetings"):
        return client.post("/exercises/complete", json={"learner_id": learner_id, "kind": "test", "ref": ref, "answers": answers})

    hello = {"phrase_id": "hello", "chosen_id": "hello"}
    assert submit([hello]).status_code == 400
    assert submit([hello] * 5).status_code == 400
    assert submit([{"phrase_id": i, "chosen_id": i} for i in UNIT_BY_ID["family"]["phrases"]]).status_code == 400
    assert submit([hello], ref="nowhere").status_code == 404


def test_path_is_separate_for_each_language(client, learner_id):
    finish(client, learner_id, "test", "greetings")
    client.put(f"/learners/{learner_id}", json={**LEARNER, "target_language": "ta-IN"})
    assert path(client, learner_id)["units_done"] == 0


def test_review_spacing(client, learner_id, db_session_factory):
    def item():
        with db_session_factory() as db:
            row = db.query(ItemMemory).filter_by(phrase_id="hello").one()
            return row.box, row.due_at

    client.post("/lessons/complete", json={"learner_id": learner_id, "unit_id": "greetings"})
    assert item()[0] == 0 and path(client, learner_id)["review_due"] == 0
    finish(client, learner_id, "test", "greetings")
    box, due = item()
    assert box == 1
    finish(client, learner_id, "test", "greetings")
    assert item() == (box, due)  # answering again the same day changes nothing
    with db_session_factory() as db:
        db.query(ItemMemory).filter_by(phrase_id="hello").one().due_at = due - timedelta(days=2)
        db.commit()
    finish(client, learner_id, "test", "greetings")
    assert item()[0] == 2 and item()[1] > due

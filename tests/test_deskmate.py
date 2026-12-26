import pytest
from fastapi.testclient import TestClient

from deskmate import search
from deskmate.api import create_app
from deskmate.assist import BY_ID, assist, mask
from deskmate.knowledge import DEV, TEST


@pytest.fixture(scope="session")
def index():
    return search.Index()


@pytest.fixture(scope="session")
def ask(index):
    cutoff = search.choose_cutoff(index)
    return lambda m: assist(index, cutoff, m)


def test_question_sets_are_separate_and_valid():
    assert not {q.lower() for q, _ in DEV} & {q.lower() for q, _ in TEST}
    assert {w for _, w in DEV + TEST if w} == set(BY_ID)  # every article is asked about


def test_quality_gate(index):
    """Fails the build if a change to the articles or the search makes suggestions worse."""
    q = search.evaluate(index, "both", search.choose_cutoff(index))
    assert q["right_first"] >= 31 and q["suggested_right"] / q["suggested"] >= 0.9 and q["handed_over_correctly"] >= 11


def test_suggestion_has_a_real_source(ask):
    r = ask("how do I change my wifi password")
    assert r["suggestion"]["id"] == "wifi" and r["suggestion"]["quote"] in BY_ID["wifi"][2] and r["handover"] is None


@pytest.mark.parametrize("message,reason", [
    ("I will take legal action over this refund", "legal"), ("someone else is using my account", "fraud"), ("there is smoke coming from the router", "safety")])
def test_risky_messages_always_reach_a_person(ask, message, reason):
    r = ask(message)
    assert r["suggestion"] is None and reason in r["handover"].lower()


def test_unknown_question_is_handed_over(ask):
    for m in ("do you sell bicycles", "???", "क्या"):
        assert ask(m)["suggestion"] is None


def test_private_details_are_masked(ask):
    text, found = mask("I'm a@b.com, call 98765 43210 or +91 9876543210, card 4111 1111 1111 1111, my password is hunter2")
    assert found == ["email", "card number", "phone number", "password"]
    assert not any(s in text for s in ("a@b", "98765", "4111", "hunter2"))
    assert "9876543210" not in str(ask("refund the wrong charge, my number is 9876543210"))
    assert mask("bill of 12000 for 24 months")[1] == []


@pytest.mark.parametrize("extra", [", call 9876543210", ", mail me at a@b.com", ", card 4111 1111 1111 1111"])
def test_private_details_do_not_change_the_suggestion(ask, extra):
    plain, detailed = ask("you charged me twice"), ask("you charged me twice" + extra)
    assert detailed["suggestion"]["id"] == plain["suggestion"]["id"] == "refund"


def test_upset_customer_gets_an_apology_first(ask):
    assert ask("this is the third time my internet is slow!!")["suggestion"]["reply"].startswith("I understand")


def test_api():
    c = TestClient(create_app())
    assert c.get("/").status_code == 200 and c.get("/healthz").json() == {"ok": True}
    assert c.post("/api/assist", json={"message": "you charged me twice"}).json()["suggestion"]["id"] == "refund"
    assert c.post("/api/assist", json={"message": ""}).status_code == 422
    assert c.post("/api/assist", json={"message": "x" * 1001}).status_code == 422
    assert len(c.get("/api/quality").json()) == 3 and len(c.get("/api/articles").json()) == 16

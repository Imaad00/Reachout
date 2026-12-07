import json, pathlib, pytest
from engine.matcher import Matcher
from engine import emailer, guard, verifier

S = json.loads(
    (pathlib.Path(__file__).parent.parent / "data/startups.json").read_text()
)
P = {
    "name": "Asha",
    "education": ["B.Tech, IIT Roorkee"],
    "companies": ["Q Lab"],
    "skills": ["python", "api", "sql"],
    "interests": ["fintech"],
    "goal": "a founding role",
}


def test_rank_prefers_shared_school_and_stack():
    top = Matcher(S).rank(P)[0]
    assert (
        top["company"] == "Razorpay"
        and top["dims"]["education"] == 20
        and top["score"] > 60
    )


def test_filters_and_breakdown_sums():
    r = Matcher(S).rank(P, {"sector": "fintech"})
    assert r and all(x["sector"] == "fintech" for x in r)
    assert all(abs(sum(x["dims"].values()) - x["score"]) <= 1 for x in r)


def test_email_is_grounded_and_linted():
    s = next(x for x in S if x["id"] == "razorpay")
    e = emailer.build(P, s, s["founders"][0], "alumni")
    assert (
        "IIT Roorkee" in e["body"]
        and all(c["ok"] for c in e["checks"])
        and e["facts"][0]["source"] == "You + founder"
    )


def test_no_invented_school():
    s = next(x for x in S if x["id"] == "zerodha")
    e = emailer.build(P, s, s["founders"][0], "alumni")
    assert "studied at" not in e["body"]


def test_guard_blocks_startups_and_needs_test_mode():
    with pytest.raises(PermissionError):
        guard.check_test_recipient("x@sarvam.ai", S, True)
    with pytest.raises(PermissionError):
        guard.check_test_recipient("x@mail.razorpay.com", S, True)
    with pytest.raises(PermissionError):
        guard.check_test_recipient("me@gmail.com", S, False)
    assert guard.check_test_recipient("Me@Gmail.com", S, True) == "me@gmail.com"


def test_pattern_priors():
    c = verifier.candidates("Harshil Mathur", "razorpay.com")
    assert (
        c[0]["email"] == "harshil@razorpay.com"
        and abs(sum(x["prior"] for x in c) - 1) < 1e-9
    )

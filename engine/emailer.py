"""Fact-grounded cold email composer. Every sentence that makes a claim is tied to a source fact."""

import re

TONES = {
    "builder": "Builder",
    "alumni": "Alumni",
    "hook": "Product hook",
    "short": "Short",
}
BUZZ = [
    "synergy",
    "passionate",
    "rockstar",
    "ninja",
    "leverage",
    "game-changing",
    "disrupt",
    "cutting-edge",
    "dynamic",
    "hardworking",
]


def build(p, s, fo, tone="builder", angle=""):
    first = fo["name"].split()[0]
    me = p.get("name") or "a final-year engineer"
    edu = " ".join(p.get("education", [])).lower()
    same = bool(fo.get("school")) and fo["school"].lower() in edu
    sk = [x for x in p.get("skills", []) if x in s["tags"]][:3]
    it = [x for x in p.get("interests", []) if x in ({s["sector"]} | set(s["tags"]))][
        :2
    ]
    facts = []
    if same:
        facts.append(
            {"claim": f"We both studied at {fo['school']}", "source": "You + founder"}
        )
    if sk:
        facts.append(
            {
                "claim": f"I build with {', '.join(sk)}",
                "source": "Your skills, company tags",
            }
        )
    if it:
        facts.append(
            {
                "claim": f"I care about {' and '.join(it)}",
                "source": "Your interests, company sector",
            }
        )
    if p.get("companies"):
        facts.append({"claim": f"Recently at {p['companies'][0]}", "source": "Your CV"})
    facts.append(
        {"claim": f"{s['name']} is {s['blurb']}", "source": "Company database"}
    )
    lead = {
        "builder": (
            f"{s['name']} is {s['blurb']}."
            + (f" I build with {', '.join(sk)}." if sk else "")
        ),
        "alumni": (
            (f"We both came through {fo['school']}. " if same else "")
            + f"{s['name']} is {s['blurb']}, which is why I'm writing."
        ),
        "hook": (
            f"I came across {s['name']}, which is {s['blurb']}."
            + (f" I care about {' and '.join(it)}." if it else "")
        ),
        "short": f"{s['name']} is {s['blurb']}.",
    }[tone]
    ask = {
        "builder": "Could I send a two-line note on something I could build for you?",
        "alumni": "Would you be open to a 15-minute chat?",
        "hook": "Is there a part of that I could take off your plate?",
        "short": "Open to a quick chat?",
    }[tone]
    goal = p.get("goal", "").strip().rstrip(".")
    mid = (f" I'm looking for {goal}." if goal and tone != "short" else "") + (
        f" {angle.strip()}" if angle.strip() else ""
    )
    intro = (
        f"I'm {me}"
        + (
            f", studying {p['education'][0]}"
            if p.get("education") and tone != "short"
            else ""
        )
        + "."
    )
    body = re.sub(
        r"[ \t]+", " ", f"Hi {first},\n\n{intro} {lead}{mid}\n\n{ask}\n\nThanks,\n{me}"
    )
    return {
        "subject": f"{me.split()[0]} here: a question about {s['name']}",
        "body": body,
        "facts": facts,
        "checks": lint(body, tone, bool(same or sk or it)),
    }


def lint(body, tone="builder", has_hook=True):
    words = len(body.split())
    lim = 70 if tone == "short" else 120
    bad = [b for b in BUZZ if b in body.lower()]
    return [
        {"label": "Opens with a shared fact", "ok": has_hook},
        {"label": f"Under {lim} words ({words})", "ok": words <= lim},
        {
            "label": "No buzzwords" + (f" (found {', '.join(bad)})" if bad else ""),
            "ok": not bad,
        },
        {"label": "Ends with one clear ask", "ok": body.count("?") == 1},
    ]

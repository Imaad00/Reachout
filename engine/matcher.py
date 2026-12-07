"""Transparent 4-dimension founder ranking. Pure Python, TF-IDF built by hand (no sklearn needed)."""

import math, re
from collections import Counter

STOP = set(
    "a an the and or of to in for with on at by is it as be are our we i my that this".split()
)
WEIGHTS = {"education": 20, "skills": 40, "interests": 25, "fit": 15}


def tok(s):
    return [w for w in re.findall(r"[a-z0-9+#.]{2,}", s.lower()) if w not in STOP]


class Matcher:
    def __init__(self, startups):
        self.startups = startups
        docs = {
            s["id"]: tok(f'{s["blurb"]} {" ".join(s["tags"])} {s["sector"]}')
            for s in startups
        }
        df = Counter(w for t in docs.values() for w in set(t))
        n = len(docs)
        self.idf = {w: math.log((1 + n) / (1 + c)) + 1 for w, c in df.items()}
        self.vec = {k: self._vec(t) for k, t in docs.items()}

    def _vec(self, toks):
        v = {
            w: (1 + math.log(c)) * self.idf.get(w, 1.0)
            for w, c in Counter(toks).items()
        }
        norm = math.sqrt(sum(x * x for x in v.values())) or 1.0
        return {w: x / norm for w, x in v.items()}

    def rank(self, p, f=None):
        f = f or {}
        q = self._vec(
            tok(
                " ".join(p.get("skills", []) + p.get("interests", []))
                + " "
                + p.get("goal", "")
            )
        )
        edu = " ".join(p.get("education", [])).lower()
        skills, ints = set(p.get("skills", [])), set(p.get("interests", []))
        out = []
        for s in self.startups:
            if any(f.get(k) and s[k] != f[k] for k in ("sector", "stage", "city")):
                continue
            cos = sum(w * self.vec[s["id"]].get(t, 0.0) for t, w in q.items())
            sh = sorted(skills & set(s["tags"]))
            it = sorted(ints & ({s["sector"]} | set(s["tags"])))
            fit = 8.0
            if p.get("stages"):
                fit += 3.5 if s["stage"] in p["stages"] else -3.5
            if p.get("cities"):
                fit += 3.5 if s["city"] in p["cities"] else -3.5
            for i, fo in enumerate(s["founders"]):
                if (
                    f.get("q")
                    and f["q"].lower()
                    not in f'{s["name"]} {fo["name"]} {s["blurb"]}'.lower()
                ):
                    continue
                same = bool(fo.get("school")) and fo["school"].lower() in edu
                d = {
                    "education": WEIGHTS["education"] if same else 0,
                    "skills": round(WEIGHTS["skills"] * min(1, cos / 0.45), 1),
                    "interests": round(WEIGHTS["interests"] * min(1, len(it) / 2), 1),
                    "fit": round(max(fit, 0), 1),
                }
                reasons = (
                    ([f"Both studied at {fo['school']}"] if same else [])
                    + [f"Works in {x}, which you care about" for x in it]
                    + [f"Builds with {x}, which you know" for x in sh]
                )
                out.append(
                    {
                        "sid": s["id"],
                        "fidx": i,
                        "founder": fo["name"],
                        "role": fo["role"],
                        "company": s["name"],
                        "sector": s["sector"],
                        "city": s["city"],
                        "stage": s["stage"],
                        "dims": d,
                        "score": round(sum(d.values())),
                        "reasons": reasons,
                        "signal": bool(reasons),
                    }
                )
        return sorted(out, key=lambda o: (-o["signal"], -o["score"]))

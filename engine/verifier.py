"""Read-only DNS checks (MX, SPF, DMARC) with dnspython, plus a ranked email-pattern generator and a CLI benchmark."""

import json, re, statistics, sys, time
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from functools import lru_cache
from pathlib import Path

try:
    import dns.resolver as R
except ImportError:
    R = None

PROVIDERS = [
    ("google.com", "Google Workspace"),
    ("googlemail.com", "Google Workspace"),
    ("outlook.com", "Microsoft 365"),
    ("pphosted.com", "Proofpoint"),
    ("mimecast", "Mimecast"),
    ("zoho", "Zoho Mail"),
    ("secureserver", "GoDaddy"),
]
PRIORS = [
    ("{f}", 0.55, "most common at early-stage startups"),
    ("{f}.{l}", 0.25, "common once a company grows"),
    ("{f}{l}", 0.08, "occasional"),
    ("{f0}{l}", 0.07, "occasional"),
    ("{f}.{l0}", 0.03, "rare"),
    ("{l}", 0.02, "rare"),
]


def _txt(name):
    try:
        return [
            "".join(b.decode() for b in r.strings)
            for r in R.resolve(name, "TXT", lifetime=6)
        ]
    except Exception:
        return []


_cache = {}
TRANSIENT = {"LifetimeTimeout", "Timeout", "NoNameservers", "NoAnswer"}


def norm_domain(s):
    s = re.sub(r"^[a-z]+://", "", (s or "").strip().lower()).split("@")[-1]
    s = re.split(r"[/?#:\s]", s)[0]
    return s[4:] if s.startswith("www.") else s


def check(domain):
    domain = norm_domain(domain)
    if domain in _cache:
        return _cache[domain]
    r = _check(domain)
    if not r["mx_ok"] and r.get("error") in TRANSIENT:
        r = _check(domain)  # one retry for flaky DNS
    if r["mx_ok"]:
        _cache[domain] = r
    return r


def _check(domain):
    t0 = time.perf_counter()
    if R is None:
        return {"domain": domain, "mx_ok": False, "error": "dnspython is not installed"}
    err = None
    try:
        mx = sorted(
            (r.preference, str(r.exchange).rstrip(".").lower())
            for r in R.resolve(domain, "MX", lifetime=6)
        )
    except Exception as e:
        mx, err = [], type(e).__name__
    host = " ".join(h for _, h in mx)
    prov = next((n for k, n in PROVIDERS if k in host), "Other" if mx else "None")
    out = {
        "domain": domain,
        "mx_ok": bool(mx),
        "mx": [h for _, h in mx][:3],
        "provider": prov,
        "spf": (
            any(x.lower().startswith("v=spf1") for x in _txt(domain)) if mx else False
        ),
        "dmarc": (
            any(x.lower().startswith("v=dmarc1") for x in _txt("_dmarc." + domain))
            if mx
            else False
        ),
        "catch_all_risk": prov in ("Google Workspace", "Microsoft 365"),
        "ms": round((time.perf_counter() - t0) * 1000),
    }
    if err:
        out["error"] = err
    return out


def candidates(name, domain):
    w = re.sub(r"[^a-z ]", "", name.lower()).split()
    f, l = w[0], w[-1]
    return [
        {
            "email": p.format(f=f, l=l, f0=f[0], l0=l[0]) + "@" + domain,
            "prior": pr,
            "note": n,
            "verified": False,
        }
        for p, pr, n in PRIORS
    ]


def benchmark(startups, workers=8):
    t0 = time.perf_counter()
    with ThreadPoolExecutor(workers) as ex:
        rows = list(ex.map(lambda s: check(s["domain"]), startups))
    n = len(rows)
    return {
        "domains": n,
        "valid_mx": sum(r["mx_ok"] for r in rows),
        "spf": sum(r.get("spf", False) for r in rows),
        "dmarc": sum(r.get("dmarc", False) for r in rows),
        "providers": dict(Counter(r["provider"] for r in rows)),
        "median_ms": statistics.median(r["ms"] for r in rows) if rows else 0,
        "total_s": round(time.perf_counter() - t0, 2),
        "rows": rows,
    }


if (
    __name__ == "__main__"
):  # python -m engine.verifier  -> writes docs/verification-sample.json
    base = Path(__file__).parent.parent
    res = benchmark(json.loads((base / "data/startups.json").read_text()))
    (base / "docs/verification-sample.json").write_text(json.dumps(res, indent=1))
    print({k: v for k, v in res.items() if k != "rows"})

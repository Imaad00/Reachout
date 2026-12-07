"""Proofr assignment: a frugal cold-outreach tool. Flask + SQLite, no paid APIs, no keys."""
import csv, io, json, os, re, smtplib, sqlite3, time
from email.message import EmailMessage
from pathlib import Path
from flask import Flask, Response, jsonify, request, send_from_directory
from engine import emailer, guard, verifier
from engine.matcher import Matcher

BASE = Path(__file__).resolve().parent

IS_VERCEL = os.environ.get("VERCEL") == "1"

STORAGE_DIR = Path("/tmp/reachout") if IS_VERCEL else BASE
STORAGE_DIR.mkdir(parents=True, exist_ok=True)

DB_PATH = STORAGE_DIR / "outreach.db"
OUTBOX_DIR = STORAGE_DIR / "outbox"

STARTUPS = {
    s["id"]: s
    for s in json.loads(
        (BASE / "data/startups.json").read_text()
    )
}

app = Flask(__name__, static_folder="static")


def db():
    c = sqlite3.connect(DB_PATH)
    c.row_factory = sqlite3.Row
    c.executescript(
        """CREATE TABLE IF NOT EXISTS profile(id INTEGER PRIMARY KEY, data TEXT);
    CREATE TABLE IF NOT EXISTS outreach(key TEXT PRIMARY KEY, sid TEXT, fidx INT, founder TEXT,
      email TEXT, subject TEXT, body TEXT, status TEXT, notes TEXT DEFAULT '', follow_up REAL, events TEXT DEFAULT '[]', updated REAL);"""
    )
    return c


SKILLS = [
    "python",
    "javascript",
    "typescript",
    "react",
    "node",
    "flask",
    "fastapi",
    "django",
    "sql",
    "postgres",
    "mongodb",
    "docker",
    "kubernetes",
    "aws",
    "machine learning",
    "deep learning",
    "nlp",
    "llm",
    "pytorch",
    "tensorflow",
    "computer vision",
    "quantum",
    "data engineering",
    "java",
    "go",
    "rust",
    "devops",
    "api",
    "payments",
    "product",
    "design",
    "figma",
    "c++",
    "android",
    "ios",
]
INTERESTS = [
    "fintech",
    "ai",
    "edtech",
    "hiring",
    "healthtech",
    "commerce",
    "devtools",
    "mobility",
    "audio",
    "mental health",
]
SYN = {
    "ml": "machine learning",
    "reactjs": "react",
    "nodejs": "node",
    "node.js": "node",
    "postgresql": "postgres",
    "gen ai": "ai",
    "genai": "ai",
    "healthcare": "healthtech",
    "education": "edtech",
    "e-commerce": "commerce",
    "recruiting": "hiring",
}


def has(text, term):
    return re.search(r"(?<![\w+])" + re.escape(term) + r"(?![\w+])", text) is not None


def extract(text):
    low = text.lower()
    for a, b in SYN.items():
        if has(low, a):
            low += f" {b}"
    lines = [l.strip(" -•*\t") for l in text.splitlines() if l.strip()]
    edu = [
        l[:90]
        for l in lines
        if re.search(
            r"college|university|institute|\biit\b|\biiit\b|\bnit\b|bits\b|b\.?tech|b\.?e\b|m\.?tech",
            l,
            re.I,
        )
    ][:3]
    orgs = []
    for l in [x for x in lines if x[:90] not in edu]:
        m = re.search(
            r"(intern|engineer|developer|analyst|researcher|founder|associate)\w*\s*(?:@|at|,|-|–|\|)\s*([A-Z][\w&.]*(?: [A-Z][\w&.]*){0,3})",
            l,
            re.I,
        )
        if m and m.group(2) not in orgs:
            orgs.append(m.group(2))
    name = (
        lines[0] if lines and len(lines[0].split()) <= 4 and "@" not in lines[0] else ""
    )
    return {
        "name": name,
        "education": edu,
        "companies": orgs[:5],
        "skills": [s for s in SKILLS if has(low, s)],
        "interests": [i for i in INTERESTS if has(low, i)],
        "goal": "",
        "self_email": (
            (re.search(r"[\w.+-]+@[\w-]+\.[\w.]+", text) or [""])[0]
            if "@" in text
            else ""
        ),
    }


STATUSES = ["Drafted", "Test sent", "Replied", "Interview", "Closed"]
LIST = list(STARTUPS.values())
M = Matcher(LIST)


def prof():
    r = db().execute("SELECT data FROM profile WHERE id=1").fetchone()
    return (
        json.loads(r["data"])
        if r
        else json.loads((BASE / "data/default_profile.json").read_text())
    )


@app.get("/")
def index():
    return send_from_directory("static", "index.html")


@app.post("/api/profile/extract")
def api_extract():
    text, up = request.form.get("text", ""), request.files.get("file")
    if up:
        if up.filename.lower().endswith(".pdf"):
            from pypdf import PdfReader

            text = "\n".join(pg.extract_text() or "" for pg in PdfReader(up).pages)
        else:
            text = up.read().decode("utf-8", "ignore")
    return jsonify(extract(text))


@app.route("/api/profile", methods=["GET", "POST"])
def api_profile():
    if request.method == "POST":
        c = db()
        c.execute("REPLACE INTO profile VALUES (1, ?)", (json.dumps(request.json),))
        c.commit()
    return jsonify(prof())


@app.get("/api/startups")
def api_startups():
    u = lambda k: sorted({s[k] for s in LIST})
    return jsonify(
        {
            "count": len(LIST),
            "founders": sum(len(s["founders"]) for s in LIST),
            "sectors": u("sector"),
            "stages": u("stage"),
            "cities": u("city"),
        }
    )


@app.post("/api/match")
def api_match():
    p = prof()
    return jsonify(M.rank(p, request.json or {}) if p else [])


@app.get("/api/person/<sid>/<int:fidx>")
def api_person(sid, fidx):
    s = STARTUPS[sid]
    f = s["founders"][fidx]
    return jsonify(
        {
            "startup": {
                k: s[k]
                for k in ("name", "domain", "sector", "city", "stage", "blurb", "tags")
            },
            "founder": f,
            "candidates": verifier.candidates(f["name"], s["domain"]),
            "colleagues": [x["name"] for i, x in enumerate(s["founders"]) if i != fidx],
        }
    )


@app.get("/api/verify/<domain>")
def api_verify(domain):
    domain = verifier.norm_domain(domain)
    if not re.fullmatch(r"[a-z0-9.-]{3,80}", domain) or "." not in domain:
        return jsonify({"error": "Enter a domain or email, like example.com"}), 400
    return jsonify(verifier.check(domain))


@app.get("/api/lab")
def api_lab():
    f = BASE / "docs/verification-sample.json"
    return jsonify(json.loads(f.read_text()) if f.exists() else None)


@app.post("/api/draft")
def api_draft():
    d = request.json
    s = STARTUPS[d["sid"]]
    return jsonify(
        emailer.build(
            prof(),
            s,
            s["founders"][d["fidx"]],
            d.get("tone", "builder"),
            d.get("angle", ""),
        )
    )


@app.post("/api/lint")
def api_lint():
    return jsonify(
        emailer.lint(request.json["body"], request.json.get("tone", "builder"))
    )


def log(ev, text):
    e = json.loads(ev or "[]")
    e.append([time.time(), text])
    return json.dumps(e)


@app.route("/api/outreach", methods=["GET", "POST"])
def api_outreach():
    c = db()
    if request.method == "POST":
        d = request.json
        key = f"{d['sid']}:{d['fidx']}"
        old = c.execute("SELECT * FROM outreach WHERE key=?", (key,)).fetchone()
        m = (
            dict(old)
            if old
            else {
                "founder": "",
                "email": "",
                "subject": "",
                "body": "",
                "status": "Drafted",
                "notes": "",
                "follow_up": None,
                "events": "[]",
            }
        )
        if not old:
            m["events"] = log("[]", "Draft created")
        elif d.get("status") and d["status"] != m["status"]:
            m["events"] = log(m["events"], f"Moved to {d['status']}")
        if d.get("follow_days"):
            d["follow_up"] = time.time() + 86400 * d["follow_days"]
            m["events"] = log(
                m["events"], f"Follow-up set for +{d['follow_days']} days"
            )
        m.update({k: v for k, v in d.items() if k in m and v is not None})
        c.execute(
            "REPLACE INTO outreach VALUES (?,?,?,?,?,?,?,?,?,?,?,?)",
            (
                key,
                d["sid"],
                d["fidx"],
                m["founder"],
                m["email"],
                m["subject"],
                m["body"],
                m["status"],
                m["notes"],
                m["follow_up"],
                m["events"],
                time.time(),
            ),
        )
        c.commit()
    rows = [dict(r) for r in c.execute("SELECT * FROM outreach ORDER BY updated DESC")]
    for r in rows:
        r["company"] = STARTUPS[r["sid"]]["name"]
        r["events"] = json.loads(r["events"])
    return jsonify(rows)


@app.get("/api/export.<fmt>")
def api_export(fmt):
    rows = api_outreach().get_json()
    if fmt == "json":
        return Response(
            json.dumps(rows, indent=1),
            mimetype="application/json",
            headers={"Content-Disposition": "attachment; filename=outreach.json"},
        )
    buf = io.StringIO()
    w = csv.writer(buf)
    w.writerow(["founder", "company", "email", "status", "subject", "notes", "updated"])
    for r in rows:
        w.writerow(
            [
                r["founder"],
                r["company"],
                r["email"],
                r["status"],
                r["subject"],
                r["notes"],
                time.strftime("%Y-%m-%d %H:%M", time.localtime(r["updated"])),
            ]
        )
    return Response(
        buf.getvalue(),
        mimetype="text/csv",
        headers={"Content-Disposition": "attachment; filename=outreach.csv"},
    )


@app.post("/api/send-test")
def api_send_test():
    """Test sends only: guard blocks every startup domain, then saves an .eml and optionally sends via your own SMTP."""
    d = request.json
    try:
        me = guard.check_test_recipient(d.get("self_email"), LIST, d.get("test_mode"))
    except PermissionError as e:
        return jsonify({"error": str(e)}), 403
    except ValueError as e:
        return jsonify({"error": str(e)}), 400
    msg = EmailMessage()
    msg["Subject"] = "[TEST] " + d["subject"]
    msg["To"] = me
    msg["From"] = os.environ.get("SMTP_USER", "reachout@localhost")
    msg["X-Reachout-Test"] = "true"
    msg.set_content(f"(Draft addressed to: {d.get('to', '')})\n\n" + d["body"])
    OUTBOX_DIR.mkdir(parents=True, exist_ok=True)
    (OUTBOX_DIR / f"{time.time_ns()}.eml").write_bytes(bytes(msg))
    sent = False
    if not IS_VERCEL and os.environ.get("SMTP_HOST"):
        if me != os.environ.get("SMTP_USER", "").strip().lower():
            return (
                jsonify(
                    {
                        "error": "Test emails can only be sent to your configured SMTP address."
                    }
                ),
                403,
            )
        with smtplib.SMTP(
            os.environ["SMTP_HOST"], int(os.environ.get("SMTP_PORT", 587))
        ) as s:
            s.starttls()
            s.login(os.environ["SMTP_USER"], os.environ["SMTP_PASS"])
            s.send_message(msg, to_addrs=[me])
            sent = True
    return jsonify({"saved_to_outbox": True, "sent_to_self": sent})


if __name__ == "__main__":
    app.run(port=int(os.environ.get("PORT", 5000)), debug=False)

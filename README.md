# Reachout

### Discover the right startup founders. Write relevant emails. Track your outreach.

![Python](https://img.shields.io/badge/Python-3-3776AB?logo=python&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-Backend-000000?logo=flask)
![SQLite](https://img.shields.io/badge/SQLite-Database-003B57?logo=sqlite)
![JavaScript](https://img.shields.io/badge/JavaScript-Frontend-F7DF1E?logo=javascript&logoColor=black)
![API keys](https://img.shields.io/badge/Core%20workflow-No%20API%20keys-22863A)

Reachout is a Python-first cold-email outreach tool designed for students, engineers and job seekers interested in India's startup ecosystem. It converts a candidate's background into a ranked shortlist of relevant founders, generates editable personalised email drafts, provides domain-level email checks and manages outreach in one place.

Built for the **Proofr Founding Full-Stack Tech Internship assignment**, with Mapped as a product reference and an independently maintained startup dataset.

**20 startups · 32 founder records · 4 email tones · 6 existing engine tests**

## Table of contents

- [Problem and solution](#problem-and-solution)
- [Features](#features)
- [Technology stack](#technology-stack)
- [System architecture](#system-architecture)
- [How it works](#how-it-works)
- [Startup database](#startup-database)
- [Email discovery and verification](#email-discovery-and-verification)
- [Benchmark results](#benchmark-results)
- [Getting started](#getting-started)
- [Demo workflow](#demo-workflow)
- [Repository structure](#repository-structure)
- [Documentation](#documentation)
- [API reference](#api-reference)
- [Automated testing](#automated-testing)
- [DNS verification benchmark](#dns-verification-benchmark)
- [Safety and privacy](#safety-and-privacy)
- [Costs](#costs)
- [Limitations and roadmap](#limitations-and-roadmap)
- [Developer](#developer)

## Problem and solution

Cold outreach often involves manually researching companies, identifying relevant founders, finding potential contact addresses, writing individual emails and tracking follow-ups across spreadsheets. Generic messages also make it difficult to communicate genuine relevance.

Reachout brings these tasks into a single workflow. Instead of maximising email volume, it prioritises explainable recommendations, relevant drafts and human review. The core application runs locally without paid APIs, external LLM inference or a frontend build pipeline.

## Features

| Module | Capabilities |
| --- | --- |
| Background | Upload a text-based PDF or paste CV text; extract and edit education, organisations, skills and interests. |
| People | Rank founders, filter by sector, stage and city, search names and descriptions, and inspect score breakdowns. |
| Founder profile | View role, company, available educational background, company tags and co-founders. |
| Email Studio | Generate editable drafts in four tones, inspect supporting facts and run writing-quality checks. |
| Email Lab | Generate candidate address patterns, check MX/SPF/DMARC records, identify likely mail providers and inspect a saved benchmark. |
| Outreach Tracker | Manage drafts, test sends, replies, interviews and closed conversations; store notes, follow-up dates and event history. |
| Export | Download outreach records in CSV or JSON format. |
| Interface | Single-page interface with light/dark themes and separate HTML, CSS and JavaScript files. |

## Technology stack

| Technology | Responsibility | Why it was chosen |
| --- | --- | --- |
| Python | Application logic and ranking | Readable, lightweight implementation with a strong standard library. |
| Flask | HTTP API and static file serving | Minimal setup for a small full-stack prototype. |
| SQLite | Profile and outreach persistence | Local, serverless database with no separate database service. |
| HTML, CSS, JavaScript | Frontend | No Node.js installation or bundler required. |
| pypdf | PDF text extraction | Local processing without an external document API. |
| dnspython | DNS queries | Direct, read-only domain checks. |
| TF-IDF and cosine similarity | Ranking | Explainable lexical relevance without model downloads. |
| Python templates | Email composition | Deterministic, low-cost drafts using available profile and company facts. |
| pytest | Automated engine tests | Repeatable checks for core logic. |
| smtplib / email.message | Optional test delivery and EML creation | Standard-library support for email messages. |

## System architecture

```mermaid
flowchart TD
    U[Candidate] --> UI[HTML / CSS / JavaScript]
    UI <-->|HTTP / JSON| API[Flask application]
    API --> P[CV extraction and profile]
    API --> M[TF-IDF founder matcher]
    API --> E[Template composer and lint checks]
    API --> V[DNS verifier and address patterns]
    API --> G[Test-send guard]
    API <--> DB[(SQLite)]
    J[(Startup JSON)] --> M
    J --> E
    J --> G
    V --> DNS[Public DNS]
    G --> O[Local EML outbox]
    G --> S[Optional self-address SMTP]
```

The browser handles interaction and presentation. Flask coordinates the workflow, while the `engine/` modules isolate ranking, composition, verification and outbound safety. The startup catalogue is loaded from JSON; SQLite stores the editable profile and outreach state.

## How it works

### 1. Background extraction

The user uploads a PDF or supplies plain text. `pypdf` extracts text from PDF pages; regular expressions and keyword dictionaries identify education, organisations, skills, interests and an email address. Synonym mappings normalise terms such as `ML` to `machine learning` and `PostgreSQL` to `postgres`.

The extracted fields are editable before saving. Goal, preferred cities and stages can influence subsequent matching. Extraction is heuristic, not an LLM or OCR pipeline.

### 2. Explainable founder ranking

`engine/matcher.py` builds a TF-IDF vector for each startup using its description, tags and sector. The candidate query combines skills, interests and goal.

For a term occurring `c` times in a document, with document frequency `df` across `N` startup documents:

```text
TF = 1 + ln(c)
IDF = ln((1 + N) / (1 + df)) + 1
Weight = TF × IDF
Cosine similarity = dot product of L2-normalised vectors
```

The score has four dimensions:

| Dimension | Maximum | Calculation |
| --- | ---: | --- |
| Education | 20 | Founder school appears in candidate education text. |
| Skills | 40 | `40 × min(1, cosine_similarity / 0.45)`; uses the combined candidate query. |
| Interests | 25 | `25 × min(1, shared_interests / 2)` using sector and tags. |
| Fit | 15 | Starts at 8; each supplied city/stage preference adds 3.5 for a match or subtracts 3.5 otherwise. |
| **Total** | **100** | Rounded sum of the four dimensions. |

Results with an explicit shared signal (school, skill or interest) are prioritised first, then sorted by descending score. Sector, stage, city and text filters narrow the results. The score measures heuristic relevance, not hiring probability.

For example, a candidate with a matching school, cosine similarity of 0.36, one shared interest and both preferred location and stage would receive `20 + 32 + 12.5 + 15 = 79.5` points before final rounding. This is an illustrative calculation, not a measured result.

### 3. Personalised email composition

`engine/emailer.py` uses the candidate profile, company description, founder school and matching tags to construct a subject and body.

| Tone | Purpose |
| --- | --- |
| Builder | Emphasise relevant technical skills when present. |
| Alumni | Highlight a shared educational institution only when supported. |
| Product hook | Open with company context and relevant interests. |
| Short | Keep the introduction and call to action concise. |

The revised templates avoid asserting shared technical skills when none match or claiming the candidate has previously followed a company. Users can add an angle and edit the draft before saving.

The fact panel surfaces supporting profile and company information. The lint checks inspect shared-signal availability, length (70 words for Short, 120 otherwise), buzzwords and whether there is one question mark. These are writing heuristics, not independent factual verification; edited text still requires human review.

### 4. Outreach tracking

SQLite stores a single editable profile and outreach records keyed by startup ID and founder index. Records include subject, body, candidate address, status, notes, follow-up timestamp, event history and last update time.

```mermaid
flowchart LR
    A[Drafted] --> B[Test sent]
    B --> C[Replied]
    C --> D[Interview]
    D --> E[Closed]
```

This diagram illustrates a typical progression; statuses are manually managed, not a strictly enforced state machine. Replies and interviews are not automatically detected from an inbox. Local EML creation alone leaves the record as Drafted; a successful configured SMTP test can mark it Test sent.

## Startup database

The bundled `data/startups.json` contains 20 startups and 32 founder records across AI, fintech, devtools, edtech, healthtech, hiring, commerce, audio and mobility.

Each startup contains an ID, name, domain, sector, city, stage, tags, description and founder list. Founder records contain names, roles and school information where available. Examples include Razorpay, Zerodha and Postman.

The catalogue is a small curated sample rather than a live directory. Its selection is oriented towards technology and product companies relevant to engineering candidates. The repository does not contain per-record source citations or verification dates; roles, education, tags and other metadata should be checked against public company sources before real outreach. Company tags are relevance signals, not independently confirmed technology stacks.

## Email discovery and verification

The Email Lab separates **candidate generation**, **domain checks** and **mailbox verification**.

1. Generate possible addresses from founder names and company domains using common patterns.
2. Query MX records and inspect SPF and DMARC TXT records. Infer a likely provider from MX hostnames.
3. For a future production workflow, corroborate candidates with public professional contact information and use a compliant mailbox-verification service where appropriate. Treat catch-all and inconclusive results as uncertain.

| Pattern | Heuristic weight |
| --- | ---: |
| `first@domain` | 55% |
| `first.last@domain` | 25% |
| `firstlast@domain` | 8% |
| `flast@domain` | 7% |
| `first.l@domain` | 3% |
| `last@domain` | 2% |

These weights are manually assigned priors, not measured mailbox probabilities. Generated candidates are explicitly unverified.

| DNS signal | Meaning |
| --- | --- |
| MX | Indicates published mail-routing records. |
| SPF | Indicates a published sender-authorisation policy. |
| DMARC | Indicates a published email-authentication policy. |
| Provider | Inferred from known MX hostname patterns. |
| Catch-all risk | Provider-based heuristic; not an actual catch-all test. |

DNS checks do not establish that a particular mailbox exists, accepts messages or belongs to a founder. The application does not perform SMTP mailbox probing or integrate a paid verification service.

## Benchmark results

Saved results from `docs/verification-sample.json`:

| Metric | Observed result |
| --- | ---: |
| Domains checked | 20 |
| Domains with MX records | 20/20 |
| Domains with SPF records | 20/20 |
| Domains with DMARC records | 20/20 |
| Median per-domain lookup | 327 ms |
| Total benchmark runtime | 4.56 seconds |
| Google Workspace | 18 |
| Microsoft 365 | 1 |
| Proofpoint | 1 |

The verifier uses a thread pool (eight workers by default), caches successful domain checks in memory and retries selected transient DNS failures once. These figures are a saved snapshot, not a performance guarantee or a mailbox verification success rate. Network conditions and DNS records can change.

## Getting started

### Prerequisites

- Python 3 and pip (Python 3.10+ recommended).
- Git, if cloning the repository.
- Internet access for live DNS checks; core local ranking and drafting do not require it.

### Installation

```bash
git clone https://github.com/Imaad00/Reachout.git
cd Reachout
python -m venv venv
```

Activate the virtual environment:

**Windows PowerShell**

```powershell
.\venv\Scripts\Activate.ps1
```

**macOS / Linux**

```bash
source venv/bin/activate
```

### Dependency management

Reachout separates runtime and development dependencies to keep the application lightweight and maintainable.

| File | Purpose | Dependencies |
| --- | --- | --- |
| `requirements.txt` | Required to run the application | Flask, dnspython, pypdf |
| `requirements-dev.txt` | Additional dependencies for development and testing | pytest |

Install runtime dependencies:

```bash
python -m pip install -r requirements.txt
```

Install additional development dependencies if you want to run the automated tests:

```bash
python -m pip install -r requirements-dev.txt
```

### Running the application

Start the Flask development server:

```bash
python app.py
```

Open **http://127.0.0.1:5000**. SQLite tables are created automatically when first accessed. No API keys, Node.js or separate database server are required.

### Optional configuration

The default mode saves test messages locally to `outbox/`. Keep SMTP disabled for the assignment unless sending a test to your own configured address.

| Environment variable | Purpose | Default |
| --- | --- | --- |
| `PORT` | Local Flask port | `5000` |
| `SMTP_HOST` | SMTP server; enables optional delivery | Unset |
| `SMTP_PORT` | SMTP port for STARTTLS | `587` |
| `SMTP_USER` | Configured sender and allowed self-test recipient | Unset |
| `SMTP_PASS` | SMTP authentication secret | Unset |

Supply credentials through the process environment, never source code. The application does not automatically load a `.env` file. No Ollama configuration is needed.

## Demo workflow

1. Start the application and open the Background screen.
2. Upload a text-based CV or use the bundled demo profile; review and save the extracted information.
3. Open People, apply filters and inspect a founder's score breakdown and profile.
4. Inspect candidate email patterns and run a domain check in Email Lab or the founder view.
5. Generate a draft in Email Studio, choose a tone and review the supporting facts and wording.
6. Save the draft and use only your own email address for a test. With SMTP disabled, inspect the generated `.eml` in `outbox/`.
7. Open the tracker, update notes or status, set a follow-up and export records.

Do not send messages to real founders during the assignment.

## Repository structure

```text
Reachout/
├── app.py                       # Flask routes, extraction and persistence
├── data/
│   ├── default_profile.json      # Demo profile
│   └── startups.json             # Startup and founder catalogue
├── docs/
│   ├── METHODOLOGY.md            # Engineering methodology
│   ├── SUBMISSION.md             # Assignment submission notes
│   └── verification-sample.json  # Saved DNS benchmark
├── engine/
│   ├── __init__.py
│   ├── matcher.py                # TF-IDF ranking and filters
│   ├── emailer.py                # Templates and lint checks
│   ├── verifier.py               # DNS checks, patterns and benchmark
│   └── guard.py                  # Test recipient restrictions
├── static/
│   ├── index.html                # HTML structure
│   ├── style.css                 # Styling and themes
│   └── app.js                    # UI interactions and API requests
├── tests/
│   └── test_engine.py            # Engine unit tests
├── requirements.txt             # Runtime dependencies
├── requirements-dev.txt         # Development and testing dependencies
├── .gitignore
└── README.md
```

## Documentation

- [Methodology and Engineering Judgment](docs/METHODOLOGY.md)
- [Assignment Submission Notes](docs/SUBMISSION.md)
- [DNS Verification Benchmark](docs/verification-sample.json)

Runtime files such as `outreach.db`, `outbox/`, virtual environments and caches should remain outside version control.

## API reference

| Method | Endpoint | Purpose |
| --- | --- | --- |
| GET | `/` | Serve the frontend. |
| POST | `/api/profile/extract` | Extract profile fields from multipart text or file input. |
| GET / POST | `/api/profile` | Read or save the profile. |
| GET | `/api/startups` | Return dataset counts and filter options. |
| POST | `/api/match` | Rank founders using saved profile and filters. |
| GET | `/api/person/<sid>/<fidx>` | Return founder details and address candidates. |
| GET | `/api/verify/<domain>` | Run domain-level DNS checks. |
| GET | `/api/lab` | Return saved benchmark data. |
| POST | `/api/draft` | Generate an email draft. |
| POST | `/api/lint` | Evaluate draft writing heuristics. |
| GET / POST | `/api/outreach` | List or update outreach records. |
| POST | `/api/send-test` | Create a test EML and optionally deliver to self. |
| GET | `/api/export.csv` | Export outreach records as CSV. |
| GET | `/api/export.json` | Export outreach records as JSON. |

Example matching request (after saving a profile):

```bash
curl -X POST http://127.0.0.1:5000/api/match -H "Content-Type: application/json" -d '{"sector":"fintech"}'
```

## Automated testing

Reachout uses pytest to validate its core matching, email generation, email discovery and safety logic.

Ensure both runtime and development dependencies are installed:

```bash
python -m pip install -r requirements.txt
python -m pip install -r requirements-dev.txt
```

Run the automated test suite from the project root:

```bash
python -m pytest -v
```

The `-v` flag enables verbose output, displaying each test case and its result individually.

### Test coverage

| Test | Purpose |
| --- | --- |
| Founder ranking | Validates ranking based on shared education and skills. |
| Filtering and scoring | Validates filtering and score consistency. |
| Grounded email generation | Ensures alumni drafts use available profile facts. |
| Unsupported claim prevention | Checks that invented educational claims are not generated. |
| Recipient safety | Validates startup-domain restrictions and test-mode requirements. |
| Email pattern generation | Validates candidate email patterns and heuristic weights. |

The six existing test cases are located in `tests/test_engine.py`. They do not constitute full API, browser or SMTP integration coverage.

## DNS verification benchmark

Reachout includes a standalone benchmarking utility to evaluate the email infrastructure of startups in its database.

Run the benchmark from the project root:

```bash
python -m engine.verifier
```

### Benchmark workflow

1. Load startup domains from `data/startups.json`.
2. Perform concurrent DNS lookups using a thread pool with eight workers by default.
3. Check MX, SPF and DMARC records.
4. Identify likely email service providers.
5. Measure individual domain lookup latency and total execution time.
6. Generate a structured JSON benchmark report.

### Benchmark output

The results are saved to:

```text
docs/verification-sample.json
```

A previously recorded benchmark is described in the [Benchmark results](#benchmark-results) section.

Running the benchmark again overwrites the existing JSON report. Results may vary depending on network conditions, DNS availability and resolver performance. Update the documented figures if you choose to publish a new benchmark snapshot.

The benchmark requires an active internet connection but does not require API keys or paid verification services.

**Important:** DNS verification validates domain-level email infrastructure. It does not confirm individual founder mailbox existence or deliverability. No emails are sent during benchmarking.

### Quick command reference

| Command | Purpose |
| --- | --- |
| `python -m pip install -r requirements.txt` | Install runtime dependencies. |
| `python -m pip install -r requirements-dev.txt` | Install development and testing dependencies. |
| `python app.py` | Start the Flask application. |
| `python -m pytest -v` | Execute the automated test suite. |
| `python -m engine.verifier` | Execute the DNS verification benchmark. |

## Safety and privacy

- Test mode must be explicitly enabled; the guard rejects recipient domains and subdomains belonging to the startup catalogue.
- Optional SMTP delivery is restricted to the configured SMTP user in the revised implementation.
- Without SMTP configuration, messages are saved locally rather than delivered. A saved EML is not a sent email.
- The demo profile should contain fictional information. Keep real CVs, local databases, drafts and credentials out of Git history.
- The application has no authentication or multi-user isolation. Run it locally; do not expose it publicly with personal information or SMTP credentials.
- The Flask development server is intended for local development, not production hosting.

## Costs

| Component | Prototype cost |
| --- | --- |
| Local application, SQLite and Python libraries | No software subscription required |
| TF-IDF and template generation | No paid inference calls |
| DNS lookups | No paid verification API required |
| Local EML creation | No delivery service required |

| Scenario per 1,000 founders | Checks | Estimated cost (USD) |
| --- | ---: | ---: |
| Local pattern generation and DNS checks | — | $0 additional API fees |
| One candidate per founder | 1,000 | $3–$10 |
| Two candidates per founder | 2,000 | $6–$20 |
| All six candidates (not recommended) | 6,000 | $18–$60 |

The planning rate of $0.003–$0.01 per check is based on the low-volume pricing research collected for this assignment, not a binding vendor quote. The resulting budget is **$3–$20 per 1,000 founders** for one or two checks each, before minimum credit purchases, additional catch-all checks, taxes and labour. As a premium-provider comparison, a reported ZeroBounce package of 2,000 credits for $39 would cover up to two checks per founder, assuming one credit per check. Confirm live prices and credit rules before purchasing.

Pricing references: [ZeroBounce](https://www.zerobounce.net/pricing), [Bouncer](https://www.usebouncer.com/pricing/), [DeBounce](https://debounce.com/pricing/). These are prospective production expenses; no paid verifier is integrated or required by the prototype. Domain-level results can be reused; mailbox-level results must be cached separately by address.

## Limitations and roadmap

| Current limitation | Potential improvement |
| --- | --- |
| Small static catalogue without per-record provenance | Add source URLs, review dates and a compliant refresh process. |
| Regex-based CV extraction | Improve parsing and support scanned documents with local OCR. |
| Lexical matching and fixed weights | Evaluate ranking on labelled examples; consider local semantic embeddings. |
| Template-based drafting | Add optional local generation with evidence constraints and human review. |
| Unverified mailbox candidates | Integrate compliant verification and explicit confidence states. |
| Single-user local SQLite | Add authentication, per-user isolation and PostgreSQL for a hosted version. |
| Synchronous API requests | Move longer DNS and enrichment tasks into background jobs with bounded concurrency. |
| Manual reply tracking | Add consent-based inbox integration and follow-up workflows. |
| Limited automated coverage | Add API, browser, SMTP safety and regression tests. |

The design intentionally prioritises a working, explainable and frugal prototype over bulk sending or premature infrastructure complexity.

## Developer

**Imaad** — M.Tech Computer Science and Engineering, CMR University

[GitHub](https://github.com/Imaad00) · [Portfolio](https://imaad-labs-iota.vercel.app/)

Built for the Proofr Founding Full-Stack Tech Internship assignment.

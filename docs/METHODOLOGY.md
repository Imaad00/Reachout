# Reachout — Methodology and Engineering Judgment

**Author:** Mohammed Imaad Sharieff  
**Assignment:** Proofr Founding Full-Stack Tech Internship

## 1. Approach

I understood the brief as a candidate-first outreach workflow: capture a user's background, identify relevant founders at Indian startups, draft personalised messages and track outcomes. The main challenge is relevance and trust rather than simply generating email text.

Using Mapped as the product reference described in the brief, I organised Reachout around Background, People, Email Studio, Email Lab and Tracker. I prioritised a small, explainable engine and a complete local workflow over a large dataset or paid AI integration. The separate Email Lab makes uncertainty about founder addresses visible before outreach.

## 2. Data sourcing

The seed database (`data/startups.json`) contains 20 startups and 32 founders across sectors including fintech, AI, developer tools, commerce, mobility, education, health and hiring. I selected engineering-oriented companies with clear products and a mix of stages relevant to my interests.

Each company record contains an identifier, name, domain, sector, city, stage, tags, description and founder records (name, role and school where available). The dataset was compiled from publicly known company information rather than a scraping pipeline. It does not include confirmed founder email addresses.

The current JSON does not contain source URLs or verification dates for individual records. Before production use, I would check official company pages and public founder biographies, record the source and date for each fact, and remove unsupported information. DNS validation checks domains, not founder identities or employment history.

## 3. Email-finding method

### Implemented workflow

1. Generate candidate addresses from a founder's name and company domain using six patterns: `first`, `first.last`, `firstlast`, `flast`, `first.l` and `last`.
2. Rank them using heuristic weights of 55%, 25%, 8%, 7%, 3% and 2%. These are ordering assumptions, not empirically validated probabilities.
3. Query MX, SPF and DMARC records using dnspython; infer the mail provider from MX hostnames.
4. Mark every candidate as unverified. Provider-based catch-all risk is a heuristic, not a catch-all test.

### Saved real-domain sample

| Metric | Result |
| --- | ---: |
| Domains tested | 20 |
| MX / SPF / DMARC present | 20 / 20 each |
| Google Workspace | 18 |
| Microsoft 365 | 1 |
| Proofpoint | 1 |
| Median lookup | 327 ms |
| Total elapsed time | 4.56 s |

Source: `docs/verification-sample.json`. The CLI uses up to eight workers and caches successful MX checks in memory. The saved results are historical, not a fresh verification.

### Production verification and estimated cost

I would first look for publicly published business contact information, then use a compliant mailbox verification service for the top one or two candidate patterns. Ambiguous and catch-all results would remain unverified unless stronger evidence becomes available. I would avoid self-run SMTP probing and respect provider terms.

| Component per 1,000 founders | Illustrative cost (USD) |
| --- | ---: |
| Pattern generation and DNS queries | $0 incremental API fees |
| 1,000–2,000 mailbox checks at $0.50–$4 per 1,000 | $0.50–$8 |
| Allowance for additional catch-all checks | $1–$2 |
| Planning budget (rounded) | $2–$10 |

These are unverified planning assumptions inherited from the initial estimate, not current vendor quotes. Actual catch-all pricing, minimum purchases and labour may increase costs. Domain-level results can be reused; mailbox-level results must be cached separately by address.

## 4. Matching and personalisation

### Explainable ranking

| Dimension | Maximum points | Calculation |
| --- | ---: | --- |
| Education | 20 | Founder school appears in the user's education text. |
| Skills | 40 | Normalised TF-IDF cosine similarity, scaled and capped at a similarity of 0.45. |
| Interests | 25 | Shared sectors or tags; full points for two or more overlaps. |
| Fit | 15 | Baseline 8, adjusted by 3.5 points for each specified city or stage preference match or mismatch. |

The matcher builds company vectors from descriptions, tags and sectors. The query vector uses skills, interests and the user's goal. Results with an explicit shared signal are ranked ahead of those without one, then ordered by score. Filters narrow the candidate pool before ranking.

I chose hand-written TF-IDF because it is lightweight, deterministic and easy to explain. It does not require embeddings or model inference.

### Email composition

The composer uses four templates: Builder, Alumni, Product hook and Short. It selects shared schools, skills and interests where present and displays supporting facts alongside the draft. Checks cover shared hooks, length, buzzwords and a single question as an ask.

The revised templates remove unsupported shared-stack and prior-familiarity claims. User-entered angles and edited drafts still require review. This is not a complete factual verifier.

## 5. Tools and AI used

The original project notes describe Claude as a coding assistant for drafting and refactoring, with manual review and testing. ChatGPT was used to restructure the submission documentation and reconcile it with the source code and saved benchmark.

The running application uses Python, Flask, SQLite, dnspython, pypdf and browser JavaScript. pytest supports engine tests. Git and GitHub are used for source-control workflow. No hosted LLM, Ollama integration or paid API is implemented in the current code. Mapped is the product reference.

## 6. Tech stack and architecture

| Layer | Choice and rationale |
| --- | --- |
| Frontend | Separate HTML, CSS and JavaScript served by Flask; no build pipeline. |
| Backend | Flask JSON endpoints; lightweight local deployment. |
| Engine | Separate matcher, emailer, verifier and guard modules; easier testing and debugging. |
| Storage | JSON seed data and SQLite profile/outreach records; no separate database server. |
| Extraction | pypdf and regular expressions; editable output rather than opaque extraction. |

Data flow: CV or text → editable profile → ranked founders → profile and address review → email draft → tracker → CSV/JSON export.

The tracker stores status, notes, follow-up timestamps and event history. The test-send route requires an explicit test flag and rejects known startup domains and subdomains. It writes an EML file locally and optionally uses configured SMTP. The revised SMTP branch restricts the recipient to the configured SMTP user address, and the tracker distinguishes saved drafts from successful test sends. This does not independently establish mailbox ownership; local-only mode remains safest.

The six engine tests cover ranking, filters, score consistency, email grounding, shared-school handling, send guards and pattern weights. Browser automation and full API integration tests are not included.

## 7. Costs

The local prototype has no paid API or model-inference charges. It uses the user's existing computer and internet connection. Hosting is not required for the GitHub submission option; any free-tier deployment would depend on provider limits and persistent storage availability.

At 1,000 founders, the illustrative mailbox verification budget is $2–$10, subject to the assumptions above. At scale, I would separately budget database storage, background jobs, email integration, monitoring, data maintenance and verification credits. I would measure cost per verified contact and per useful reply before committing to a provider. No production infrastructure cost has been measured.

## 8. Limitations and trade-offs

- Small seed dataset; individual founder facts lack recorded provenance.
- DNS records do not establish mailbox existence or deliverability; transient errors and provider heuristics can mislead.
- Keyword-based matching misses semantic relationships; school matching is a substring heuristic.
- Rule-based CV extraction can miss unusual layouts and scanned PDFs; users must review the result.
- Template drafts and lint checks are not guarantees of truth; edited drafts still require review.
- No authentication, tenant isolation, independent recipient ownership verification or automatic reply detection. Follow-up dates are stored, not scheduled notifications.
- SQLite and local outbox are appropriate for a local demo, not a multi-user service. Real sending should remain disabled for the assignment.
- Six engine tests exist; browser and production-scale testing remain future work.

I prioritised a working, inexpensive workflow over embeddings, OAuth sending and a larger database.

## 9. Beyond the product (brownie points)

| Priority | Proposed direction |
| --- | --- |
| Trust first | Add per-fact provenance, address confidence, verified self-send and suppression controls. |
| Warm paths | Surface opt-in alumni, past-company and Proofr community introductions before cold outreach. |
| Timely relevance | Use permitted sources for funding, product and hiring signals to suggest relevant outreach opportunities. |
| Better matching | Evaluate local sentence embeddings alongside the explainable lexical baseline. |
| Outcome learning | Measure positive replies and interviews, then improve ranking using consented outcome data. |
| Safe delivery | Add Gmail/Outlook OAuth, user approval, rate limits, bounce suppression and reply-aware follow-ups. |
| Scale | Move to PostgreSQL, optionally pgvector, background queues, shared DNS cache and separate mailbox cache. Add tenant isolation and privacy controls aligned with applicable law. |

As a product owner, I would prioritise quality conversations over email volume. The initial success metrics would be useful matches, draft approval rate, positive replies and interviews, with bounce and complaint rates as guardrails. Proofr could use opt-in proof of work and engagement as a talent discovery signal, while preserving candidate control over shared information.

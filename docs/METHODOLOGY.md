# Reachout — Methodology and Engineering Judgment

**Author:** Mohammed Imaad Sharieff  
**Assignment:** Proofr Founding Full-Stack Tech Internship

## 1. Approach

I understood the brief as a candidate-first outreach workflow: capture a user's background, identify relevant founders at Indian startups, draft personalised messages and track outcomes. The main challenge is relevance and trust rather than simply generating email text.

After signing up for and exploring Mapped as the product reference, I organised Reachout around Background, People, Email Studio, Email Lab and Tracker. I prioritised a small, explainable engine and a complete local workflow over a large dataset or paid AI integration. The separate Email Lab makes uncertainty about founder addresses visible before outreach.

## 2. Data sourcing

### Dataset overview and selection

Reachout uses a locally maintained seed catalogue of 20 startups and 32 founder records from the Indian startup ecosystem, stored in `data/startups.json`. I prioritised a small, technology-oriented sample relevant to software engineering, backend development, AI/ML and product development rather than a large contact database.

Examples include Razorpay, Zerodha, Groww, CRED and Cashfree Payments in fintech; Sarvam AI and Atlan in AI and data; Postman, Hasura and Sprinto in developer tools and infrastructure; and Zepto, Meesho and Rapido in commerce and mobility. The catalogue includes different company stages and locations to support filtering.

### Data collection and reference sources

The initial dataset is a curated seed catalogue of publicly known company and founder information, not an automated scraping pipeline or commercial contact database. The original collection history is not recorded, so I cannot attribute every field to a specific source.

The following public reference pages are suitable starting points for corroborating selected records. They are not a record of the original collection process or evidence that every field has been independently verified.

| Company | Public reference | Information to corroborate |
| --- | --- | --- |
| Razorpay | [Official company page](https://razorpay.com/about/) | Company focus and founder background |
| Razorpay | [Y Combinator directory](https://www.ycombinator.com/companies/razorpay) | Company and founder information |
| Zerodha | [Official company page](https://zerodha.com/about/) | Founder and business background |
| Postman | [Official company page](https://www.postman.com/company/about-postman/) | Founder and API platform information |
| Sarvam AI | [Official website](https://www.sarvam.ai/) | Company and AI focus |

### Dataset structure

Each startup record contains an identifier, name, domain, sector, city, stage, relevance tags, description and associated founder records. Each founder record contains a name, role and educational institution where available. JSON keeps the catalogue inspectable and easy to extend without external APIs.

### Data quality and validation

Company descriptions, sectors and tags support personalised recommendations. Tags are relevance signals, not independently confirmed internal technology stacks. Missing educational fields are left absent rather than inferred by the matching engine. The catalogue does not store confirmed founder email addresses.

The saved DNS benchmark identified MX, SPF and DMARC records across all 20 domains. These checks validate published email infrastructure, not founder identities, employment history or individual mailboxes.

### Limitations and future improvements

The catalogue is not a continuously updated directory. Individual records lack source URLs, verification timestamps and complete employment histories. Before production use, I would corroborate each fact against official company pages and permitted public directories, record source URLs and review dates, remove unsupported information, deduplicate records and introduce freshness and confidence indicators.

This approach prioritises relevance, transparency, low operational cost and responsible data handling over unnecessary data volume.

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

| Scenario per 1,000 founders | Checks | Estimated cost (USD) |
| --- | ---: | ---: |
| Local pattern generation and DNS checks | — | $0 additional API fees |
| One candidate per founder | 1,000 | $3–$10 |
| Two candidates per founder | 2,000 | $6–$20 |
| All six candidates (not recommended) | 6,000 | $18–$60 |

The planning rate of $0.003–$0.01 per check is based on the low-volume pricing research collected for this assignment, not a binding vendor quote. The resulting budget is **$3–$20 per 1,000 founders** for one or two checks each, before minimum credit purchases, additional catch-all checks, taxes and labour. As a premium-provider comparison, a reported ZeroBounce package of 2,000 credits for $39 would cover up to two checks per founder, assuming one credit per check. Confirm live prices and credit rules before purchasing.

Pricing references: [ZeroBounce](https://www.zerobounce.net/pricing), [Bouncer](https://www.usebouncer.com/pricing/), [DeBounce](https://debounce.com/pricing/). These are prospective production expenses; no paid verifier is integrated or required by the prototype. Domain-level results can be reused; mailbox-level results must be cached separately by address.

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

The six engine tests cover ranking, filters, score consistency, email grounding, shared-school handling, send guards and pattern weights. All six passed in my final local test run, and I completed a self-addressed test email. Browser automation and full API integration tests are not included.

## 7. Costs

The local prototype has no paid API or model-inference charges. It uses the user's existing computer and internet connection. Hosting is not required for the GitHub submission option; any free-tier deployment would depend on provider limits and persistent storage availability.

At 1,000 founders, the illustrative mailbox verification budget is $3–$20 before minimum purchases; the reported premium-provider package is $39 for 2,000 credits, subject to the assumptions above. At scale, I would separately budget database storage, background jobs, email integration, monitoring, data maintenance and verification credits. I would measure cost per verified contact and per useful reply before committing to a provider. No production infrastructure cost has been measured.

## 8. Limitations and trade-offs

- Small seed dataset; individual founder facts lack recorded provenance.
- DNS records do not establish mailbox existence or deliverability; transient errors and provider heuristics can mislead.
- Keyword-based matching misses semantic relationships; school matching is a substring heuristic.
- Rule-based CV extraction can miss unusual layouts and scanned PDFs; users must review the result.
- Template drafts and lint checks are not guarantees of truth; edited drafts still require review.
- No authentication, tenant isolation, independent recipient ownership verification or automatic reply detection. Follow-up dates are stored, not scheduled notifications.
- SQLite and local outbox are appropriate for a local demo, not a multi-user service. Real sending should remain disabled for the assignment.
- All six engine tests passed in the final local run; browser and production-scale testing remain future work.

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

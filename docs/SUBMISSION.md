# Reachout — Proofr Submission Notes

**Candidate:** Mohammed Imaad Sharieff  
**Role:** Founding Full-Stack Tech Intern  
**Portfolio:** https://imaad-labs-iota.vercel.app/  
**Submission form:** https://tally.so/r/KplXXz  
**Deadline:** Monday, 7 December 2026, 6 PM IST

## 1. Submission links

| Field | Value to submit |
| --- | --- |
| Tool | [Insert hosted URL or GitHub repository URL with setup instructions] |
| GitHub repository | [Confirm actual repository URL; expected: https://github.com/Imaad00/Reachout] |
| Methodology Doc | [Insert public-view Google Doc URL] |
| Hours spent | [Enter actual hours spent] |

## 2. Database and founder-email approach

I built Reachout with a seed database of 20 Indian startups and 32 founders across fintech, AI, developer tools, commerce, mobility, education, health and hiring. I selected engineering-oriented companies with clear products and a mix of stages relevant to my interests. The dataset was compiled from publicly known company information; individual founder facts still require source-by-source validation.

The tool generates six heuristically ranked email patterns from a founder's name and company domain, then checks MX, SPF and DMARC records using dnspython. My saved benchmark covers 20 domains: all 20 had MX, SPF and DMARC records, with a median lookup of 327 ms and a total runtime of 4.56 seconds. These checks establish domain-level signals, not mailbox existence. Every candidate address remains labelled unverified. Pattern weights are heuristics, not measured deliverability probabilities. The benchmark is a saved historical result, not a fresh check.

For production, I would use published business contact information where available and a compliant bulk mailbox verifier for the top one or two patterns. At an assumed low-volume rate of $0.003–$0.01 per check, 1,000–2,000 checks cost an estimated $3–$20 per 1,000 founders, excluding minimum purchases and extra checks. A reported ZeroBounce package of 2,000 credits for $39 illustrates a premium-provider alternative. Confirm current pricing and credit rules before purchase: [ZeroBounce](https://www.zerobounce.net/pricing), [Bouncer](https://www.usebouncer.com/pricing/), [DeBounce](https://debounce.com/pricing/). No paid verification service is integrated in the prototype. Domain checks can be cached by domain; mailbox checks must be cached separately by address.

## 3. Optional: beyond the product

I would prioritise warm introductions through opt-in alumni and Proofr community connections, timely outreach based on permitted hiring and product signals, and outcome-driven ranking. I would add source-backed founder profiles, local semantic matching, OAuth-based sending with explicit approval, bounce suppression and reply-aware follow-ups. For scale, I would introduce PostgreSQL, background jobs and separate domain and mailbox caches. The goal is more meaningful conversations, not more emails.

## 4. About me (if requested)

I am pursuing an M.Tech in Computer Science and Engineering at CMR University. My interests include Python, backend development and AI-based systems. Reachout reflects my interest in building practical, explainable products with lightweight engineering choices.

## 5. Project summary (if requested)

Reachout is a lightweight cold-email outreach tool for Indian startups. It extracts an editable profile from a CV or text, ranks founders using explainable TF-IDF and shared-background signals, generates editable template-based emails, and tracks outreach in SQLite. It uses Flask, Python, HTML, CSS and JavaScript without requiring a paid API or hosted LLM. The test-send workflow supports local EML drafts and optional restricted SMTP self-sends; it is not intended to contact real founders during the assignment.

See the [README](../README.md), [methodology](METHODOLOGY.md) and [saved DNS benchmark](verification-sample.json) for technical details.

## 6. Final checklist

- [ ] Publish the repository and verify that README setup works from a clean clone.
- [ ] Remove personal profile data from the tracked default profile; use a fictional demo profile.
- [ ] Ensure virtual environments, databases, credentials and outbox files are not tracked.
- [x] Run the automated engine tests (six passed) and complete a self-addressed test email.
- [x] Explore the Mapped reference tool.
- [x] Confirm public GitHub access.
- [ ] Check founder records against public sources and review draft claims.
- [ ] Copy METHODOLOGY.md into a separate Google Doc and enable anyone-with-link viewer access.
- [ ] Check both links in an incognito window.
- [ ] Fill in actual hours, personal details and all remaining Tally questions.
- [ ] Submit before the deadline. Do not send emails to real founders.

> Before publishing: confirm the repository URL, sourcing description, actual hours and test results. Keep private contact details out of this public file. The exact live Tally questions have not been inspected; these notes follow the assignment brief.

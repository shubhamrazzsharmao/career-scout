# Job Hunt Platform — Project specification

Status: initial specification, 9 December 2026. Source: `Job_Hunt_Platform_Blueprint.pdf` (v1.0, 8 December 2026). This is a concise working reference, not a replacement for the original blueprint. See `DECISIONS.md` for approved changes and `PROGRESS.md` for actual implementation status.

## Goal
Build a platform that finds relevant, currently open jobs directly from employer career pages, matches them to a person's profile, tailors a truthful LaTeX resume, assists applications, and tracks replies. Personal usability comes first; friends and a larger audience come later. Initial roles of interest include AI/ML engineering and data science; the planned product supports software, product, strategy/founder's office, and MBA roles too.

## Intended user journey
1. Confirm profile facts and job preferences.
2. Receive fresh, relevant jobs from shared ingestion; see the original source and last verified time.
3. Inspect fit, skill gaps and reasons; select jobs to pursue.
4. Generate and review a tailored PDF/LaTeX resume grounded in confirmed facts.
5. Open the employer's form, optionally fill it with the extension, and personally submit it.
6. Track applications, acknowledgements, assessments, interviews, rejections and offers.

## Architecture baseline (blueprint §§3–4, 11–12)
- Shared ingestion: ATS discovery, fetch, normalize, classify, deduplicate, embed and track lifecycle. Store canonical jobs once per source identity; keep crawl run records and raw snapshots where permitted.
- Core data: PostgreSQL, pgvector, pg_trgm; Redis for queued work/cache; object storage for artifacts when needed.
- Per-user services: profile/fact bank, matching, resume tailoring, application assistance, inbound email tracking.
- Clients: web dashboard, Chrome extension, notifications.
- Modular monolith: one repository and API, separate worker queues as needed. No microservices or distributed infrastructure without a demonstrated requirement.

## Product invariants
- Start with Greenhouse, Lever and Ashby. Add other sources after evaluating permission, reliability and usefulness. A public endpoint is not blanket permission to reuse content.
- Exact deduplication by board and external ID; later cross-source aliasing and repost detection. Missing fields (e.g. salary) remain unknown.
- Expiry: first miss in a complete crawl makes a job suspect; second qualifying miss or reliable direct closure evidence can expire it. Failed/partial crawls do not count. Anomalous empty boards require investigation. Verify freshness before tailoring/applying; exact freshness policy remains to be approved.
- Matching funnel: hard filters, hybrid lexical/vector retrieval, then bounded LLM reranking. Weights and thresholds are hypotheses to validate, not proven results.
- Resume pipeline: confirmed versioned fact bank → JD analysis → plan/write structured JSON with fact IDs → truth guard → escaped fixed LaTeX templates → sandboxed compile → PDF checks and human review. Internal ATS heuristic is not an employer ATS score or guarantee.
- Assisted apply: user reviews and presses Submit; no CAPTCHA bypass, account impersonation or unauthorized automation.
- Gmail: filtered forwarding is blueprint default; do not request restricted scopes during basic sign-in. Verify policy before integration.
- Protect personal data and secrets from the beginning; verify current legal and provider requirements before public use.

## Roadmap (blueprint §14)
| Phase | Intended scope | Blueprint milestone |
|---|---|---|
| P0 | Repo, infrastructure, migrations, CI, auth/observability foundation | Hello deployment and migrations in CI |
| P1 | Greenhouse/Lever/Ashby, discovery, normalization, classification, deduplication, lifecycle | M1: jobs flowing; original target 15k+ active jobs, four crawls/day, <1% stale in manual sample |
| P2 | Profile, fact bank, preferences, matching and digest | M2: 10–20 daily matches; ≥60% relevant in founder feedback |
| P3 | Truthful resume tailoring, LaTeX, PDF checks, diff | M3: 50 audited PDFs, no fabricated facts, median internal score ≥85 |
| P4 | Assisted application extension, answer bank, PDF attach | ≥90% required-field fill rate on sampled forms |
| P5 | Forwarded mail, classifier, tracker and alerts | M4: friends beta; original email accuracy target ≥90% on 200 examples |
| P6 | More ATS connectors and company discovery | Original target 50k+ active India/remote jobs, 3k+ boards |
| P7 | Security, data rights, budgets, public beta and payments | M5: public beta |

The original 20-week timeline assumes 2–3 part-time contributors. Targets are blueprint goals, not achieved results or commitments for the owner's personal MVP. Prioritize a smaller useful ingestion and matching slice first; revised scope and timing require approval.

## Approved P0.2 runtime

Python 3.12 with uv, FastAPI, Uvicorn, Pydantic Settings, synchronous SQLAlchemy 2.x with Psycopg 3, Alembic, and PostgreSQL. Daily development uses a dedicated Supabase-hosted PostgreSQL project over TLS. Use PostgreSQL 16 under Docker Compose for isolated integration and migration verification. The FastAPI process stays on localhost. pytest and Ruff cover testing and code quality. See D-003, D-004, D-006 and D-008 in `DECISIONS.md`.

## Future technology baseline

Redis, Celery, Celery Beat and PostgreSQL vector extensions are deferred. Web and extension tooling, embeddings, LLM providers, LaTeX compilation and object storage remain future proposals. D-008 approves foundation CI on GitHub Actions. Public deployment and Google sign-in are deferred. Sentry is outside P0.2.

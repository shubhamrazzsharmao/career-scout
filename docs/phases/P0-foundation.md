# P0 — Project foundation

Status: documentation bootstrap authorized; runtime implementation not yet authorized.
Source: blueprint §§12, 14 (pages 18–22); see `../DECISIONS.md` for proposed changes.

## Objective
Establish a small, understandable, reproducible local engineering foundation for the future job ingestion engine, with enough documentation to work safely across ChatGPT and Codex sessions.

## P0.0 — Documentation bootstrap (current task)
Create or verify only the minimal context structure:
- `AGENTS.md`, `README.md`, `.gitignore`
- `docs/PROJECT.md`, `docs/DECISIONS.md`, `docs/PROGRESS.md`
- `docs/phases/P0-foundation.md`
- Owner-supplied `docs/Job_Hunt_Platform_Blueprint.pdf` (may be added after bootstrap)

Acceptance criteria: files exist with meaningful content; references resolve except the PDF if not yet provided (report this explicitly); no unrelated files overwritten; no app code, dependencies, services, or credentials created; actual Git status reported if Git exists; progress updated only for actions performed. Local Git initialization is optional and only if explicitly requested. No commit/push/deploy.

## P0.1 — Foundation design (next discussion, not implementation)
Agree on Python/package management, backend layout, database and migration ownership, local infrastructure, when to introduce workers and vector search, test conventions, and CI. Decide whether to defer public deployment, sign-in and Sentry. Record the approved scope before implementation.

## P0.2 — Local runtime foundation (proposed)
Once approved, create only the required backend skeleton, dependency configuration, environment template, local PostgreSQL setup, database connectivity, migration setup, basic health checks and tests. Add Redis/Celery and extensions if included in the approved first slice. Document start/stop and verification commands. Add minimal CI at the agreed point.

Proposed acceptance criteria: a fresh checkout can start the approved local components using documented commands; API health and database connectivity work; migrations apply to a clean database; relevant tests and CI pass; configuration uses environment variables; no secrets in Git. Finalize exact commands and checks with the owner.

## Boundary with P1
The next useful vertical slice is one known Greenhouse board → normalize → idempotently persist → retrieve from FastAPI. This is P1 work, not part of documentation bootstrap. Before expanding, agree source identity and completeness contracts; test repeats and failures using offline fixtures.

## Explicitly out of scope now
ATS implementation, large-scale crawls, expiry engine, AI matching, embeddings, resume tailoring, Gmail, Chrome extension, full frontend, cloud deployment, payment flows. P0 auth/deployment/observability from the original blueprint are pending D-006; do not assume they have been removed or authorized.

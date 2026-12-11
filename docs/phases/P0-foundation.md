# P0 — Project foundation

Status: P0.0 complete. The P0.2 runtime foundation and P0.3 CI verification are authorized.
Source: blueprint §§12, 14 (pages 18–22); see `../DECISIONS.md` for accepted decisions and pending proposals.

## Objective
Establish a small, understandable, reproducible local engineering foundation for the future job ingestion engine, with enough documentation to work safely across ChatGPT and Codex sessions.

## P0.0 — Documentation bootstrap (complete)
Create or verify only the minimal context structure:
- `AGENTS.md`, `README.md`, `.gitignore`
- `docs/PROJECT.md`, `docs/DECISIONS.md`, `docs/PROGRESS.md`
- `docs/phases/P0-foundation.md`
- Owner-supplied `docs/Job_Hunt_Platform_Blueprint.pdf` (may be added after bootstrap)

Acceptance criteria: files exist with meaningful content; references resolve except the PDF if not yet provided (report this explicitly); no unrelated files overwritten; no app code, dependencies, services, or credentials created; actual Git status reported if Git exists; progress updated only for actions performed. Local Git initialization is optional and only if explicitly requested. No commit/push/deploy.

## P0.1 — Foundation design (approved portions)

D-003, D-004 and D-006 establish the architecture, minimum local runtime and deferrals. D-008 establishes Git and CI conventions, the uv lockfile, pytest and Ruff. D-005 and D-007 remain pending for ingestion scope and lifecycle policy.

## P0.2 — Local runtime foundation (authorized)

Add the local FastAPI backend, locked Python environment, PostgreSQL 16 Compose service, typed configuration, synchronous SQLAlchemy and Alembic baseline, liveness and readiness endpoints, tests and setup documentation. Bind the API and Compose database to localhost. Daily development may use a dedicated Supabase PostgreSQL project over TLS. Use Compose PostgreSQL 16 for isolated integration tests and migration verification. Scope migrations to the private `careerscout` schema. The migration baseline contains no business tables.

Acceptance requires a reproducible locked environment, a healthy Compose database with persistence across restarts, a verified migration on a clean database, a localhost API with Swagger, independent liveness, successful and failed database readiness, and passing Ruff and relevant tests. For hosted verification, record the server version, verify readiness with Docker stopped and apply the baseline only after explicit owner authorization. Record any unverified criteria in `../PROGRESS.md`.

## P0.3 — Continuous integration and foundation verification (authorized)

Run locked dependency installation, Ruff, unit tests and isolated PostgreSQL 16 verification on GitHub-hosted Ubuntu. A successful GitHub Actions run can satisfy the outstanding Compose health, migration, integration, readiness and volume persistence criteria. Report the runner result separately from Docker verification on the owner's macOS machine.

P0 requires an observed successful foundation run and documented results. Use the D-008 review and merge conventions.

## Boundary with P1
The next useful vertical slice is one known Greenhouse board → normalize → idempotently persist → retrieve from FastAPI. This is P1 work, not part of documentation bootstrap. Before expanding, agree source identity and completeness contracts; test repeats and failures using offline fixtures.

## Explicitly out of scope now
ATS implementation, large-scale crawls, expiry engine, AI matching, embeddings, resume tailoring, Gmail, Chrome extension, full frontend, cloud deployment, payment flows. Authentication, public deployment and Sentry are outside P0.2. Redis, workers, vector extensions, and business tables are also out of scope.

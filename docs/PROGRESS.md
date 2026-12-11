# Development progress

Last updated: 12 December 2026
Current phase: P0 — Foundation
P0.3 — Verified on GitHub Actions. P0 foundation checks complete.

## Status
- [x] Initial blueprint reviewed in planning workspace.
- [x] Planning/implementation separation agreed.
- [x] Local context files and Markdown link targets verified.
- [x] Existing blueprint PDF verified at `docs/Job_Hunt_Platform_Blueprint.pdf`.
- [x] Local Git repository initialized.
- [x] Minimum P0.2 architecture and tooling approved.
- [x] Local runtime foundation implemented.
- [x] Hybrid PostgreSQL configuration and isolation checks implemented.
- [x] Compose health, persistence, live migration and PostgreSQL readiness verified on GitHub-hosted Ubuntu.
- [ ] Compose verification repeated on the owner’s macOS machine.
- [x] Hosted server version, TLS connectivity, API readiness without Docker and authorized migration verified.

The repository contains the local FastAPI backend, Alembic baseline, tests and a PostgreSQL Compose configuration. The `origin` remote points to `https://github.com/shubhamrazzsharmao/career-scout.git`.

## Next action
Review the successful foundation run and the feature branch under D-008. Docker verification on the owner’s macOS machine remains separate. Resolve D-005 before starting P1.

## Blockers / open questions
Docker Compose was detected initially without a running daemon. Docker Desktop could not be launched, and the CLI and application were unavailable on recheck. Container health, volume persistence and live migration/readiness passed on GitHub-hosted Ubuntu. These checks have yet to run on the owner’s macOS machine. The owner confirmed the dedicated project setup and authorized the baseline on 12 December. The hosted baseline and readiness are verified. Supabase runs PostgreSQL 17.12, while Compose targets PostgreSQL 16.

D-005 (first usable slice) and D-007 (freshness) remain pending. D-008 is accepted. The blueprint page-count verification from P0.0 found 26 pages with Core Graphics and eight with the `file` command. The phase citations were kept as written.

## Session log
### 2026-12-09 — Planning
- Read blueprint v1.0; agreed to work phase by phase and use repository files for Codex context.
- Prepared documentation starter; local installation not yet verified.

### 2026-12-09 — P0.0 documentation bootstrap
- Moved `phases/P0-foundation.md` to `docs/phases/P0-foundation.md` and renamed `gitignore` to `.gitignore`, preserving both files' contents.
- Verified the eight required files are nonempty and all Markdown link targets resolve. Used `file` to identify the local blueprint PDF.
- Ran `git init`, `git status --short --branch --untracked-files=all`, and `git remote -v`. Used `git check-ignore -v` to verify representative secret, private data, and dependency paths, plus visibility of `.env.example` and the blueprint.
- Updated this progress log. Application tests were skipped because the repository has no application or test suite.

### 2026-12-09 — P0.0 final documentation cleanup
- Updated `README.md` to link to the existing blueprint PDF.
- Opened the local PDF with macOS Core Graphics and verified 26 pages using `CGPDFDocumentGetNumberOfPages`. Reran `file` and reproduced its eight-page report. Kept the phase citations as written.

### 2026-12-09 — P0.2 local runtime foundation
- Recorded the accepted D-003, D-004 and D-006 decisions and the approved parts of D-008. Updated `docs/PROJECT.md`, `docs/phases/P0-foundation.md`, `README.md` and `AGENTS.md`.
- Added `backend/app/`, `backend/migrations/`, `backend/tests/`, `backend/alembic.ini`, `backend/.python-version`, `backend/pyproject.toml`, `backend/uv.lock`, `compose.yaml` and `.env.example`.
- Generated the lock with `uv lock` and installed with `uv sync --locked --no-python-downloads` on macOS arm64 with Python 3.12.5. The sandboxed first resolution failed on DNS. The network-enabled retry succeeded. A clean temporary virtual environment also installed from the lock using the populated cache, and `uv lock --check --offline` passed.
- Ran `ruff check .`, `ruff format --check .` and `pytest -m 'not integration'` via `uv run --locked --offline`. After formatting, both Ruff checks passed and all seven unit tests passed. `pytest -m integration` collected the PostgreSQL test and skipped it without the live database opt-in.
- Ran `alembic heads` and `alembic upgrade head --sql`. Revision `0001` is the only head. Offline SQL creates the Alembic version table and stamps the baseline.
- Started Uvicorn on loopback with synthetic settings and no database listener. The HTTP smoke check verified `/health` 200, `/ready` 503, `/docs` 200 and `/openapi.json` 200, then stopped Uvicorn. An earlier attempt against a reserved socket timed out. The closed-port retry passed.
- Parsed `compose.yaml` with Ruby's YAML parser and checked the single PostgreSQL service, image tag, loopback binding and named volume declaration. Local Markdown link checks, `git diff --check` and `git check-ignore` for `.env` and the local virtual environment passed.
- Skipped live Compose, persistence and migration checks because Docker is unavailable. No commit, push or deployment was performed.

### 2026-12-10 — Hybrid PostgreSQL development
- Recorded the D-004 refinement and updated the project, phase spec, README, AGENTS and environment template. Retained the existing PostgreSQL 16 Compose file and Python lockfile.
- Added the shared `DATABASE_URL` override, mandatory remote TLS, a bounded API pool, and application-only Alembic schema and autogeneration filters. Isolated the opt-in PostgreSQL test behind its own loopback database URL.
- Ran `ruff check .`, `ruff format --check .` and `pytest -m 'not integration'` through `uv run --locked --offline`. Ruff and all 21 unit tests passed. The live test was collected and skipped without local test configuration.
- Ran `alembic -x bootstrap_schema=1 upgrade head --sql` using a synthetic hosted URL. SQL creates only the `careerscout` schema and its Alembic version table, then stamps revision `0001`. No connection was attempted. A loopback Uvicorn smoke check returned `/health` 200, `/ready` 503 with an unavailable database, and `/docs` 200.
- Checked that `.env` and `.env.test` are ignored. No hosted connection, schema changes, commit or push was performed.

### 2026-12-12 — Hosted verification preflight
- Confirmed the root `.env` is ignored and untracked. The file was empty and settings rejected the missing database configuration before any PostgreSQL connection. The connected Supabase project list did not include `career-scout-dev`.
- Ruff lint and format checks passed, and `pytest -m 'not integration'` passed all 21 unit tests. Explicit integration invocations with a missing test URL and a synthetic remote test URL both rejected configuration before opening a connection.
- Reviewed `alembic -x bootstrap_schema=1 upgrade head --sql` using a synthetic URL. It only creates the `careerscout` schema, creates its Alembic version table and records revision `0001`. The hosted migration and live HTTP checks were not run. Docker verification remains pending.

- Rechecked after the owner saved `.env`. Git still ignores the untracked file and the application parsed the direct Supabase URI with TLS required. DNS resolution failed for the direct endpoint, so live checks and the hosted baseline remain pending. Use the project's Session pooler URI on port 5432 for the next preflight.

### 2026-12-12 — Hosted verification complete
- Corrected an unencoded character in the Session pooler URL and verified that Git ignores the untracked environment file. Connected with TLS active to PostgreSQL 17.12.
- Inspected the schemas before migration and confirmed the application schema was absent. Applied the authorized Alembic baseline and verified `0001 (head)`. The catalog comparison showed only the new `careerscout` schema, its version table and the table's primary-key index.
- FastAPI TestClient returned HTTP 200 for both `/health` and `/ready` using the live hosted database without Docker. Local Compose verification remains pending.

### 2026-12-12 — P0.2 review follow-up
- Tested FastAPI TestClient with standard HTTPX 0.28.1. It passed the unit suite but triggered Starlette 1.10.0's fallback deprecation warning. Retained HTTPX2 as Starlette's supported TestClient dependency and restored the original lockfile, including HTTPX2 2.18.1, without dependency upgrades.
- Clarified isolated readiness and migration verification in `README.md`. With a synthetic test env file, verified that uv and app settings select the same loopback target for Alembic and the explicit test URL. Offline Alembic rendered the expected private-schema baseline without connecting to a database. Compose PostgreSQL 16 and hosted PostgreSQL 17.12 remain a known environment mismatch.
- Ran `uv sync --locked --no-python-downloads`, `uv lock --check --offline`, Ruff lint and format checks, and `pytest -m 'not integration' -W error`. All 21 unit tests passed with warnings treated as errors. Confirmed FastAPI TestClient uses HTTPX2. Docker was unavailable, so the isolated live readiness, migration and persistence checks remain pending.

### P0.3 — Foundation CI implementation
- Recorded the full D-008 approval and updated the phase spec, README and repository instructions. Foundation CI checks the locked environment and verifies PostgreSQL 16 using a run-specific Compose project on GitHub-hosted Ubuntu.
- Locally verified workflow YAML and shell syntax, lockfile consistency, locked dependency installation, Ruff lint and formatting, all 21 unit tests with warnings as errors, and offline SQL for the Alembic baseline. Docker remained unavailable on macOS.
- [Foundation CI run 48899207365](https://github.com/shubhamrazzsharmao/career-scout/actions/runs/48899207365) succeeded for `f4a58f6`. GitHub reported success for locked quality checks, fresh healthy PostgreSQL 16, Alembic `0001 (head)`, the live readiness test with the no-skip assertion, liveness and readiness during database downtime, recovery and revision persistence across container recreation, and disposable volume cleanup.

For future entries record date, task, files changed, tests/checks actually run and results, blockers, and next action. Do not add personal data or secrets.

# Architecture decision log

Record decisions only after owner approval. Status values: Proposed, Accepted, Partially accepted, Superseded, Rejected. The blueprint is the starting reference; accepted decisions override conflicting blueprint recommendations. Do not infer implementation completion from a decision.

## D-001 — Separate planning and implementation
Status: Accepted (9 December 2026)

ChatGPT is the planning, architecture and learning workspace; Codex in VS Code is the primary implementation agent. Repository documentation transfers approved context between them. Work in small, phase-scoped tasks and review results before moving on.

## D-002 — Documentation-only bootstrap
Status: Accepted (9 December 2026)

Start with minimal folders, `AGENTS.md`, `README.md`, `.gitignore`, the blueprint and working Markdown documentation. No application code or dependency setup in this first task. The owner will place the original PDF in `docs/`.

## D-003 — Architecture and module layout
Status: Accepted (9 December 2026)

Use a single Git monorepo with a modular monolith backend. Organize business code by feature and share infrastructure. Keep shared job ingestion separate from per-user operations. Introduce business modules as their phases begin. Future API, worker and scheduler processes can share the backend codebase. Microservices and distributed infrastructure are outside this design.

## D-004 — Minimum runtime stack
Status: Accepted (9 December 2026)

Use Python 3.12, FastAPI, Uvicorn, Pydantic and Pydantic Settings. Use PostgreSQL 16, synchronous SQLAlchemy 2.x sessions and Psycopg 3 as the synchronous driver. Manage schema changes with Alembic from the start. Use Docker Compose for local PostgreSQL and uv for the Python environment with `pyproject.toml` and a version-controlled `uv.lock`. Use pytest and Ruff. Defer Redis, Celery, Celery Beat and vector extensions until their capabilities are required.

Refinement accepted 10 December 2026. Use Supabase-hosted PostgreSQL for everyday development on the owner's 8 GB Apple Silicon Mac. Retain PostgreSQL 16 under Docker Compose for isolated local integration and migration verification. Use standard synchronous Psycopg with TLS. Prefer a direct connection for migrations when reachable and use the Session pooler on port 5432 when IPv4 access is needed. Scope Alembic and application objects to a private schema outside the Supabase Data API. D-006 still defers application deployment and authentication.

## D-006 — Authentication and deployment timing
Status: Accepted (9 December 2026)

P0.2 runs the application on localhost and keeps private user data out of the foundation. The hosted development database is covered by the D-004 refinement. Defer Google sign-in, cloud deployment and production infrastructure. Sentry is outside the current scope. Establish authentication and authorization before exposing private user functionality to other users.

## D-008 — Git and quality conventions
Status: Partially accepted (9 December 2026)

Use a version-controlled uv lockfile, pytest for tests and Ruff for linting and formatting. Git branching, merge policy and CI conventions remain pending.

## Pending decisions (not implementation authorization)
| ID | Topic | Current proposal / question |
|---|---|---|
| D-005 | First usable slice | Start with one Greenhouse board and validated persistence; later expand coverage and matching. Agree MVP targets before P1 work. |
| D-007 | Lifecycle freshness | Resolve the blueprint's six-hour shortcut versus live pre-apply verification. Distinguish network failure from confirmed closure before implementing lifecycle rules. |
| D-008 | Git and CI conventions | Confirm branch strategy, merge policy and CI checks before establishing team or automation conventions. |

## Template for future decisions
- ID and title:
- Status / date:
- Context and alternatives:
- Decision and rationale:
- Consequences / trade-offs:
- Supersedes (if applicable):

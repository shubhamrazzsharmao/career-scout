# Architecture decision log

Record decisions only after owner approval. Status values: Proposed, Accepted, Superseded, Rejected. The blueprint is the starting reference; accepted decisions override conflicting blueprint recommendations. Do not infer implementation completion from a decision.

## D-001 — Separate planning and implementation
Status: Accepted (9 December 2026)

ChatGPT is the planning, architecture and learning workspace; Codex in VS Code is the primary implementation agent. Repository documentation transfers approved context between them. Work in small, phase-scoped tasks and review results before moving on.

## D-002 — Documentation-only bootstrap
Status: Accepted (9 December 2026)

Start with minimal folders, `AGENTS.md`, `README.md`, `.gitignore`, the blueprint and working Markdown documentation. No application code or dependency setup in this first task. The owner will place the original PDF in `docs/`.

## Pending decisions (not implementation authorization)
| ID | Topic | Current proposal / question |
|---|---|---|
| D-003 | Architecture | Retain the blueprint's modular monolith and shared/per-user boundaries. Confirm initial module layout. |
| D-004 | Runtime stack | Confirm Python version/package manager, PostgreSQL, ORM, migrations, and Docker Compose setup. Decide when Redis/Celery and vector extensions enter. |
| D-005 | First usable slice | Start with one Greenhouse board and validated persistence; later expand coverage and matching. Agree MVP targets. |
| D-006 | P0 deployment/auth | Consider deferring deployment, Google sign-in and Sentry until a local single-user slice works. Blueprint originally includes these in P0. |
| D-007 | Lifecycle freshness | Resolve blueprint's six-hour shortcut versus genuinely live pre-apply verification; distinguish network failure from confirmed closure. |
| D-008 | Git/quality conventions | Confirm branch strategy, dependency lockfile, lint/format tools, test layout and CI checks. |

## Template for future decisions
- ID and title:
- Status / date:
- Context and alternatives:
- Decision and rationale:
- Consequences / trade-offs:
- Supersedes (if applicable):

# Job Hunt Platform

A career-page-first job discovery and application workflow for personal use first, with a path to multi-user operation.

## Status
P0.2 is implemented and partially verified. The hosted baseline and readiness checks passed on Supabase PostgreSQL 17.12. Local Compose still targets PostgreSQL 16. Container health, volume persistence, migrations and the live integration test remain pending.

## Start here
- [Repository instructions](AGENTS.md)
- [Project specification](docs/PROJECT.md)
- [Architecture decisions](docs/DECISIONS.md)
- [Progress and handoff](docs/PROGRESS.md)
- [Current phase: P0](docs/phases/P0-foundation.md)
- [Blueprint PDF](docs/Job_Hunt_Platform_Blueprint.pdf)

## Development setup

Install Python 3.12 and uv. From **`backend/`**, run `uv sync --locked --no-python-downloads`. The API always runs on localhost. Daily development can use Supabase with Docker completely stopped. Docker and Compose are needed for isolated local PostgreSQL checks.

From the **repository root**, run `test -f .env || cp .env.example .env` and edit the ignored `.env` locally. FastAPI and Alembic load this same root file. Exported environment variables override the file. A nonempty `DATABASE_URL` selects a URL and takes precedence over all `POSTGRES_*` fields. An empty or absent URL selects local PostgreSQL using `POSTGRES_DB`, `POSTGRES_USER`, `POSTGRES_PASSWORD`, and `POSTGRES_PORT` (default 5432). Compose reads the `POSTGRES_*` variables only.

Before switching databases, stop Uvicorn, clear any exported overrides with `unset DATABASE_URL POSTGRES_DB POSTGRES_USER POSTGRES_PASSWORD POSTGRES_PORT`, then edit `.env` and restart. Check the intended project or local container before running Alembic. Keep connection URLs, passwords and any local certificates out of Git and chat.

### Supabase for daily development

1. Use a dedicated development project. In the dashboard's **Data API** integration, turn **Enable Data API** off. Keep `careerscout` out of **Exposed schemas** if the Data API is ever enabled. The backend uses PostgreSQL over Psycopg. It needs no API keys or Supabase SDK. [Supabase Data API security](https://supabase.com/docs/guides/api/securing-your-api)
2. In **Connect**, copy the **Session pooler** URI on port 5432 for IPv4 access. Use the exact hostname and username from that panel, and put the URI in `DATABASE_URL` in `.env`. Use the **Direct connection** for migrations when reachable, or the **Session pooler** otherwise. Keep the transaction pooler out of this workflow. Percent-encode reserved characters in the password and any certificate path. [Supabase connection modes](https://supabase.com/docs/guides/database/connecting-to-postgres)
3. Download the server root certificate from **Database Settings** and prefer `sslmode=verify-full&sslrootcert=/absolute/path/to/supabase-ca.cer` where supported. Use the dashboard hostname for hostname verification. Example format with placeholders:

   ```dotenv
   DATABASE_URL="postgresql+psycopg://<username>:<encoded-password>@<session-host>:5432/postgres?sslmode=verify-full&sslrootcert=/absolute/path/to/supabase-ca.cer"
   ```

   A bare `postgresql://` URI also works. Remote URLs default to `sslmode=require`, which enforces TLS. Use `verify-full` to authenticate the server and verify its hostname. The application pool uses two connections per process with no overflow, a five-second pool wait, a five-second connect timeout, pre-ping, and recycling after 300 seconds. Alembic uses an unpooled connection. [Supabase certificate setup](https://supabase.com/docs/guides/database/psql)
4. Use the Supabase SQL Editor to run `SHOW server_version;` and compare the reported major version with local PostgreSQL 16. The dedicated development project reported PostgreSQL 17.12 during hosted verification. This is a known environment mismatch with Compose PostgreSQL 16. Keep migrations compatible with PostgreSQL 16 and verify them in Compose before applying them to the hosted project.
5. After authorizing the baseline on that dedicated project, follow **Migrations** below. Start the API normally with Docker stopped. If switching the URL temporarily for a direct migration, restore the session URL before starting the API.

### Local Docker PostgreSQL

Leave `DATABASE_URL` blank in `.env` and set `POSTGRES_PASSWORD` to a local password (generate one with `openssl rand -hex 24`). Set `POSTGRES_PORT` to a free port if 5432 is in use. From the **repository root**:

```sh
docker compose up -d --wait db
docker compose ps db
```

The Compose service uses PostgreSQL 16, binds to loopback, and initializes the role and database only when its named volume is new. Stop it with `docker compose stop db` to preserve the volume. To check persistence, apply the baseline, stop and start the service again, and confirm `alembic current` still reports `0001 (head)`.

### Migrations

From **`backend/`**, on the first authorized migration for the selected database:

```sh
uv run --locked alembic -x bootstrap_schema=1 upgrade head
uv run --locked alembic current
```

The bootstrap flag creates the private `careerscout` schema if needed. Alembic stores its revision table there and limits autogeneration to that schema. Define future app tables there and schema-qualify handwritten migration operations. Keep `public` and provider-managed schemas out of application migrations. The baseline contains no business tables. An old P0.2 stamp in `public.alembic_version` can remain untouched. On subsequent runs, use `uv run --locked alembic upgrade head`.

### Run the API

From **`backend/`**:

```sh
uv run --locked uvicorn app.main:app --host 127.0.0.1 --port 8000
```

Open [Swagger UI](http://127.0.0.1:8000/docs). From another terminal:

```sh
curl -i http://127.0.0.1:8000/health
curl -i http://127.0.0.1:8000/ready
```

Liveness returns 200 while the app runs. Readiness returns 200 with a reachable database and 503 otherwise. In local mode, stop Compose PostgreSQL to check failure behavior while keeping the API running.

## Checks

From **`backend/`**, run:

```sh
uv run --locked ruff check .
uv run --locked ruff format --check .
uv run --locked pytest -m 'not integration'
```

### Isolated PostgreSQL readiness test

For the read-only PostgreSQL integration test, create a separate ignored `.env.test` at the **repository root**. Replace both instances of `<test-password>` with the same generated local test password.

```dotenv
POSTGRES_DB=careerscout_test
POSTGRES_USER=careerscout_test
POSTGRES_PASSWORD=<test-password>
POSTGRES_PORT=55432
CAREERSCOUT_TEST_DATABASE_URL=postgresql://careerscout_test:<test-password>@127.0.0.1:55432/careerscout_test
```

Generate a local test password with `openssl rand -hex 24`. Choose a free non-default port and update both port entries together. From the repository root, start the separate Compose project with `--env-file .env.test`. Exported variables take precedence over the file, so clear any existing overrides first.

```sh
unset POSTGRES_DB POSTGRES_USER POSTGRES_PASSWORD POSTGRES_PORT CAREERSCOUT_TEST_DATABASE_URL
docker compose -p careerscout-test --env-file .env.test up -d --wait db
docker compose -p careerscout-test --env-file .env.test port db 5432
cd backend
env -u CAREERSCOUT_TEST_DATABASE_URL CAREERSCOUT_TEST_POSTGRES=1 \
  uv run --locked --env-file ../.env.test pytest -m integration
```

Confirm the published port matches `CAREERSCOUT_TEST_DATABASE_URL`. uv loads that variable from `.env.test`, and the test validates it before overriding the app's `DATABASE_URL` for the test process. The guard requires loopback, a non-default port, and the dedicated database and role. A missing or remote test URL fails before any connection.

### Isolated live migration verification

Start the isolated database as above with a fresh test volume. If a previous run already migrated that volume, use a fresh Compose project name and an available test port to verify the baseline from scratch. Use that project name for the start, port check and stop commands.

Run the following from **`backend/`** with the isolated container running. The command clears inherited local database fields, forces `DATABASE_URL` empty for the child process, and checks the test settings before invoking Alembic. An empty `DATABASE_URL` selects the loopback settings from `.env.test` even if the root `.env` contains a hosted URL.

```sh
env -u POSTGRES_DB -u POSTGRES_USER -u POSTGRES_PASSWORD -u POSTGRES_PORT \
  DATABASE_URL= uv run --locked --env-file ../.env.test sh -ec '
    test -z "${DATABASE_URL:-}"
    test "${POSTGRES_DB:-}" = careerscout_test
    test "${POSTGRES_USER:-}" = careerscout_test
    test -n "${POSTGRES_PASSWORD:-}"
    test "${POSTGRES_PORT:-5432}" != 5432
    alembic -x bootstrap_schema=1 upgrade head
    alembic current
  '
```

Expect `0001 (head)`. To verify persistence, stop and restart the same Compose project, then rerun the guarded command with the upgrade line removed. Stop the test database from the **repository root** with `docker compose -p careerscout-test --env-file .env.test stop db`. The stop command preserves the isolated volume.

## GitHub Actions

Foundation CI runs on pushes to branches (including `main`), pull requests targeting `main`, and manual dispatch. Overlapping push and pull-request runs for the same source branch share a concurrency group, so GitHub cancels superseded runs. Use short-lived branches, pull requests into `main`, and a squash merge after successful CI and owner review.

The GitHub-hosted Ubuntu job checks the uv lockfile, installs locked dependencies and runs Ruff and the non-integration tests with warnings as errors. It then provisions an isolated PostgreSQL 16 instance using the same Compose file, a generated password, a run-specific project and a non-default loopback port. It checks the fresh database, Alembic baseline, real readiness integration test, readiness failure and recovery, and named-volume persistence across container recreation. Cleanup removes only the disposable CI containers and volume. The job uses no hosted database credentials.

Open **Actions → Foundation CI**, select the run for the commit, then expand the failing step in the **foundation** job. The **Checks** tab of a pull request also links to its run. A successful runner check verifies Compose on Ubuntu. The local instructions above reproduce the setup on a Docker-enabled machine. Hosted Supabase uses PostgreSQL 17.12 and remains separate from both.

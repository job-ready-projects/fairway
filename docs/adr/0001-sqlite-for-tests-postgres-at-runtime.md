# ADR 0001: SQLite for tests, Postgres at runtime

- Status: Accepted
- Date: 2026-12-17

## Context

risk-api runs on Postgres. Its tests also have to run in places with no
services: a contributor's laptop, and the isolated container that an automated
coding agent works in (empty environment, no network beyond package
registries). Benchmark tasks built from this repo are judged by running tests,
so a test run must be hermetic and give the same result every time.

## Decision

The test suite uses an in-memory SQLite database, created fresh per test. The
application code uses only SQLAlchemy features that behave the same on both
engines. A separate CI job runs the same suite against Postgres 16 by setting
`FAIRWAY_TEST_DATABASE_URL` (see `.github/workflows/ci.yml` and
`docker-compose.yml`).

## Alternatives considered

- **Postgres in tests via testcontainers.** Truest to production. Needs Docker
  inside the test environment, which the agent container will not have, and
  adds seconds per run.
- **Postgres only in CI, no local tests.** Fast to set up, slow to work with.

## Consequences

- Postgres-only features (JSONB operators, `ON CONFLICT`, advisory locks) are
  off limits in application code unless wrapped behind something the SQLite
  path can also satisfy.
- A dialect difference can slip through locally. The Postgres CI job is the
  guard.

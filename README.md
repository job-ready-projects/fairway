# Fairway

Vessel risk scoring for a fictional maritime risk-intelligence team.

| Service | Stack | What it does |
|---|---|---|
| `services/risk-api` | Python 3.12+, FastAPI, SQLAlchemy 2, Postgres | Stores vessels and their history; scores a vessel from flag state, age, detentions, port calls and sanctions hits |
| `services/ais-ingest` | .NET 8 worker | Reads AIS position reports, detects port calls and posts them to risk-api |

Reference data (flag lists, high-risk ports) is illustrative, not a copy of any
authority's published list.

## risk-api

```bash
cd services/risk-api
uv sync
uv run pytest            # in-memory SQLite, no services needed
uv run ruff check . && uv run mypy src tests

# the same suite on Postgres 16
docker compose up -d postgres
FAIRWAY_TEST_DATABASE_URL=postgresql+psycopg://fairway:fairway@localhost:5432/fairway_test uv run pytest

# after changing an endpoint or schema, refresh the committed spec (a test checks it)
uv run python scripts/export_openapi.py
FAIRWAY_DATABASE_URL=postgresql+psycopg://... FAIRWAY_API_KEY=... \
  uv run uvicorn --factory risk_api.main:create_app
```

Reads are open. Every write (POST, PATCH, DELETE) needs the `X-API-Key` header
to match `FAIRWAY_API_KEY`; if that variable is unset, writes return 503.

The score is the sum of six factors, capped at 100:

| Factor | Points |
|---|---|
| Flag state | white 0, grey 12, unknown 15, black 25 |
| Age | under 5 years 0, 5 to 14: 5, 15 to 24: 12, 25 and over: 20 |
| Detentions, last 36 months | 10 each, at most 25 |
| High-risk port calls, last 12 months | 3 each, at most 15 |
| Flag changes, last 24 months | 10 if 2 or more ("flag hopping") |
| Active sanctions listing | 40 |

Bands: low (under 25), medium (25 to 49), high (50 to 74), critical (75 and
over, or any active sanctions listing).

The rules live in `src/risk_api/rules/` as pure functions of a snapshot, an
`as_of` date and a `ScoringPolicy` (every weight, window and threshold above;
`DEFAULT_POLICY` is the table), so the same inputs always give the same score.

See `services/ais-ingest/README.md` for the worker.

Decisions are recorded in `docs/adr/`.

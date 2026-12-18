# ADR 0002: ais-ingest writes port calls through risk-api, not the database

- Status: Accepted
- Date: 2026-12-17

## Context

ais-ingest turns AIS position reports into port-call records. risk-api already
owns the `port_calls` table, its validation (UN/LOCODE format, departure not
before arrival) and the scoring that reads it.

## Decision

ais-ingest posts each finished port call to `POST /vessels/{imo}/port-calls`
through an `IPortCallSink`. It has no database connection. The message source
is also an interface: a JSON-lines file for local runs now, a queue adapter
later.

## Alternatives considered

- **Write to Postgres directly** (EF Core or Dapper). One fewer network hop and
  batch inserts. Rejected: two services would own one table, and the validation
  rules would have to be kept in step in Python and C#.
- **Publish events for risk-api to consume.** The cleanest decoupling, but it
  needs a second queue and a consumer in risk-api, which Fairway does not need
  yet.

## Consequences

- risk-api must be up for ingest to make progress; failed posts need a retry
  policy (not built yet).
- Only finished port calls are recorded: a vessel still in port has no record
  until it leaves.
- Every piece of logic is testable in memory with fake sources and sinks.

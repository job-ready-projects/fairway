# Contributing

- One change per commit, with its tests in the same commit.
- Conventional commit subjects: `feat(api): ...`, `fix(rules): ...`, `refactor: ...`.
- After changing an endpoint or schema, run `uv run python scripts/export_openapi.py`
  in `services/risk-api`.

## Merging: never squash

Commits carrying a `Bench-Task:` trailer are tasks in Fairway-Bench (the
benchmark that Helmsman is evaluated on; it lives in the helmsman repo). The
benchmark is built from individual commits, so merge pull requests with a merge
commit. Squash-merging would fold several tasks into one commit and break them.
Rebase-merging is safe (tasks are found by trailer, not by hash) but rewrites
hashes, so re-run the extractor afterwards.

# Version history

Each entry is one `run_evals.py` run against `eval_dataset.csv` (30 questions), via `agent.py`.

## v3 — 2026-12-05

**Average accuracy: 30/30 (100.0%)** across 3 runs of `run_evals.py`, model switched from
`claude-sonnet-5` to `claude-haiku-5-5`.

| Run | Accuracy | Tool calls | Failed question IDs |
|---|---|---|---|
| 1 | 30/30 (100.0%) | 31 | — |
| 2 | 30/30 (100.0%) | 31 | — |
| 3 | 30/30 (100.0%) | 32 | — |

Change from v2: only `agent.py`'s `model` constant changed, to `claude-haiku-5-5`.
Accuracy held fully (100% on all 3 runs, same as v2) and tool-call counts were
unchanged — the schema-baked system prompt means the model isn't doing much
query-discovery exploration either way, so this dataset's SQL questions don't appear
to need Sonnet's extra reasoning over Haiku.

Same non-determinism caveat as v1/v2 applies — accuracy/tool-call counts can still
vary run to run since sampling isn't pinned.

## v2 — 2026-12-05

**Average accuracy: 30/30 (100.0%)** across 3 runs of `run_evals.py`.

| Run | Accuracy | Tool calls | Failed question IDs |
|---|---|---|---|
| 1 | 30/30 (100.0%) | 31 | — |
| 2 | 30/30 (100.0%) | 31 | — |
| 3 | 30/30 (100.0%) | 32 | — |

Full logs saved per run: `run4.log`, `run5.log`, `run6.log`.

Change from v1: `agent.py`'s system prompt now has the `trips`/`zones` schema baked in
directly, and the `run_sql` tool description and schema no longer tell the model to
discover it via `SHOW TABLES`/`DESCRIBE`. Since the schema is fixed (same local
`taxi.duckdb` every run), this removes the 2-3 discovery calls the agent used to make
per question — average tool calls per run dropped from ~77.7 (v1) to ~31.3 (v2), with
accuracy holding at 100% across all 3 runs.

Same non-determinism caveat as v1 applies — accuracy/tool-call counts can still vary
run to run since sampling isn't pinned.

## v1 — 2026-12-05

**Average accuracy: 29.67/30 (98.9%)** across 3 runs of `run_evals.py`.

| Run | Accuracy | Tool calls | Failed question IDs |
|---|---|---|---|
| 1 | 29/30 (96.7%) | 78 | 26 |
| 2 | 30/30 (100.0%) | 75 | — |
| 3 | 30/30 (100.0%) | 80 | — |

Full logs saved per run: `run1.log`, `run2.log`, `run3.log`.

Notes on the one failure:

- **Q26** (most common pickup-to-dropoff zone pair, run 1 only): agent's SQL and
  computed zones were correct (`Upper East Side South` -> `Upper East Side North`),
  but the grader's exact-string match expected the separator `->` and the agent wrote
  `to`, so `normalize()` didn't collapse them to the same string. Looks like a grading
  formatting mismatch rather than a real reasoning/SQL error — consistent with the same
  question passing cleanly in runs 2 and 3.

Note: `agent.py`'s `chat()` calls `client.messages.create()` without pinning sampling,
and the installed SDK (`anthropic` 2.6.0) has no `temperature` parameter to pin it with,
so re-running `run_evals.py` can give a different accuracy/failed-ID set run to run.

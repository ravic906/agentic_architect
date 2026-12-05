# Version history

Each entry is one `run_evals.py` run against `eval_dataset.csv` (30 questions), via `agent.py`.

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

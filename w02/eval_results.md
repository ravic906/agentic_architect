# Version history

Each entry is one `score.py` run against `golden.csv` (30 questions), via `agent.py`.

## v2 — 2026-12-05

**Average accuracy: 29.67/30 (98.9%)** across 3 runs of `run_evals.py`.

| Run | Accuracy | Failed question IDs |
|---|---|---|
| 1 | 29/30 (96.7%) | 26 |
| 2 | 30/30 (100.0%) | — |
| 3 | 30/30 (100.0%) | — |

Full logs saved per run: `run1.log`, `run2.log`, `run3.log`.

Notes on the one failure:

- **Q26** (most common pickup-to-dropoff zone pair, run 1 only): agent's SQL and
  computed zones were correct (`Upper East Side South` -> `Upper East Side North`),
  but the grader's exact-string match expected the separator `->` and the agent wrote
  `to`, so `normalize()` didn't collapse them to the same string. Looks like a grading
  formatting mismatch rather than a real reasoning/SQL error — consistent with the same
  question passing cleanly in runs 2 and 3.

Same non-determinism caveat as v1 applies (see below) — accuracy varies run to run
since sampling isn't pinned.

## v1 — 2026-12-01

**Accuracy: 28/30 (93.3%)**
**Failed question IDs: 19, 28**

Notes on the failures:

- **Q19** (most common non-standard RatecodeID): expected 99, agent got 2. Agent's own
  SQL matches the golden query (`group by RatecodeID order by cnt desc`), so this looks
  like the model misreading its own tool result rather than a bad query — worth a closer
  look.
- **Q28** (borough with highest avg tip % on credit card trips): known ambiguity —
  naive per-trip average says Bronx (golden answer), sum-weighted average says Manhattan
  (what the agent computed and chose). See `verify.ipynb` for both numbers.

Note: `agent.py`'s `chat()` calls `client.messages.create()` without pinning sampling,
and the installed SDK (`anthropic` 2.6.0) has no `temperature` parameter to pin it with,
so re-running `score.py` can give a different accuracy/failed-ID set run to run.

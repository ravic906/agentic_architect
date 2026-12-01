# Version history

Each entry is one `score.py` run against `golden.csv` (30 questions), via `agent.py`.

## v1 — 2026-12-01

**Accuracy: 26/30 (86.7%)**
**Failed question IDs: 16, 19, 26, 28**

Notes on the failures:

- **Q16** (trips > 60 min): expected 69988, agent got 72156. Agent used
  `date_diff('second', ..., ...) > 3600`; golden used `date_diff('minute', ..., ...) > 60`.
  DuckDB's minute-level `date_diff` truncates, so a trip of e.g. 60.5 minutes counts as
  `60` minutes (not `> 60`) but `3630` seconds (`> 3600`) — a precision mismatch between
  the two queries, not an agent reasoning error.
- **Q19** (most common non-standard RatecodeID): expected 99, agent got 2. Agent's own
  SQL matches the golden query (`group by RatecodeID order by cnt desc`), so this looks
  like the model misreading its own tool result rather than a bad query — worth a closer
  look.
- **Q26** (most common pickup->dropoff zone pair): expected
  `upper east side south -> upper east side north`, agent answered
  `Upper East Side South to Upper East Side North`. Same zones, same order — just a
  wording/separator mismatch (`->` vs `to`). A formatting convention gap, not a data error.
- **Q28** (borough with highest avg tip % on credit card trips): known ambiguity —
  naive per-trip average says Bronx (golden answer), sum-weighted average says Manhattan
  (what the agent computed and chose). See `verify.ipynb` for both numbers.

## v2 — 2026-12-01

**Accuracy: 27/30 (90.0%)**
**Failed question IDs: 16, 19, 28**

Re-ran with no code changes, to check run-to-run variance. `agent.py`'s `chat()` calls
`client.messages.create()` without pinning sampling — tried adding `temperature=0`, but
the installed SDK (`anthropic` 2.6.0) doesn't accept that parameter at all
(`TypeError: Messages.create() got an unexpected keyword argument 'temperature'`), so
that change was reverted. Run-to-run variance is therefore expected and not something
this code can currently eliminate.

- **Q26 passed this time**: same zone pair, but the model phrased it as
  `Upper East Side South -> Upper East Side North` (matching golden's `->` separator)
  instead of v1's `... to ...`. Confirms v1's Q26 failure was wording variance, not a
  data error.
- **Q16, Q19, Q28** failed again for the same reasons as v1 (seconds/minutes precision,
  apparent misread of its own query result, and the known tip-% ambiguity respectively).

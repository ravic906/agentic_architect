# Version history

Each entry is one `score.py` run against `golden.csv` (30 questions), via `agent.py`.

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

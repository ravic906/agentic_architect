# Week 1: Agent spot check (task 1.5)

Data: NYC yellow taxi, Sep 2026 (`trips`, `zones` in taxi.duckdb)
Agent: agent.py, model claude-sonnet-5, max 8 steps
Verification SQL: w01/verify.ipynb

## Cleaning rules I used
- (e.g. none, raw data as-is / excluded fare_amount <= 0)

## Results

| # | Question | Predicted | Agent answer | My SQL answer | Correct? | What went wrong |
|---|----------|-----------|--------------|---------------|----------|-----------------|
| 1 | How many trips are in the dataset? | N/A* | There are **3,876,044 trips** in the dataset. | 3,876,044 | ✅ | |
| 2 | What is the average fare_amount, in dollars? | N/A* | The average fare_amount across all trips is approximately **$23.10**. | $23.10 (23.0979589989...) | ✅ | |
| 3 | What share of trips were paid by credit card (payment_type = 1), as a percentage? | N/A* | About **60.17%** of trips were paid by credit card (payment_type = 1). | 2,332,127 / 3,876,044 = 60.17% | ✅ | |
| 4 | Which hour of the day (0–23) had the most pickups? | N/A* | Hour **18 (6 PM)** had the most pickups, with 268,207 trips — slightly ahead of 5 PM (255,476) and 7 PM (252,280), confirming the evening rush/early-evening period is the busiest time for taxi pickups. | hour 18, 268,207 trips | ✅ | |
| 5 | How many trips lasted longer than 60 minutes (dropoff minus pickup)? | N/A* | **69,988 trips** lasted longer than 60 minutes (based on the difference between `tpep_dropoff_datetime` and `tpep_pickup_datetime`). | 69,988 | ✅ | |
| 6 | Which pickup zone has the most trips? | N/A* | The pickup zone with the most trips is **Upper East Side South** in Manhattan, with **172,832 trips** — followed by Upper East Side North (155,119) and JFK Airport (151,619). | Upper East Side South | ✅ | |
| 7 | How many trips started at JFK Airport? | N/A* | **151,619 trips** started at JFK Airport (LocationID 132) based on the pickup location (`PULocationID`) in the trips data. | 151,619 | ✅ | |
| 8 | What is the average fare for trips starting at LaGuardia Airport? | N/A* | The average fare for trips starting at **LaGuardia Airport** is **$45.28**, based on 100,040 trips. | $45.28 (45.2822684926...) | ✅ | |
| 9 | What share of all trips start or end at JFK, LaGuardia or Newark, as a percentage? | N/A* | **≈8.32%** of all trips start or end at JFK, LaGuardia, or Newark airports. | ≈8.32% | ✅ | |
| 10 | How many trips start and end in the same zone? | N/A* | **160,076 trips** start and end in the same zone (where PULocationID = DOLocationID). | 160,076 | ✅ | |

\* Predictions weren't recorded before running the agent/SQL this round, so this column is left blank rather than filled in after the fact. Next spot check: write predictions here first, before running verify.ipynb.

## Summary
- Score: 10 / 10
- Predictions right: N/A (no predictions were recorded blind this round)
- Failure patterns: none observed — agent's SQL and final answers matched independent hand-written SQL on all 10 questions
- What I'd change first: record predictions in this table *before* running the agent next time, so the Predicted column is a real blind check rather than blank

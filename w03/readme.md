# Week 3: NYC taxi agent over MCP

An agent that answers questions about NYC yellow taxi data (Sep 2026, 3.88M trips).
The data access lives in an MCP server; the agent gets its tools and schema from it.

## How it works
- `mcp_server.py`: MCP server
  - tool `run_query`: read-only DuckDB SQL over the taxi data
  - resource `taxi://schema`: tables, columns, code meanings, metric definitions
- `agent.py`: MCP clientmcp_ + Claude agent loop (max 8 steps). Connects to the server
  over stdio, gets tools via `list_tools()`, loads the schema via `read_resource()`.

## Setup
1. Python 3.11+, Node.js (for the MCP Inspector)
2. `pip install -r requirements.txt`
3. Add `ANTHROPIC_API_KEY` to `.env`
4. Build the database: `python ../w01/load_data.py`

## Run
- Ask one question: `python agent.py`
- Inspect the server: `mcp dev mcp_server.py`
- Run the eval set: `python run_evals.py`

## Results
30/30 on the 30-question golden set, the same as week 2's best
(the week 2 agent called its tool directly; week 3 goes through MCP).

## Transcripts
1. Question here:"How many trips had a passenger_count of 1
tool_call: run_query: {'sql': 'SELECT COUNT(*) FROM trips WHERE passenger_count = 1'}
{"answer": 2237305}

2. Question here:"What share of trips were paid by credit card (payment_type = 1), as a percentage?"
tool_call: run_query: {'sql': 'SELECT 100.0 * SUM(CASE WHEN payment_type = 1 THEN 1 ELSE 0 END) / COUNT(*) AS pct FROM trips'}
{"answer": 60.17}

3. Question here:"What share of all trips start or end at JFK, LaGuardia or Newark, as a percentage?"
tool_call: run_query: {'sql': "SELECT LocationID, Zone, Borough FROM zones WHERE Zone ILIKE '%JFK%' OR Zone ILIKE '%LaGuardia%' OR Zone ILIKE '%Newark%'"}
tool_call: run_query: {'sql': 'SELECT 100.0 * SUM(CASE WHEN PULocationID IN (1,132,138) OR DOLocationID IN (1,132,138) THEN 1 ELSE 0 END) / COUNT(*) AS pct FROM trips'}
Share of trips starting or ending at JFK, LaGuardia, or Newark airports is approximately 8.32%.
4. Question here:"Among zones with at least 1,000 pickups, which has the highest average fare?"
tool_call: run_query: {'sql': '\nSELECT z.Zone, z.Borough, COUNT(*) AS pickups, AVG(t.fare_amount) AS avg_fare\nFROM trips t\nJOIN zones z ON t.PULocationID = z.LocationID\nGROUP BY z.Zone, z.Borough\nHAVING COUNT(*) >= 1000\nORDER BY avg_fare DESC\nLIMIT 5\n'}
The zone "Outside of NYC" has the highest average fare among zones with at least 1,000 pickups, at approximately 95.76.

{"answer": "Outside of NYC"}

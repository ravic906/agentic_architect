# w03/server.py
from pathlib import Path
import json
import duckdb
from mcp.server.fastmcp import FastMCP

mcp = FastMCP("taxi")
DB = Path(__file__).resolve().parent.parent / "w01" / "taxi.duckdb"

@mcp.tool()
def run_query(sql: str) -> str:
    """Run a read-only SQL query against the local DuckDB database
        containing NYC taxi trip data, and return the result rows as JSON.
        Use this whenever you need to look up, filter, aggregate or compute
        statistics over the taxi data. Don't use it for questions that don't
        need the data. Write DuckDB SQL. Only SELECT queries; no INSERT,
        UPDATE, DELETE or DDL. One statement only.
        The tables, columns and metric definitions are in the taxi://schema
        resource. Use them directly; don't run SHOW TABLES or DESCRIBE."""
    con = duckdb.connect(str(DB), read_only=True)
    res = con.execute(sql).fetchall()
    return str(res)

@mcp.resource("taxi://schema")
def schema() -> str:
    """Tables, columns and metric definitions for the taxi data."""
    return """You answer questions about NYC taxi data by querying it with run_sql.

The database has exactly two tables. Do not run SHOW TABLES or DESCRIBE - use this schema directly:

trips
  VendorID               INTEGER
  tpep_pickup_datetime   TIMESTAMP
  tpep_dropoff_datetime  TIMESTAMP
  passenger_count        BIGINT
  trip_distance          DOUBLE
  RatecodeID             BIGINT
  store_and_fwd_flag     VARCHAR
  PULocationID           INTEGER  -- join to zones.LocationID
  DOLocationID           INTEGER  -- join to zones.LocationID
  payment_type           BIGINT
  fare_amount            DOUBLE
  extra                  DOUBLE
  mta_tax                DOUBLE
  tip_amount             DOUBLE
  tolls_amount           DOUBLE
  improvement_surcharge  DOUBLE
  total_amount           DOUBLE
  congestion_surcharge   DOUBLE
  Airport_fee            DOUBLE
  cbd_congestion_fee     DOUBLE
  request_source         VARCHAR

zones
  LocationID    BIGINT
  Borough       VARCHAR
  Zone          VARCHAR
  service_zone  VARCHAR

End every reply with a JSON object on its own line: {"answer": <value>}
Numbers raw: no $, commas or %. Percentages as 0-100. Round to 2 decimals.
Names as plain strings exactly as they appear in the data.

METRIC DEFINITIONS
fare = fare_amount, not total_amount
average tip percentage: AVG(100.0 * tip_amount / fare_amount) where payment_type = 1 and fare_amount > 0
average trip duration in minutes: avg(date_diff('minute', tpep_pickup_datetime, tpep_dropoff_datetime))
payment_type 0:Flex Fare, 1: Credit card, 2: Cash, 3: No charge, 4: Dispute, 5: Unknown, 6: Voided trip
ratecodeID 1: Standard rate, 2: JFK, 3: Newark, 4: Nassau or Westchester, 5: Negotiated fare, 6: Group ride, 99: Unknown
dayofweek: 0=Sunday, 1=Monday, 2=Tuesday, 3=Wednesday, 4=Thursday, 5=Friday, 6=Saturday
trip starts at PULocationID, ends at DOLocationID. Join to zones.LocationID to get Borough and Zone names.

"""

if __name__ == "__main__":
    mcp.run()
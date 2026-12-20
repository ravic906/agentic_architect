from mcp.server.fastmcp import FastMCP  
import duckdb
from pathlib import Path

mcp= FastMCP("taxi")
DB = Path(__file__).resolve().parent.parent.parent.parent / "w01" / "taxi.duckdb"

@mcp.tool()
def run_query(sql:str) -> str:
    """The tool is used to run a read-only sql query against the duckdb.
    Use this tool when you want to lookup, filter, aggregate or compute statistics over the taxi data.
    Don't use this tool when the question doesn't need data to answer. Use DUCKDB sql and make the
    queries read-only. Only SELECT queries are allowed. No INSERT, UPDATE, DELETE or DDL. One statement only.
    Result rows are json that can be parsed by the agent. The tables, columns and metric definitions 
    are in the taxi://schema resource.
    """
    con = duckdb.connect(str(DB), read_only=True)
    res = con.execute(sql).fetchall()
    return str(res)

@mcp.resource("taxi://schema")
def schema() -> str:
    """Tables, columns and metric definitions for the taxi data."""
    return """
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
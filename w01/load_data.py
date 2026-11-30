from pathlib import Path

import duckdb

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR.parent / "data"

con = duckdb.connect(str(BASE_DIR / "taxi.duckdb"))

con.execute(f"""
    CREATE OR REPLACE TABLE trips AS
    SELECT * FROM read_parquet('{(DATA_DIR / "yellow_tripdata_2026-09.parquet").as_posix()}')
""")

con.execute(f"""
    CREATE OR REPLACE TABLE zones AS
    SELECT * FROM read_csv_auto('{(DATA_DIR / "taxi_zone_lookup.csv").as_posix()}')
""")

trips_count = con.execute("SELECT COUNT(*) FROM trips").fetchone()[0]
zones_count = con.execute("SELECT COUNT(*) FROM zones").fetchone()[0]

print(f"trips: {trips_count} rows")
print(f"zones: {zones_count} rows")

top_zones = con.execute("""
    SELECT zones.Zone, COUNT(*) AS trip_count
    FROM trips
    JOIN zones ON trips.PULocationID = zones.LocationID
    GROUP BY zones.Zone
    ORDER BY trip_count DESC
    LIMIT 10
""").fetchall()

print("\nTop 10 pickup zones by trip count:")
for zone, count in top_zones:
    print(f"{zone}: {count}")

con.close()

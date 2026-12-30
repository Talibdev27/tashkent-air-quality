"""Load daily weather for Tashkent, for the same days as the air data.

Start the database first:  docker compose up -d --wait
Run:  python3 src/load_weather.py   (safe to run again: no day is saved twice)
"""
from datetime import date, timedelta

from psycopg2.extras import execute_values

from get_weather import get_daily_weather
from load_history import FIRST_DAY
from save_air import connect

# One row is one day in Tashkent. A number may be NULL: it is missing.
CREATE_TABLE = """
CREATE TABLE IF NOT EXISTS raw_weather_daily (
    day              DATE PRIMARY KEY,
    temperature_c    DOUBLE PRECISION,
    wind_kmh         DOUBLE PRECISION,
    precipitation_mm DOUBLE PRECISION
)
"""

# If the day is already saved, update it instead of adding a second row.
UPSERT = """
INSERT INTO raw_weather_daily (day, temperature_c, wind_kmh, precipitation_mm)
VALUES %s
ON CONFLICT (day) DO UPDATE SET
    temperature_c    = EXCLUDED.temperature_c,
    wind_kmh         = EXCLUDED.wind_kmh,
    precipitation_mm = EXCLUDED.precipitation_mm
"""


def main():
    yesterday = date.today() - timedelta(days=1)  # today is not finished
    rows = get_daily_weather(FIRST_DAY, yesterday)  # small: one row per day
    conn = connect()
    try:
        with conn, conn.cursor() as cur:  # commit if all is OK, undo if not
            cur.execute(CREATE_TABLE)
            execute_values(cur, UPSERT, rows, page_size=1000)
    finally:
        conn.close()
    missing = sum(None in row for row in rows)
    print(f"{FIRST_DAY} to {yesterday}: saved {len(rows)} days, {missing} with a missing number")


if __name__ == "__main__":
    main()

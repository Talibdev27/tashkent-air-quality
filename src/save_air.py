"""Save one day of hourly PM2.5 for Tashkent in Postgres.

Start the database first:  docker compose up -d --wait
Run:  python3 src/save_air.py 2026-01-15   (no date = yesterday)
"""
import os

import psycopg2
from dotenv import load_dotenv
from psycopg2.extras import execute_values

from get_air import day_from_args, get_hourly_pm25

# measured_at is Tashkent local time. pm2_5 may be NULL: the hour is missing.
CREATE_TABLE = """
CREATE TABLE IF NOT EXISTS raw_air_hourly (
    measured_at TIMESTAMP PRIMARY KEY,
    pm2_5       DOUBLE PRECISION
)
"""

# If the hour is already saved, update it instead of adding a second row.
UPSERT = """
INSERT INTO raw_air_hourly (measured_at, pm2_5)
VALUES %s
ON CONFLICT (measured_at) DO UPDATE SET pm2_5 = EXCLUDED.pm2_5
"""


def connect():
    load_dotenv()  # read the settings from the .env file
    return psycopg2.connect(
        host=os.environ["DB_HOST"],
        port=os.environ["DB_PORT"],
        dbname=os.environ["DB_NAME"],
        user=os.environ["DB_USER"],
        password=os.environ["DB_PASSWORD"],
    )


def save_rows(conn, rows):
    """Create the table if needed, then save (time, pm2_5) pairs."""
    with conn, conn.cursor() as cur:  # commit if all is OK, undo if not
        cur.execute(CREATE_TABLE)
        execute_values(cur, UPSERT, rows, page_size=1000)  # 1000 rows per message


def main():
    day = day_from_args()
    rows = get_hourly_pm25(day)
    conn = connect()
    try:
        save_rows(conn, rows)
    finally:
        conn.close()
    print(f"{day}: saved {len(rows)} hours in raw_air_hourly")


if __name__ == "__main__":
    main()

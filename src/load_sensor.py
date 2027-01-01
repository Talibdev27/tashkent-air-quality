"""Load hourly PM2.5 from a real sensor in Tashkent, to compare with the model.

Source: the free OpenAQ archive, station 8881 (no key needed). It is about
7 km from the point we use for the model. It has no files after 2025-03-04.

Start the database first:  docker compose up -d --wait
Run:  python3 src/load_sensor.py   (safe to run again: no hour is saved twice)
"""
import csv
import gzip
from concurrent.futures import ThreadPoolExecutor
from datetime import date, timedelta

import requests
from psycopg2.extras import execute_values
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

from load_history import FIRST_DAY
from save_air import connect

URL = (
    "https://openaq-data-archive.s3.amazonaws.com/records/csv.gz/locationid=8881/"
    "year={day:%Y}/month={day:%m}/location-8881-{day:%Y%m%d}.csv.gz"
)
LAST_DAY = date(2025, 3, 4)  # the last file of this station
WORKERS = 16  # downloads at the same time

# A session keeps connections open, so many small files load much faster.
session = requests.Session()
retry = Retry(total=3, backoff_factor=1, status_forcelist=[500, 502, 503, 504])
session.mount("https://", HTTPAdapter(pool_maxsize=WORKERS, max_retries=retry))

# hour_end is Tashkent local time: 01:00 is the hour from 00:00 to 01:00.
CREATE_TABLE = """
CREATE TABLE IF NOT EXISTS raw_sensor_hourly (
    hour_end TIMESTAMP PRIMARY KEY,
    pm2_5    DOUBLE PRECISION
)
"""

# If the hour is already saved, update it instead of adding a second row.
UPSERT = """
INSERT INTO raw_sensor_hourly (hour_end, pm2_5)
VALUES %s
ON CONFLICT (hour_end) DO UPDATE SET pm2_5 = EXCLUDED.pm2_5
"""


def get_sensor_day(day):
    """Return (hour_end, pm2_5) pairs of one day, or None if there is no file."""
    response = session.get(URL.format(day=day), timeout=15)
    if response.status_code == 404:  # the sensor has no file for this day
        return None
    response.raise_for_status()  # stop here if there is another error
    lines = gzip.decompress(response.content).decode("utf-8").splitlines()
    return [
        (row["datetime"][:19], float(row["value"]))  # [:19] cuts off "+05:00"
        for row in csv.DictReader(lines)
        if row["parameter"] == "pm25"  # the file also has other gases
    ]


def main():
    days = [FIRST_DAY + timedelta(days=n) for n in range((LAST_DAY - FIRST_DAY).days + 1)]
    with ThreadPoolExecutor(max_workers=WORKERS) as pool:
        files = list(pool.map(get_sensor_day, days))
    rows = [row for file in files if file for row in file]

    conn = connect()
    try:
        with conn, conn.cursor() as cur:  # commit if all is OK, undo if not
            cur.execute(CREATE_TABLE)
            execute_values(cur, UPSERT, rows, page_size=1000)
    finally:
        conn.close()
    print(f"{len(days)} days: {files.count(None)} have no file, saved {len(rows)} hours")


if __name__ == "__main__":
    main()

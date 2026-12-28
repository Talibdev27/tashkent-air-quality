"""Load all hourly PM2.5 for Tashkent, from 2022-08-04 until yesterday.

Start the database first:  docker compose up -d --wait
Run:  python3 src/load_history.py   (safe to run again: no hour is saved twice)
"""
from datetime import date, timedelta

from get_air import get_hourly_pm25
from save_air import connect, save_rows

FIRST_DAY = date(2022, 8, 4)  # the data starts here; earlier hours are empty


def split_by_year(first_day, last_day):
    """Return (start, end) pairs, one for each calendar year."""
    parts = []
    for year in range(first_day.year, last_day.year + 1):
        start = max(first_day, date(year, 1, 1))
        end = min(last_day, date(year, 12, 31))
        parts.append((start, end))
    return parts


def main():
    yesterday = date.today() - timedelta(days=1)  # today is not finished
    conn = connect()
    try:
        for start, end in split_by_year(FIRST_DAY, yesterday):
            rows = get_hourly_pm25(start, end)
            save_rows(conn, rows)  # each year is saved before the next one starts
            missing = sum(pm25 is None for _, pm25 in rows)
            print(f"{start} to {end}: saved {len(rows)} hours, {missing} missing")
    finally:
        conn.close()


if __name__ == "__main__":
    main()

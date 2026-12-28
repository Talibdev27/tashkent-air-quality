"""Get one day of hourly PM2.5 for Tashkent from Open-Meteo.

The numbers come from a computer model of the atmosphere, not a street sensor.

Run:  python3 src/get_air.py 2026-01-15   (no date = yesterday)
"""
import sys
from datetime import date, datetime, timedelta

import requests

URL = "https://air-quality-api.open-meteo.com/v1/air-quality"
WHO_DAILY_LIMIT = 15  # µg/m³, World Health Organization daily guideline


def get_hourly_pm25(first_day, last_day=None):
    """Return a list of (time, pm2_5) pairs, from first_day to last_day.

    Both are date objects. With no last_day, get only first_day.
    """
    last_day = last_day or first_day
    params = {
        "latitude": 41.31,
        "longitude": 69.24,
        "hourly": "pm2_5",
        "start_date": first_day.isoformat(),
        "end_date": last_day.isoformat(),
        "timezone": "Asia/Tashkent",
    }
    response = requests.get(URL, params=params, timeout=60)
    response.raise_for_status()  # stop here if the API returned an error
    hourly = response.json()["hourly"]
    return list(zip(hourly["time"], hourly["pm2_5"]))


def daily_mean(rows):
    """Return the mean PM2.5, or None if any hour is missing."""
    values = [pm25 for _, pm25 in rows]
    if not values or None in values:
        return None
    return sum(values) / len(values)


def day_from_args():
    """Return the date typed after the script name, or yesterday."""
    if len(sys.argv) > 1:
        return datetime.strptime(sys.argv[1], "%Y-%m-%d").date()
    return date.today() - timedelta(days=1)  # yesterday is a finished day


def main():
    day = day_from_args()
    rows = get_hourly_pm25(day)
    for time, pm25 in rows:
        print(time, pm25)

    mean = daily_mean(rows)
    if mean is None:
        print(f"{day}: some hours are missing, so there is no daily mean")
        return
    label = "UNHEALTHY" if mean > WHO_DAILY_LIMIT else "OK"
    print(f"{day}: {len(rows)} hours, mean PM2.5 = {mean:.1f} µg/m³ -> {label}")


if __name__ == "__main__":
    main()

"""Get daily weather for Tashkent from Open-Meteo: temperature, wind and rain.

The numbers come from weather models, not from one weather station.

Run:  python3 src/get_weather.py 2026-01-15   (no date = yesterday)
"""
import requests

from get_air import day_from_args

URL = "https://archive-api.open-meteo.com/v1/archive"

# The API's names for the numbers we want, in the order we save them.
COLUMNS = ["temperature_2m_mean", "wind_speed_10m_mean", "precipitation_sum"]


def get_daily_weather(first_day, last_day=None):
    """Return a list of (day, temperature °C, wind km/h, rain and snow mm).

    Both are date objects. With no last_day, get only first_day.
    """
    last_day = last_day or first_day
    params = {
        "latitude": 41.31,
        "longitude": 69.24,
        "daily": ",".join(COLUMNS),
        "start_date": first_day.isoformat(),
        "end_date": last_day.isoformat(),
        "timezone": "Asia/Tashkent",  # same days as the air data
    }
    response = requests.get(URL, params=params, timeout=60)
    response.raise_for_status()  # stop here if the API returned an error
    daily = response.json()["daily"]
    return list(zip(daily["time"], *(daily[name] for name in COLUMNS)))


def main():
    for day, temperature, wind, rain in get_daily_weather(day_from_args()):
        print(f"{day}: {temperature} °C, wind {wind} km/h, rain and snow {rain} mm")


if __name__ == "__main__":
    main()

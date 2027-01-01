# Tashkent air quality forecast

**Question:** will tomorrow's air in Tashkent be unhealthy?

"Unhealthy" means the average PM2.5 (very small dust) for the day is above 15 µg/m³, the World Health Organization's daily guideline.

**Status:** steps 1 to 4 of the roadmap are done. Python scripts get hourly PM2.5 and daily weather (temperature, wind, rain) and save them in Postgres, from 2022-08-04 until yesterday. dbt removes known bad hours (`analytics.air_hourly`), makes one clean, tested row per day (`analytics.air_daily`) and joins the weather of the same day (`analytics.air_weather_daily`). Step 5 has started: there are two first charts. Nothing is predicted yet.

## Run it

You need Python 3 and Docker Desktop.

```bash
pip3 install -r requirements.txt
cp .env.example .env                 # database settings, only for your computer
docker compose up -d --wait          # start Postgres
python3 src/get_air.py 2026-01-15    # show one day (no date = yesterday)
python3 src/save_air.py 2026-01-15   # save one day in the table raw_air_hourly
python3 src/load_history.py          # save all days, from 2022-08-04 until yesterday
python3 src/get_weather.py 2026-01-15  # show the weather of one day
python3 src/load_weather.py          # save the weather of all the same days
docker compose run --rm dbt build    # make the clean daily tables and test them
python3 src/make_charts.py           # draw the charts in docs/charts/
```

## First charts

![Share of unhealthy days in each month](docs/charts/unhealthy_days_by_month.png)

From October to March, about 3 of 4 days or more are unhealthy. In July and August it is about 1 of 7 or 8.

## Data

[Open-Meteo](https://open-meteo.com/) air quality and weather APIs: free, no key. Hourly PM2.5 for Tashkent starts on 2022-08-04.

**Limit:** these PM2.5 numbers come from a computer model of the atmosphere, not from a street sensor. The weather numbers also come from weather models, not from one weather station.

**Known problem:** from 2022-12-13 17:00 to 2022-12-16 04:00 (60 hours) the PM2.5 values are almost 0. This is very probably a data mistake ([chart](docs/charts/strange_week_2022_12.png)). The raw table keeps them, but dbt marks them as missing ([list](dbt/seeds/known_bad_hours.csv)), so 4 days have no daily mean. A test looks for new cases like this.

## Roadmap

1. Get one day of PM2.5 with Python
2. Save it in Postgres (Docker), then load the full history
3. Add daily weather (temperature, wind, rain)
4. Clean and join both sources with dbt, with tests
5. Explore the data with charts, and compare with a real sensor if one is available
6. Build features, a simple baseline and classification models
7. Automatic tests on GitHub (CI)
8. Daily Airflow run that saves a prediction
9. API and dashboard, then put them online

# Tashkent air quality forecast

**Question:** will tomorrow's air in Tashkent be unhealthy?

"Unhealthy" means the average PM2.5 (very small dust) for the day is above 15 µg/m³, the World Health Organization's daily guideline.

**Status:** steps 1 to 5 of the roadmap are done. Python scripts get hourly PM2.5 and daily weather (temperature, wind, rain) and save them in Postgres, from 2022-08-04 until yesterday. dbt removes known bad hours (`analytics.air_hourly`), makes one clean, tested row per day (`analytics.air_daily`) and joins the weather of the same day (`analytics.air_weather_daily`). There are two first charts, and a comparison with a real sensor (`analytics.model_vs_sensor_daily`). Step 6 has started: `analytics.air_features` has the clues for the model, and every clue comes from the days before the predicted day (a test checks this). `src/baseline.py` scores the simplest forecast, "same as yesterday", on 2026. There is no machine learning model yet.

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
python3 src/load_sensor.py           # save a real sensor's hours, to compare (until 2025-03-04)
docker compose run --rm dbt build    # make the clean daily tables and test them
python3 src/make_charts.py           # draw the charts in docs/charts/
python3 src/baseline.py              # score the simplest forecast on the days of 2026
```

## First charts

![Share of unhealthy days in each month](docs/charts/unhealthy_days_by_month.png)

From October to March, about 3 of 4 days or more are unhealthy. In July and August it is about 1 of 7 or 8.

## Model numbers and a real sensor

742 days, from 2022-10-29 to 2025-02-25, have both numbers:

| | Atmosphere model | Real sensor |
|---|---|---|
| Mean PM2.5 | 18.8 µg/m³ | 39.4 µg/m³ |
| Unhealthy days | 422 (57%) | 583 (79%) |

They give the same answer (unhealthy or not) on 69% of these days. The model numbers are about half of the sensor numbers, and they miss 194 of the 583 days that the sensor calls unhealthy. So a forecast made from the model numbers says what the **model** will show, and the real air can be worse.

The sensor is one point, about 7 km from our model point, and its public files stop on 2025-03-04.

## The baseline to beat

The exam is the 365 days of 2026 (210 unhealthy). No model may learn from them.

| Simple rule | Accuracy | Precision | Recall | F1 |
|---|---|---|---|---|
| Always say "unhealthy" | 0.575 | 0.575 | 1.000 | 0.730 |
| Same as yesterday | 0.767 | 0.799 | 0.795 | 0.797 |

"Same as yesterday" misses 43 of the 210 unhealthy days and gives 42 false alarms. The answers are the atmosphere model's numbers, not a street sensor's.

## Data

[Open-Meteo](https://open-meteo.com/) air quality and weather APIs: free, no key. Hourly PM2.5 for Tashkent starts on 2022-08-04.

[OpenAQ](https://openaq.org/) public archive, station 8881: hourly PM2.5 from a real sensor in Tashkent, free, no key. Used only for the comparison.

**Limit:** the Open-Meteo PM2.5 numbers come from a computer model of the atmosphere, not from a street sensor. The weather numbers also come from weather models, not from one weather station.

**Known problem:** from 2022-12-13 17:00 to 2022-12-16 04:00 (60 hours) the PM2.5 values are almost 0. This is a data mistake: the real sensor shows a mean of 58.5 in the same hours ([chart](docs/charts/strange_week_2022_12.png)). The raw table keeps them, but dbt marks them as missing ([list](dbt/seeds/known_bad_hours.csv)), so 4 days have no daily mean. A test looks for new cases like this.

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

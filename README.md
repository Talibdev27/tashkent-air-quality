# Tashkent air quality forecast

**Question:** will tomorrow's air in Tashkent be unhealthy?

"Unhealthy" means the average PM2.5 (very small dust) for the day is above 15 µg/m³, the World Health Organization's daily guideline.

**Status:** step 1 of the roadmap is done. A Python script gets one day of hourly PM2.5 and says if the day was above the guideline. Nothing is saved and nothing is predicted yet.

## Run it

```bash
pip3 install -r requirements.txt
python3 src/get_air.py 2026-01-15   # no date = yesterday
```

## Data

[Open-Meteo](https://open-meteo.com/) air quality and weather APIs: free, no key. Hourly PM2.5 for Tashkent starts on 2022-08-04.

**Limit:** these PM2.5 numbers come from a computer model of the atmosphere, not from a street sensor.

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

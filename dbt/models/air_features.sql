-- One row per day to predict: the answer (is_unhealthy) and the clues we know BEFORE that day.
-- Every clue comes from the day before or earlier. lag(x, 1) means "x from 1 row above".
-- This is safe because a test checks that air_daily has no missing days (1 row = 1 day).
select
    day,
    is_unhealthy,  -- the answer
    extract(month from day)::int                  as month,
    lag(pm2_5_mean, 1) over days                  as pm2_5_1_day_ago,
    lag(pm2_5_mean, 2) over days                  as pm2_5_2_days_ago,
    lag(pm2_5_mean, 7) over days                  as pm2_5_7_days_ago,
    case when count(pm2_5_mean) over last_7 = 7   -- only if all 7 days have a number
        then avg(pm2_5_mean) over last_7 end      as pm2_5_mean_last_7_days,
    lag(temperature_c, 1) over days               as temperature_1_day_ago,
    lag(wind_kmh, 1) over days                    as wind_1_day_ago,
    lag(precipitation_mm, 1) over days            as precipitation_1_day_ago
from {{ ref('air_weather_daily') }}
window
    days   as (order by day),
    last_7 as (order by day rows between 7 preceding and 1 preceding)  -- stops at yesterday

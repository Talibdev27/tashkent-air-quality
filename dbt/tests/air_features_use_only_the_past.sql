-- Calculates the clues again in another way (by date, not by row) and finds differences.
-- If a clue uses the day itself or a later day, this test fails.
select f.day
from {{ ref('air_features') }} as f
left join {{ ref('air_weather_daily') }} as d1 on d1.day = f.day - 1
left join {{ ref('air_weather_daily') }} as d2 on d2.day = f.day - 2
left join {{ ref('air_weather_daily') }} as d7 on d7.day = f.day - 7
left join lateral (
    select case when count(pm2_5_mean) = 7 then avg(pm2_5_mean) end as mean_7
    from {{ ref('air_weather_daily') }} as w
    where w.day between f.day - 7 and f.day - 1
) as week on true
where f.pm2_5_1_day_ago         is distinct from d1.pm2_5_mean
   or f.pm2_5_2_days_ago        is distinct from d2.pm2_5_mean
   or f.pm2_5_7_days_ago        is distinct from d7.pm2_5_mean
   or f.temperature_1_day_ago   is distinct from d1.temperature_c
   or f.wind_1_day_ago          is distinct from d1.wind_kmh
   or f.precipitation_1_day_ago is distinct from d1.precipitation_mm
   or (f.pm2_5_mean_last_7_days is null) <> (week.mean_7 is null)
   or abs(f.pm2_5_mean_last_7_days - week.mean_7) > 0.000001  -- tiny rounding differences are OK

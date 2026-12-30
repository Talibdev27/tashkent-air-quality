-- One row per day: the air (with the answer) next to the weather of the SAME day.
-- LEFT JOIN keeps every air day, even if its weather is missing, so a test can find it.
select
    air.day,
    air.pm2_5_mean,
    air.is_unhealthy,
    weather.temperature_c,
    weather.wind_kmh,
    weather.precipitation_mm
from {{ ref('air_daily') }} as air
left join {{ source('raw', 'raw_weather_daily') }} as weather
    on weather.day = air.day

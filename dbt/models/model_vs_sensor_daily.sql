-- One row per day that has BOTH numbers: the atmosphere model and the real sensor.
with sensor as (
    select
        (hour_end - interval '1 hour')::date as day,  -- the hour that ends at 00:00 belongs to the day before
        count(*)                             as sensor_hours,
        avg(pm2_5)                           as sensor_mean
    from {{ source('raw', 'raw_sensor_hourly') }}
    where pm2_5 <> -999  -- the sensor writes -999 when it has no reading
    group by 1
)

select
    air.day,
    sensor.sensor_hours,
    air.pm2_5_mean as model_mean,
    sensor.sensor_mean,
    air.is_unhealthy as model_unhealthy,
    sensor.sensor_mean > {{ var('who_daily_limit') }} as sensor_unhealthy
from {{ ref('air_daily') }} as air
inner join sensor on sensor.day = air.day  -- INNER JOIN keeps only days found in both
where air.pm2_5_mean is not null
    and sensor.sensor_hours >= 18  -- at least 3 of every 4 hours

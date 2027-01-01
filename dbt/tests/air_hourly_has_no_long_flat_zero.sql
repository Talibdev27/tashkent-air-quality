-- Finds 24 or more hours in a row with PM2.5 below 2: in Tashkent this is probably a data mistake.
-- If it fails, look at the hours. If they are wrong, add them to seeds/known_bad_hours.csv.
with low as (
    select
        measured_at,
        -- hours that follow each other get the same "run_id"
        measured_at - row_number() over (order by measured_at) * interval '1 hour' as run_id
    from {{ ref('air_hourly') }}
    where pm2_5 < 2
)

select min(measured_at) as first_hour, max(measured_at) as last_hour, count(*) as hours
from low
group by run_id
having count(*) >= 24

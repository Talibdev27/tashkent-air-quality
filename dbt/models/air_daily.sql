-- One row per day in Tashkent. A day needs all 24 hours to get a mean.
with days as (
    select
        measured_at::date as day,
        count(pm2_5)      as hours_measured,  -- count() skips NULL hours (missing or known bad)
        avg(pm2_5)        as mean_of_hours
    from {{ ref('air_hourly') }}
    group by 1
),

complete as (
    select
        day,
        hours_measured,
        case when hours_measured = 24 then mean_of_hours end as pm2_5_mean  -- else NULL
    from days
)

select
    day,
    hours_measured,
    pm2_5_mean,
    pm2_5_mean > {{ var('who_daily_limit') }} as is_unhealthy  -- NULL if there is no mean
from complete

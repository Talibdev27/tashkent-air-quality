-- Hourly PM2.5 without the hours we do not trust (the list is in seeds/known_bad_hours.csv).
-- A bad hour keeps its row, but its number becomes NULL. The raw table does not change.
select
    raw.measured_at,
    case when bad.first_hour is null then raw.pm2_5 end as pm2_5,  -- no match in the list: keep it
    bad.first_hour is not null as is_known_bad
from {{ source('raw', 'raw_air_hourly') }} as raw
left join {{ ref('known_bad_hours') }} as bad
    on raw.measured_at between bad.first_hour and bad.last_hour

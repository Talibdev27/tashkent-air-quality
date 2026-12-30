-- Finds air days that were lost in the join. The test fails if it finds any.
select air.day
from {{ ref('air_daily') }} as air
left join {{ ref('air_weather_daily') }} as joined on joined.day = air.day
where joined.day is null

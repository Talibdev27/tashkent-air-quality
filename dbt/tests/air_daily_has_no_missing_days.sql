-- Finds days that are not exactly 1 day after the row before. The test fails if it finds any.
with steps as (
    select day, day - lag(day) over (order by day) as days_since_previous
    from {{ ref('air_daily') }}
)

select * from steps
where days_since_previous <> 1

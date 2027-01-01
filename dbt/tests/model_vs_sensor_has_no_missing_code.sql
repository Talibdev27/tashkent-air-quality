-- Finds days where a "no reading" code (-999) got into the mean. No rows = the test passes.
select day, sensor_mean
from {{ ref('model_vs_sensor_daily') }}
where sensor_mean < 0

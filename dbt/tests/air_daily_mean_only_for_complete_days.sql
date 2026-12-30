-- Finds days where the mean breaks our rule. The test fails if it finds any.
select * from {{ ref('air_daily') }}
where hours_measured > 24                                -- impossible: a day has 24 hours
   or (hours_measured = 24) <> (pm2_5_mean is not null)  -- a mean only for complete days
   or pm2_5_mean < 0                                     -- dust cannot be negative

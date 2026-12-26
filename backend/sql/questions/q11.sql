-- 11. How many **raw rows** have timestamps stamped in UTC?
-- Raw rows, before any cleaning (decision A6).
select count(*) filter (where created_at like '%Z') as utc_stamped_rows,
       count(*) as raw_rows
from raw.orders;

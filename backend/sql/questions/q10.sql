-- 10. How many **duplicate order rows** did you remove?
-- Deduplication runs before test-order removal (decision A5).
select count(*) as raw_rows,
       count(distinct order_id) as unique_order_ids,
       count(*) - count(distinct order_id) as duplicate_rows_removed
from raw.orders;

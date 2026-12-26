-- 3. What **share of orders** since launch are night orders (%)?
select count(*) filter (where is_night) as night_delivered_orders,
       count(*) as all_delivered_orders,
       100.0 * count(*) filter (where is_night) / count(*) as night_share_pct
from mart.orders
where status = 'DELIVERED' and post_launch;

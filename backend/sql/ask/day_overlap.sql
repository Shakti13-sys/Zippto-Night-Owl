-- Night customers who also placed delivered day orders since launch.
with c as (select customer_id, bool_or(is_night) as night, bool_or(not is_night) as day from mart.orders
           where status = 'DELIVERED' and post_launch and (cast($city as varchar) is null or city = $city)
           group by customer_id)
select count(*) filter (where night) as night_customers,
       count(*) filter (where night and day) as also_order_in_day,
       100.0 * count(*) filter (where night and day) / count(*) filter (where night) as share_pct
from c;

-- 2. What is the **net GMV** (GMV minus refunds) by city since launch? Rank the cities.
-- Refunds carry the original order's city and date, so filtering on post_launch keeps each with its order.
with gmv as (
    select city, sum(gmv) as delivered_gmv
    from mart.orders where status = 'DELIVERED' and post_launch group by city
), ref as (
    select city, sum(refund_amount) as refunded_gmv
    from clean.refunds where post_launch group by city
)
select rank() over (order by delivered_gmv - coalesce(refunded_gmv, 0) desc) as rank,
       city, delivered_gmv, coalesce(refunded_gmv, 0) as refunded_gmv,
       delivered_gmv - coalesce(refunded_gmv, 0) as net_gmv
from gmv left join ref using (city)
order by rank;

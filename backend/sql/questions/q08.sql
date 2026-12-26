-- 8. What is the **night repeat rate**: of customers with at least one night order since launch, what % placed 2 or more?
with per_customer as (
    select customer_id, count(*) as night_orders
    from mart.orders
    where status = 'DELIVERED' and post_launch and is_night
    group by customer_id
)
select count(*) filter (where night_orders >= 2) as repeat_customers,
       count(*) as night_customers,
       100.0 * count(*) filter (where night_orders >= 2) / count(*) as night_repeat_rate_pct
from per_customer;

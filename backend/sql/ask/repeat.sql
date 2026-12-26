-- Night customers with two or more delivered night orders since launch.
with c as (select customer_id, count(*) as n from mart.orders
           where status = 'DELIVERED' and post_launch and is_night and (cast($city as varchar) is null or city = $city)
           group by customer_id)
select count(*) as night_customers, count(*) filter (where n >= 2) as repeat_customers,
       100.0 * count(*) filter (where n >= 2) / count(*) as repeat_rate_pct from c;

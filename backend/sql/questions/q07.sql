-- 7. Which **city** has the most negative contribution margin per night order?
with o as (
    select m.city, count(*) as night_orders,
           sum(cast(c.gross_margin_on_goods as decimal(6,4)) * (m.gmv - m.discount) + m.delivery_fee - m.rider_cost - m.packaging_cost) as cm_before_store_cost
    from mart.orders m cross join clean.cost_sheet c
    where m.status = 'DELIVERED' and m.post_launch and m.is_night
    group by m.city
), s as (
    select city, sum(cast(store_cost as decimal(12,2))) as night_store_cost
    from mart.store_night group by city
)
select rank() over (order by (cm_before_store_cost - night_store_cost) / night_orders) as rank_most_negative_first,
       city, night_orders, cm_before_store_cost, night_store_cost,
       cm_before_store_cost - night_store_cost as contribution_margin,
       (cm_before_store_cost - night_store_cost) / night_orders as cm_per_night_order
from o join s using (city)
order by rank_most_negative_first;

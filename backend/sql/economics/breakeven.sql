-- Delivered night orders a store-night needs to cover its cost, at the observed average order margin.
with o as (
    select city, sum(unit_cm) / count(*) as avg_cm_before_store_cost, count(*) as night_orders
    from order_economics where post_launch and segment = 'night' group by city
), s as (
    select city, count(*) as store_nights, max(store_cost) as cost_per_store_night from mart.store_night group by city
)
select city, avg_cm_before_store_cost, cost_per_store_night,
       cost_per_store_night / nullif(greatest(avg_cm_before_store_cost, 0), 0) as breakeven_orders_per_store_night,
       night_orders * 1.0 / store_nights as actual_orders_per_store_night
from o join s using (city) order by city;

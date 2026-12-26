-- Night margin per order by hour, with each store-night's cost spread over its orders.
select hour, count(*) as orders, sum(unit_cm) / count(*) as before_store_cost,
       (sum(unit_cm) - sum(allocated_store_cost)) / count(*) as cm_per_order
from order_allocation where post_launch and segment = 'night'
  and (cast($city as varchar) is null or city = $city)
group by hour order by hour;

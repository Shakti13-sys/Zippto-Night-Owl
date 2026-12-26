-- Night contribution margin per night order by city, after store-night cost.
with o as (select city, count(*) as night_orders, sum(unit_cm) as cm from order_economics
           where post_launch and segment = 'night' group by city),
     s as (select city, sum(store_cost) as store_cost from mart.store_night group by city)
select city, night_orders, (cm - store_cost) / night_orders as cm_per_night_order
from o join s using (city) where cast($city as varchar) is null or city = $city order by 3;

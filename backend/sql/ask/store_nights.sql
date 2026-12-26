-- Store-nights whose order margin covers the store-night cost, by city.
with o as (select store_id, order_date_ist as night_date, sum(unit_cm) as cm from order_economics
           where post_launch and segment = 'night' group by 1, 2)
select s.city, count(*) as store_nights, count(*) filter (where coalesce(o.cm, 0) > s.store_cost) as covering_cost,
       avg(s.delivered_orders) as orders_per_store_night
from mart.store_night s left join o using (store_id, night_date)
where cast($city as varchar) is null or s.city = $city group by s.city order by s.city;

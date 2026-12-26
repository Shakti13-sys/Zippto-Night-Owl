-- Night orders and contribution (before store cost) per assigned user, by experiment arm.
with o as (select m.customer_id, count(*) as orders, sum(e.unit_cm) as cm
           from order_economics e join mart.orders m using (order_id)
           where e.post_launch and e.segment = 'night' group by 1)
select u.experiment_group, count(*) as assigned_users,
       sum(coalesce(o.orders, 0)) / count(*) as night_orders_per_user,
       sum(coalesce(o.cm, 0)) / count(*) as night_cm_per_user
from mart.experiment_user u left join o using (customer_id)
where cast($city as varchar) is null or u.home_city = $city
group by 1 order by 1;

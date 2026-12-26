-- 4. What is the **average order value** (GMV) of night orders and of day orders since launch?
-- GMV before discounts and refunds.
select case when m.is_night then 'night' else 'day' end as segment, count(*) as delivered_orders, sum(m.gmv) as gmv,
       sum(m.gmv) / count(*) as average_order_value
from mart.orders m
where m.status = 'DELIVERED' and m.post_launch
group by 1 order by 1 desc;

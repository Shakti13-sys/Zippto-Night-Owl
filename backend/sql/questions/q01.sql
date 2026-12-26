-- 1. How many **delivered orders** are there after cleaning (all 16 weeks)?
select count(*) as delivered_orders
from mart.orders
where status = 'DELIVERED';

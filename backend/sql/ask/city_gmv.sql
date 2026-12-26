-- Net GMV (GMV minus refunds) by city since launch.
select city, count(*) as delivered_orders, sum(gmv) - sum(refund_amount) as net_gmv
from mart.orders where status = 'DELIVERED' and post_launch and (cast($city as varchar) is null or city = $city)
group by city order by net_gmv desc;

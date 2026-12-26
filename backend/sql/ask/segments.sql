-- Night and day order metrics since launch (delivered orders; GMV before discounts).
select case when is_night then 'night' else 'day' end as segment, count(*) as delivered_orders,
       sum(gmv) / count(*) as average_order_value,
       100.0 * count(*) filter (where delivered_minutes <= promised_minutes) / count(*) as on_time_pct,
       100.0 * sum(refund_amount) / sum(gmv) as refund_rate_pct,
       sum(gmv) - sum(refund_amount) as net_gmv
from mart.orders where status = 'DELIVERED' and post_launch and (cast($city as varchar) is null or city = $city)
group by 1 order by 1 desc;

-- 5. What is the **on-time %** (delivered within the promised minutes) for night and for day orders since launch?
select case when m.is_night then 'night' else 'day' end as segment,
       count(*) filter (where m.delivered_minutes <= m.promised_minutes) as on_time_orders,
       count(*) as delivered_orders,
       100.0 * count(*) filter (where m.delivered_minutes <= m.promised_minutes) / count(*) as on_time_pct
from mart.orders m
where m.status = 'DELIVERED' and m.post_launch
group by 1 order by 1 desc;

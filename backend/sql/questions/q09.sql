-- 9. What is the **refund rate** (refunded GMV as % of GMV) for night and for day orders since launch?
-- Each refund counts in the segment of its ORIGINAL order, not of the refund timestamp.
with g as (
    select case when m.is_night then 'night' else 'day' end as segment, sum(m.gmv) as delivered_gmv
    from mart.orders m where m.status = 'DELIVERED' and m.post_launch group by 1
), r as (
    select case when m.is_night then 'night' else 'day' end as segment, sum(m.refund_amount) as refunded_gmv
    from clean.refunds m where m.post_launch group by 1
)
select segment, coalesce(refunded_gmv, 0) as refunded_gmv, delivered_gmv,
       100.0 * coalesce(refunded_gmv, 0) / delivered_gmv as refund_rate_pct
from g left join r using (segment)
order by segment desc;

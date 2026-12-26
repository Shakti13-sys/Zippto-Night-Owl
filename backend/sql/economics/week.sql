-- Week by segment, all 16 weeks (launch is week 9).
with o as (
    select week_number, segment, count(*) as delivered_orders, sum(gmv) as gmv, sum(discount) as discount,
           sum(goods_margin) as goods_margin, sum(delivery_fee) as delivery_fee, sum(rider_cost) as rider_cost,
           sum(packaging_cost) as packaging_cost, sum(unit_cm) as cm_before_store_cost, sum(refund_amount) as refunds
    from order_economics 
    group by 1, 2
), s as (
    select date_diff('day', date '2026-08-03', night_date) // 7 + 1 as week_number, 'night' as segment, sum(cast(store_cost as decimal(12,2))) as night_store_cost
    from mart.store_night group by 1, 2
), j as (
    select o.*, coalesce(s.night_store_cost, 0) as night_store_cost
    from o left join s using (week_number, segment)
)
select *, cm_before_store_cost - night_store_cost as contribution_margin,
       (cm_before_store_cost - night_store_cost) / delivered_orders as cm_per_order,
       cm_before_store_cost - night_store_cost - refunds as refund_adjusted_cm,
       (cm_before_store_cost - night_store_cost - refunds) / delivered_orders as refund_adjusted_cm_per_order
from j
order by week_number, segment desc;

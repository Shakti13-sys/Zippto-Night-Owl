-- 6. What is the **contribution margin per order** for night and for day orders since launch (net revenue after discounts, minus rider cost, packaging and night store cost, including store-nights with no orders)?
-- Primary formula (decision A1): refunds are not deducted.
with o as (
    select case when m.is_night then 'night' else 'day' end as segment, count(*) as delivered_orders,
           sum(cast(c.gross_margin_on_goods as decimal(6,4)) * (m.gmv - m.discount) + m.delivery_fee) as goods_margin_plus_delivery_fee,
           sum(m.rider_cost) as rider_cost, sum(m.packaging_cost) as packaging_cost
    from mart.orders m cross join clean.cost_sheet c
    where m.status = 'DELIVERED' and m.post_launch
    group by 1
), s as (  -- every eligible store-night, whether or not it had orders
    select 'night' as segment, sum(cast(store_cost as decimal(12,2))) as night_store_cost
    from mart.store_night
)
select segment, delivered_orders, goods_margin_plus_delivery_fee, rider_cost, packaging_cost,
       coalesce(night_store_cost, 0) as night_store_cost,
       goods_margin_plus_delivery_fee - rider_cost - packaging_cost - coalesce(night_store_cost, 0) as contribution_margin,
       (goods_margin_plus_delivery_fee - rider_cost - packaging_cost - coalesce(night_store_cost, 0)) / delivered_orders as cm_per_order
from o left join s using (segment)
order by segment desc;

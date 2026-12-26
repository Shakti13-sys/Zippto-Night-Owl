-- One row per eligible store-night: the full allocation, including any night with no orders.
with o as (
    select store_id, order_date_ist as night_date, sum(unit_cm) as cm_before_store_cost, sum(refund_amount) as refunds
    from order_economics where post_launch and segment = 'night' group by 1, 2
)
select s.store_id, s.city, s.night_date, s.placed_orders, s.delivered_orders, s.store_cost,
       s.cost_per_delivered_order, s.unallocated_cost,
       coalesce(o.cm_before_store_cost, 0) as cm_before_store_cost,
       coalesce(o.cm_before_store_cost, 0) - s.store_cost as contribution_margin,
       coalesce(o.cm_before_store_cost, 0) - s.store_cost - coalesce(o.refunds, 0) as refund_adjusted_cm
from mart.store_night s left join o using (store_id, night_date)
order by s.store_id, s.night_date;

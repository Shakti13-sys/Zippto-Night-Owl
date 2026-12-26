-- Hour of day since launch. Hours with no orders have no row.
with a as (
    select hour, segment, count(*) as delivered_orders, sum(unit_cm) as cm_before_store_cost,
           sum(allocated_store_cost) as allocated_store_cost, sum(refund_amount) as refunds
    from order_allocation where post_launch
    group by hour, segment
)
select *, cm_before_store_cost / delivered_orders as cm_per_order_before_store_cost,
       allocated_store_cost / delivered_orders as store_cost_per_order,
       (cm_before_store_cost - allocated_store_cost) / delivered_orders as cm_per_order,
       (cm_before_store_cost - allocated_store_cost - refunds) / delivered_orders as refund_adjusted_cm_per_order
from a order by hour;

-- Order-level contribution margin (delivered orders only). Primary metric: unit_cm.
-- unit_cm_refund_adjusted is the separate A1 sensitivity: the full refunded amount is deducted.
create or replace temp view order_economics as
select m.order_id, m.city, m.store_id, m.order_date_ist, m.week_number, m.order_hour_ist as hour,
       case when m.is_night then 'night' else 'day' end as segment, m.post_launch,
       m.gmv, m.discount, m.delivery_fee, m.rider_cost, m.packaging_cost, m.refund_amount,
       cast(c.gross_margin_on_goods as decimal(6,4)) * (m.gmv - m.discount) as goods_margin,
       cast(c.gross_margin_on_goods as decimal(6,4)) * (m.gmv - m.discount)
           + m.delivery_fee - m.rider_cost - m.packaging_cost as unit_cm,
       cast(c.gross_margin_on_goods as decimal(6,4)) * (m.gmv - m.discount)
           + m.delivery_fee - m.rider_cost - m.packaging_cost - m.refund_amount as unit_cm_refund_adjusted
from mart.orders m cross join clean.cost_sheet c
where m.status = 'DELIVERED';

-- Store cost allocation: each store-night's cost is split equally over its delivered night orders.
create or replace temp view order_allocation as
select e.*, coalesce(s.cost_per_delivered_order, 0) as allocated_store_cost
from order_economics e
left join mart.store_night s
  on e.segment = 'night' and e.post_launch and s.store_id = e.store_id and s.night_date = e.order_date_ist;

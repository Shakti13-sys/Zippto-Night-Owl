-- 12. Experiment: how many **night orders per assigned user** did the free-delivery group and the control group place since launch, and what is the % lift?
-- Denominator: every assigned user, including those with no orders.
with night as (
    select customer_id, count(*) as night_orders
    from mart.orders
    where status = 'DELIVERED' and post_launch and is_night
    group by customer_id
), arm as (
    select u.experiment_group, count(*) as assigned_users,
           count(n.customer_id) as users_with_a_night_order,
           coalesce(sum(n.night_orders), 0) as night_orders
    from mart.experiment_user u left join night n using (customer_id)
    group by u.experiment_group
)
select experiment_group, assigned_users, users_with_a_night_order, night_orders,
       night_orders * 1.0 / assigned_users as night_orders_per_assigned_user,
       100.0 * ((night_orders * 1.0 / assigned_users)
                / max(night_orders * 1.0 / assigned_users) filter (where experiment_group = 'control') over () - 1)
           as lift_vs_control_pct
from arm
order by experiment_group desc;

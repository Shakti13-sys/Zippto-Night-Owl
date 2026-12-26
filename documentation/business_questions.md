# Zippto Night Owl: the 12 business questions

Question wording is copied from `questions.md`. The SQL below is the file the runner executes against `data/warehouse.duckdb`. Money is shown to 2 decimals.

## Q1

How many **delivered orders** are there after cleaning (all 16 weeks)?

**Answer:** 316,981 delivered orders across 16 weeks.

| delivered orders |
|---|
| 316,981 |

**Caveats:** Includes orders later refunded, fully or partly (A2). Cancelled and test orders are excluded.

```sql
select count(*) as delivered_orders
from mart.orders
where status = 'DELIVERED';
```

## Q2

What is the **net GMV** (GMV minus refunds) by city since launch? Rank the cities.

**Answer:** 1. Bengaluru, 2. Mumbai, 3. Gurugram, 4. Hyderabad. Bengaluru leads with ₹32,123,772.

| rank | city | delivered gmv | refunded gmv | net gmv |
|---|---|---|---|---|
| 1 | Bengaluru | ₹32,768,928.70 | ₹645,156.96 | ₹32,123,771.74 |
| 2 | Mumbai | ₹29,750,190.00 | ₹586,162.51 | ₹29,164,027.49 |
| 3 | Gurugram | ₹17,351,666.92 | ₹334,294.26 | ₹17,017,372.66 |
| 4 | Hyderabad | ₹17,133,019.82 | ₹317,167.30 | ₹16,815,852.52 |

**Caveats:** GMV is before discounts. Refunds follow the original order's date, not the refund's. City size is not adjusted for.

```sql
-- Refunds carry the original order's city and date, so filtering on post_launch keeps each with its order.
with gmv as (
    select city, sum(gmv) as delivered_gmv
    from mart.orders where status = 'DELIVERED' and post_launch group by city
), ref as (
    select city, sum(refund_amount) as refunded_gmv
    from clean.refunds where post_launch group by city
)
select rank() over (order by delivered_gmv - coalesce(refunded_gmv, 0) desc) as rank,
       city, delivered_gmv, coalesce(refunded_gmv, 0) as refunded_gmv,
       delivered_gmv - coalesce(refunded_gmv, 0) as net_gmv
from gmv left join ref using (city)
order by rank;
```

## Q3

What **share of orders** since launch are night orders (%)?

**Answer:** 16.89% of delivered orders since launch are night orders.

| night delivered orders | all delivered orders | night share pct |
|---|---|---|
| 29,343 | 173,726 | 16.89% |

**Caveats:** Delivered-order basis (A4). Day includes all 28 stores; night only the 16 night-enabled ones.

```sql
select count(*) filter (where is_night) as night_delivered_orders,
       count(*) as all_delivered_orders,
       100.0 * count(*) filter (where is_night) / count(*) as night_share_pct
from mart.orders
where status = 'DELIVERED' and post_launch;
```

## Q4

What is the **average order value** (GMV) of night orders and of day orders since launch?

**Answer:** Night baskets average ₹475.08 against ₹575.30 by day.

| segment | delivered orders | gmv | average order value |
|---|---|---|---|
| night | 29,343 | ₹13,940,154.26 | ₹475.08 |
| day | 144,383 | ₹83,063,651.18 | ₹575.30 |

**Caveats:** Pre-discount, pre-refund GMV, as the question specifies. Descriptive: night and day shoppers and baskets may differ.

```sql
-- GMV before discounts and refunds.
select case when m.is_night then 'night' else 'day' end as segment, count(*) as delivered_orders, sum(m.gmv) as gmv,
       sum(m.gmv) / count(*) as average_order_value
from mart.orders m
where m.status = 'DELIVERED' and m.post_launch
group by 1 order by 1 desc;
```

## Q5

What is the **on-time %** (delivered within the promised minutes) for night and for day orders since launch?

**Answer:** Night 80.31% on time, day 66.58%.

| segment | on time orders | delivered orders | on time pct |
|---|---|---|---|
| night | 23,566 | 29,343 | 80.31% |
| day | 96,136 | 144,383 | 66.58% |

**Caveats:** Night is promised 15 minutes and day 10, so this does not show that night delivery is faster.

```sql
select case when m.is_night then 'night' else 'day' end as segment,
       count(*) filter (where m.delivered_minutes <= m.promised_minutes) as on_time_orders,
       count(*) as delivered_orders,
       100.0 * count(*) filter (where m.delivered_minutes <= m.promised_minutes) / count(*) as on_time_pct
from mart.orders m
where m.status = 'DELIVERED' and m.post_launch
group by 1 order by 1 desc;
```

## Q6

What is the **contribution margin per order** for night and for day orders since launch (net revenue after discounts, minus rider cost, packaging and night store cost, including store-nights with no orders)?

**Answer:** Night −₹21.52 per order, day ₹97.17.

| segment | delivered orders | goods margin plus delivery fee | rider cost | packaging cost | night store cost | contribution margin | cm per order |
|---|---|---|---|---|---|---|---|
| night | 29,343 | ₹3,336,581.57 | ₹1,701,894.00 | ₹205,401.00 | ₹2,060,800.00 | −₹631,513.43 | −₹21.52 |
| day | 144,383 | ₹20,067,264.76 | ₹5,026,270.00 | ₹1,010,681.00 | ₹0.00 | ₹14,030,313.76 | ₹97.17 |

**Caveats:** Primary formula; with refunds deducted the figures are −₹34.44 and ₹86.76. Day bears no fixed store cost. Night fees reflect the experiment mix.

```sql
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
```

## Q7

Which **city** has the most negative contribution margin per night order?

**Answer:** Hyderabad, at −₹52.14 per night order. All four cities are negative.

| rank most negative first | city | night orders | cm before store cost | night store cost | contribution margin | cm per night order |
|---|---|---|---|---|---|---|
| 1 | Hyderabad | 5,061 | ₹251,303.83 | ₹515,200.00 | −₹263,896.17 | −₹52.14 |
| 2 | Gurugram | 5,239 | ₹249,820.05 | ₹515,200.00 | −₹265,379.95 | −₹50.65 |
| 3 | Mumbai | 8,973 | ₹430,778.42 | ₹515,200.00 | −₹84,421.58 | −₹9.41 |
| 4 | Bengaluru | 10,070 | ₹497,384.28 | ₹515,200.00 | −₹17,815.72 | −₹1.77 |

**Caveats:** Gurugram is only ₹1.49 better, so the order of these two could easily change.

```sql
with o as (
    select m.city, count(*) as night_orders,
           sum(cast(c.gross_margin_on_goods as decimal(6,4)) * (m.gmv - m.discount) + m.delivery_fee - m.rider_cost - m.packaging_cost) as cm_before_store_cost
    from mart.orders m cross join clean.cost_sheet c
    where m.status = 'DELIVERED' and m.post_launch and m.is_night
    group by m.city
), s as (
    select city, sum(cast(store_cost as decimal(12,2))) as night_store_cost
    from mart.store_night group by city
)
select rank() over (order by (cm_before_store_cost - night_store_cost) / night_orders) as rank_most_negative_first,
       city, night_orders, cm_before_store_cost, night_store_cost,
       cm_before_store_cost - night_store_cost as contribution_margin,
       (cm_before_store_cost - night_store_cost) / night_orders as cm_per_night_order
from o join s using (city)
order by rank_most_negative_first;
```

## Q8

What is the **night repeat rate**: of customers with at least one night order since launch, what % placed 2 or more?

**Answer:** 85.72% of night customers placed two or more night orders.

| repeat customers | night customers | night repeat rate pct |
|---|---|---|
| 7,687 | 8,968 | 85.72% |

**Caveats:** Delivered orders (A7). Customers who started late had less time to repeat, and the figure blends both arms. It does not show that night delivery created the habit.

```sql
with per_customer as (
    select customer_id, count(*) as night_orders
    from mart.orders
    where status = 'DELIVERED' and post_launch and is_night
    group by customer_id
)
select count(*) filter (where night_orders >= 2) as repeat_customers,
       count(*) as night_customers,
       100.0 * count(*) filter (where night_orders >= 2) / count(*) as night_repeat_rate_pct
from per_customer;
```

## Q9

What is the **refund rate** (refunded GMV as % of GMV) for night and for day orders since launch?

**Answer:** Night 2.72%, day 1.81% of GMV.

| segment | refunded gmv | delivered gmv | refund rate pct |
|---|---|---|---|
| night | ₹378,998.28 | ₹13,940,154.26 | 2.72% |
| day | ₹1,503,782.75 | ₹83,063,651.18 | 1.81% |

**Caveats:** Value-based, not a share of orders. Each refund counts in its original order's segment. The data gives no refund reason.

```sql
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
```

## Q10

How many **duplicate order rows** did you remove?

**Answer:** 3,702 duplicate rows were removed.

| raw rows | unique order ids | duplicate rows removed |
|---|---|---|
| 340,249 | 336,547 | 3,702 |

**Caveats:** Deduplication runs before test removal (A5). Comprises 1,133 exact copies and 2,569 that differ only in representation.

```sql
-- Deduplication runs before test-order removal (decision A5).
select count(*) as raw_rows,
       count(distinct order_id) as unique_order_ids,
       count(*) - count(distinct order_id) as duplicate_rows_removed
from raw.orders;
```

## Q11

How many **raw rows** have timestamps stamped in UTC?

**Answer:** 102,224 raw rows are stamped in UTC.

| utc stamped rows | raw rows |
|---|---|
| 102,224 | 340,249 |

**Caveats:** Raw rows (A6), so duplicates, test and refund rows are included. These are the `legacy_pos` rows.

```sql
-- Raw rows, before any cleaning (decision A6).
select count(*) filter (where created_at like '%Z') as utc_stamped_rows,
       count(*) as raw_rows
from raw.orders;
```

## Q12

Experiment: how many **night orders per assigned user** did the free-delivery group and the control group place since launch, and what is the % lift?

**Answer:** Free delivery 0.7467, control 0.6501 night orders per assigned user: a 14.85% lift.

| experiment group | assigned users | users with a night order | night orders | night orders per assigned user | lift vs control pct |
|---|---|---|---|---|---|
| free_delivery | 21,098 | 4,542 | 15,754 | 0.7467 | 14.85% |
| control | 20,902 | 4,426 | 13,589 | 0.6501 | 0.00% |

**Caveats:** All assigned users count, including those with no orders. This is a point estimate; the experiment analysis gives its interval and significance. More orders does not imply more margin.

```sql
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
```

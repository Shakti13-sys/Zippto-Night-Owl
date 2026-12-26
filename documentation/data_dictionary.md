# Data dictionary

DuckDB warehouse `data/warehouse.duckdb`. Raw source files are described in `dataset_audit.md`.

## `audit.cleaning_log`

Impact of each rule.

| Column | Type | Meaning |
|---|---|---|
| rule_id | VARCHAR |  |
| rule | VARCHAR |  |
| action | VARCHAR |  |
| rows_affected | BIGINT |  |
| rows_removed | BIGINT |  |
| order_rows_after | BIGINT |  |

## `audit.manifest`

Source file hashes.

| Column | Type | Meaning |
|---|---|---|
| file | VARCHAR |  |
| sha256 | VARCHAR |  |

## `audit.rejects`

Removed raw rows with reason.

| Column | Type | Meaning |
|---|---|---|
| raw_row_number | BIGINT |  |
| reason_code | VARCHAR |  |
| reason | VARCHAR |  |
| kept_raw_row_number | BIGINT |  |
| order_id | VARCHAR | Order key; refunds add -R |
| customer_id | VARCHAR |  |
| store_id | VARCHAR |  |
| rider_id | VARCHAR |  |
| city | VARCHAR | Canonical city |
| created_at | VARCHAR |  |
| source_system | VARCHAR | app (IST) or legacy_pos (UTC) |
| status | VARCHAR | DELIVERED, CANCELLED or REFUNDED |
| gmv | DECIMAL(12,2) | Rupees, before discount |
| discount | DECIMAL(12,2) | Rupees |
| delivery_fee | DECIMAL(12,2) | Rupees charged |
| promo_code | VARCHAR |  |
| promised_minutes | VARCHAR | Delivery promise |
| delivered_minutes | VARCHAR | Actual; blank unless delivered |
| is_test | VARCHAR |  |

## `audit.validation`

Build-time checks.

| Column | Type | Meaning |
|---|---|---|
| check_name | VARCHAR |  |
| passed | BOOLEAN |  |

## `clean.cost_sheet`

Typed or source copy of the matching input file.

| Column | Type | Meaning |
|---|---|---|
| gross_margin_on_goods | DOUBLE |  |
| packaging_cost_per_order | DOUBLE |  |
| night_store_cost_per_store_per_night_inr | DOUBLE |  |

## `clean.customers`

Typed or source copy of the matching input file.

| Column | Type | Meaning |
|---|---|---|
| customer_id | VARCHAR |  |
| city | VARCHAR | Canonical city |
| signup_date | DATE |  |

## `clean.experiment_assignment`

Typed or source copy of the matching input file.

| Column | Type | Meaning |
|---|---|---|
| customer_id | VARCHAR |  |
| experiment_group | VARCHAR | free_delivery or control |
| assigned_at | DATE |  |

## `clean.orders`

One row per real order (delivered or cancelled).

| Column | Type | Meaning |
|---|---|---|
| raw_row_number | BIGINT |  |
| order_id | VARCHAR | Order key; refunds add -R |
| customer_id | VARCHAR |  |
| store_id | VARCHAR |  |
| rider_id | VARCHAR |  |
| city | VARCHAR | Canonical city |
| source_system | VARCHAR | app (IST) or legacy_pos (UTC) |
| status | VARCHAR | DELIVERED, CANCELLED or REFUNDED |
| gmv | DECIMAL(12,2) | Rupees, before discount |
| discount | DECIMAL(12,2) | Rupees |
| delivery_fee | DECIMAL(12,2) | Rupees charged |
| promo_code | VARCHAR |  |
| promised_minutes | BIGINT | Delivery promise |
| delivered_minutes | DOUBLE | Actual; blank unless delivered |
| is_test | BOOLEAN |  |
| created_at_raw | VARCHAR |  |
| created_at_ist | TIMESTAMP | Order time in IST |
| city_raw | VARCHAR | City as supplied |
| source_systems_seen | VARCHAR | Sources among the copies |
| raw_copies | BIGINT | Raw rows with this order_id |
| order_date_ist | DATE |  |
| order_hour_ist | INTEGER |  |
| is_night | BOOLEAN | 00:00 to before 04:00 IST |
| post_launch | BOOLEAN | On or after 28 Sep 2026 |
| week_number | BIGINT | Week 1 starts 3 Aug; launch is week 9 |

## `clean.refunds`

One row per refunded order, with the original order's segment.

| Column | Type | Meaning |
|---|---|---|
| refund_order_id | VARCHAR |  |
| order_id | VARCHAR | Order key; refunds add -R |
| raw_row_number | BIGINT |  |
| refund_amount | DECIMAL(12,2) | Positive rupees refunded |
| refunded_at_ist | TIMESTAMP |  |
| refund_source_system | VARCHAR |  |
| order_created_at_ist | TIMESTAMP |  |
| order_date_ist | DATE |  |
| order_hour_ist | INTEGER |  |
| is_night | BOOLEAN | 00:00 to before 04:00 IST |
| post_launch | BOOLEAN | On or after 28 Sep 2026 |
| week_number | BIGINT | Week 1 starts 3 Aug; launch is week 9 |
| city | VARCHAR | Canonical city |
| store_id | VARCHAR |  |
| customer_id | VARCHAR |  |
| exceeds_net_of_discount | BOOLEAN |  |
| is_full_refund | BOOLEAN |  |

## `clean.rider_cost_by_hour`

Typed or source copy of the matching input file.

| Column | Type | Meaning |
|---|---|---|
| hour | BIGINT |  |
| rider_cost_per_order | DOUBLE |  |

## `clean.riders`

Typed or source copy of the matching input file.

| Column | Type | Meaning |
|---|---|---|
| rider_id | VARCHAR |  |
| city | VARCHAR | Canonical city |

## `clean.stores`

Typed or source copy of the matching input file.

| Column | Type | Meaning |
|---|---|---|
| store_id | VARCHAR |  |
| city | VARCHAR | Canonical city |
| night_enabled | BOOLEAN | Store open at night |

## `mart.experiment_user`

Every assigned user.

| Column | Type | Meaning |
|---|---|---|
| customer_id | VARCHAR |  |
| experiment_group | VARCHAR | free_delivery or control |
| assigned_at | DATE |  |
| home_city | VARCHAR |  |
| signup_date | DATE |  |

## `mart.orders`

Orders with refund, arm and unit cost inputs.

| Column | Type | Meaning |
|---|---|---|
| raw_row_number | BIGINT |  |
| order_id | VARCHAR | Order key; refunds add -R |
| customer_id | VARCHAR |  |
| store_id | VARCHAR |  |
| rider_id | VARCHAR |  |
| city | VARCHAR | Canonical city |
| source_system | VARCHAR | app (IST) or legacy_pos (UTC) |
| status | VARCHAR | DELIVERED, CANCELLED or REFUNDED |
| gmv | DECIMAL(12,2) | Rupees, before discount |
| discount | DECIMAL(12,2) | Rupees |
| delivery_fee | DECIMAL(12,2) | Rupees charged |
| promo_code | VARCHAR |  |
| promised_minutes | BIGINT | Delivery promise |
| delivered_minutes | DOUBLE | Actual; blank unless delivered |
| is_test | BOOLEAN |  |
| created_at_raw | VARCHAR |  |
| created_at_ist | TIMESTAMP | Order time in IST |
| city_raw | VARCHAR | City as supplied |
| source_systems_seen | VARCHAR | Sources among the copies |
| raw_copies | BIGINT | Raw rows with this order_id |
| order_date_ist | DATE |  |
| order_hour_ist | INTEGER |  |
| is_night | BOOLEAN | 00:00 to before 04:00 IST |
| post_launch | BOOLEAN | On or after 28 Sep 2026 |
| week_number | BIGINT | Week 1 starts 3 Aug; launch is week 9 |
| is_delivered | BOOLEAN |  |
| refund_amount | DECIMAL(12,2) | Positive rupees refunded |
| is_refunded | BOOLEAN |  |
| night_enabled | BOOLEAN | Store open at night |
| experiment_group | VARCHAR | free_delivery or control |
| rider_cost | DECIMAL(12,2) | By IST hour; 0 unless delivered |
| packaging_cost | DECIMAL(12,2) | 7 if delivered, else 0 |

## `mart.store_night`

Every eligible store-night.

| Column | Type | Meaning |
|---|---|---|
| store_id | VARCHAR |  |
| city | VARCHAR | Canonical city |
| night_date | DATE |  |
| placed_orders | BIGINT |  |
| delivered_orders | BIGINT |  |
| store_cost | DOUBLE | 2,300 per store-night |
| cost_per_delivered_order | DOUBLE |  |
| unallocated_cost | DOUBLE | Store cost of a night with no delivered order |

## `raw.cost_rider_by_hour`

Typed or source copy of the matching input file.

| Column | Type | Meaning |
|---|---|---|
| hour | VARCHAR |  |
| rider_cost_per_order | VARCHAR |  |

## `raw.cost_sheet`

Typed or source copy of the matching input file.

| Column | Type | Meaning |
|---|---|---|
| gross_margin_on_goods | VARCHAR |  |
| packaging_cost_per_order | VARCHAR |  |
| night_store_cost_per_store_per_night_inr | VARCHAR |  |
| notes | VARCHAR |  |

## `raw.customers`

Typed or source copy of the matching input file.

| Column | Type | Meaning |
|---|---|---|
| customer_id | VARCHAR |  |
| city | VARCHAR | Canonical city |
| signup_date | VARCHAR |  |

## `raw.experiment_assignment`

Typed or source copy of the matching input file.

| Column | Type | Meaning |
|---|---|---|
| customer_id | VARCHAR |  |
| experiment_group | VARCHAR | free_delivery or control |
| assigned_at | VARCHAR |  |

## `raw.orders`

Source orders as text, plus raw_row_number.

| Column | Type | Meaning |
|---|---|---|
| raw_row_number | BIGINT |  |
| order_id | VARCHAR | Order key; refunds add -R |
| customer_id | VARCHAR |  |
| store_id | VARCHAR |  |
| rider_id | VARCHAR |  |
| city | VARCHAR | Canonical city |
| created_at | VARCHAR |  |
| source_system | VARCHAR | app (IST) or legacy_pos (UTC) |
| status | VARCHAR | DELIVERED, CANCELLED or REFUNDED |
| gmv | VARCHAR | Rupees, before discount |
| discount | VARCHAR | Rupees |
| delivery_fee | VARCHAR | Rupees charged |
| promo_code | VARCHAR |  |
| promised_minutes | VARCHAR | Delivery promise |
| delivered_minutes | VARCHAR | Actual; blank unless delivered |
| is_test | VARCHAR |  |

## `raw.riders`

Typed or source copy of the matching input file.

| Column | Type | Meaning |
|---|---|---|
| rider_id | VARCHAR |  |
| city | VARCHAR | Canonical city |

## `raw.stores`

Typed or source copy of the matching input file.

| Column | Type | Meaning |
|---|---|---|
| store_id | VARCHAR |  |
| city | VARCHAR | Canonical city |
| night_enabled | VARCHAR | Store open at night |

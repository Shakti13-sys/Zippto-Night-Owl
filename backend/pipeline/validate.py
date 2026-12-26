"""Post-build assertions, run in SQL against the database that is about to be published."""
from . import config

CHECKS = {
    "raw rows = clean orders + refunds + rejects":
        "select (select count(*) from raw.orders) = (select count(*) from clean.orders)"
        " + (select count(*) from clean.refunds) + (select count(*) from audit.rejects)",
    "every raw row lands in exactly one place":
        "with u as (select raw_row_number n from clean.orders union all select raw_row_number from clean.refunds"
        " union all select raw_row_number from audit.rejects) select count(*) = count(distinct n)"
        " and count(*) = (select count(*) from raw.orders) and min(n) = 1 and max(n) = count(*) from u",
    "order_id unique in clean.orders": "select count(*) = count(distinct order_id) from clean.orders",
    "no test orders remain": f"select count(*) = 0 from clean.orders where is_test or customer_id = '{config.TEST_CUSTOMER}'",
    "four canonical cities": "select count(distinct city) = 4 from clean.orders",
    "IST timestamps inside data window":
        f"select min(order_date_ist) >= date '{config.DATA_START}' and max(order_date_ist) <= date '{config.DATA_END}' from clean.orders",
    "night flag matches IST hour":
        "select count(*) = 0 from clean.orders where is_night <> (hour(created_at_ist) < 4)",
    "every refund matches a delivered order":
        "select count(*) = 0 from clean.refunds r left join clean.orders o using (order_id)"
        " where o.order_id is null or o.status <> 'DELIVERED'",
    "refund time fields copied from original order":
        "select count(*) = 0 from clean.refunds r join clean.orders o using (order_id) where r.is_night <> o.is_night"
        " or r.post_launch <> o.post_launch or r.week_number <> o.week_number or r.order_date_ist <> o.order_date_ist"
        " or r.city <> o.city",
    "refund amounts reconcile to raw":
        "select (select sum(refund_amount) from clean.refunds) = (select -sum(cast(gmv as decimal(12,2))) from raw.orders"
        " where raw_row_number in (select raw_row_number from clean.refunds))",
    "mart.orders has the same rows as clean.orders":
        "select (select count(*) from mart.orders) = (select count(*) from clean.orders)",
    "refunds attached once in mart.orders":
        "select (select sum(refund_amount) from mart.orders) = (select sum(refund_amount) from clean.refunds)",
    "non-delivered orders carry no unit cost":
        "select count(*) = 0 from mart.orders where not is_delivered and (rider_cost <> 0 or packaging_cost <> 0)",
    "store_night is a complete calendar":
        "select count(*) = (select count(*) from clean.stores where night_enabled)"
        f" * {(config.DATA_END - config.LAUNCH.date()).days + 1} and count(*) = count(distinct (store_id, night_date))"
        " from mart.store_night",
    "store_night orders reconcile":
        "select (select sum(delivered_orders) from mart.store_night) ="
        " (select count(*) from mart.orders where is_delivered and is_night and post_launch)",
    "experiment spine has every assigned user":
        "select (select count(*) from mart.experiment_user) = (select count(*) from raw.experiment_assignment)",
}


def run_checks(con):
    return [(name, bool(con.execute(sql).fetchall()[0][0])) for name, sql in CHECKS.items()]

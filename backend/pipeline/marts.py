"""Analytics layer: joins and cost inputs only. No margins or business metrics are computed here."""
import pandas as pd

from . import config
from .errors import require


def reference_tables(raw):
    stores, riders, cust = raw["stores"].copy(), raw["riders"].copy(), raw["customers"].copy()
    exp, rates = raw["experiment_assignment"].copy(), raw["cost_rider_by_hour"].copy()
    require(stores.night_enabled.isin(["True", "False"]).all(), "Bad night_enabled")
    stores["night_enabled"] = stores.night_enabled == "True"
    for name, df, key in [("stores", stores, "store_id"), ("riders", riders, "rider_id"),
                          ("customers", cust, "customer_id"), ("experiment", exp, "customer_id")]:
        require(not df[key].duplicated().any(), f"Duplicate key in {name}")
    require(set(exp.customer_id) == set(cust.customer_id), "Assignment and customers differ")
    require(exp.experiment_group.isin(config.ARMS).all(), "Unknown experiment group")
    cust["signup_date"] = pd.to_datetime(cust.signup_date, format="%Y-%m-%d").dt.date
    exp["assigned_at"] = pd.to_datetime(exp.assigned_at, format="%Y-%m-%d").dt.date
    rates["hour"] = rates.hour.astype(int)
    rates["rider_cost_per_order"] = rates.rider_cost_per_order.astype(float)
    require(sorted(rates.hour) == list(range(24)), "Rider cost table must cover hours 0-23 once")
    sheet = raw["cost_sheet"]
    costs = {k: float(sheet[k]) for k in
             ["gross_margin_on_goods", "packaging_cost_per_order", "night_store_cost_per_store_per_night_inr"]}
    return {"stores": stores, "riders": riders, "customers": cust, "experiment": exp, "rates": rates, "costs": costs}


def check_references(orders, ref):
    for key, table in [("store_id", ref["stores"]), ("rider_id", ref["riders"]), ("customer_id", ref["customers"])]:
        require(orders[key].isin(table[key]).all(), f"Orphan {key}")
    for key, table in [("store_id", ref["stores"]), ("rider_id", ref["riders"]), ("customer_id", ref["customers"])]:
        mapped = orders[key].map(table.set_index(key).city)
        require((mapped == orders.city).all(), f"Order city differs from {key} city")


def enrich_orders(orders, refunds, ref):
    """One row per clean order. Cancelled orders carry zero rider and packaging cost (decision A3)."""
    delivered = orders.status == "DELIVERED"
    rate = orders.order_hour_ist.map(ref["rates"].set_index("hour").rider_cost_per_order)
    out = orders.assign(
        is_delivered=delivered,
        refund_amount=orders.order_id.map(refunds.set_index("order_id").refund_amount).fillna(0.0),
        is_refunded=orders.order_id.isin(refunds.order_id),
        night_enabled=orders.store_id.map(ref["stores"].set_index("store_id").night_enabled),
        experiment_group=orders.customer_id.map(ref["experiment"].set_index("customer_id").experiment_group),
        rider_cost=rate.where(delivered, 0.0),
        packaging_cost=delivered.map({True: ref["costs"]["packaging_cost_per_order"], False: 0.0}),
    )
    bad = out.is_night & out.post_launch & ~out.night_enabled
    require(not bad.any(), "Post-launch night order at a store that is not night-enabled")
    require(not (out.is_night & ~out.post_launch).any(), "Night order before launch")
    return out


def build_store_night(orders, stores, first_night, last_night, cost_per_night):
    """Calendar first, then orders joined on, so empty store-nights keep their cost."""
    enabled = stores.loc[stores.night_enabled, ["store_id", "city"]]
    nights = pd.DataFrame({"night_date": pd.date_range(first_night, last_night, freq="D").date})
    grid = enabled.merge(nights, how="cross")
    night = orders[orders.is_night & orders.store_id.isin(enabled.store_id)]
    counts = (night.assign(d=night.status == "DELIVERED")
              .groupby(["store_id", "order_date_ist"])
              .agg(placed_orders=("d", "size"), delivered_orders=("d", "sum"))
              .reset_index().rename(columns={"order_date_ist": "night_date"}))
    out = grid.merge(counts, on=["store_id", "night_date"], how="left", validate="one_to_one")
    out[["placed_orders", "delivered_orders"]] = out[["placed_orders", "delivered_orders"]].fillna(0).astype(int)
    out["store_cost"] = float(cost_per_night)
    served = out.delivered_orders > 0
    out["cost_per_delivered_order"] = (out.store_cost / out.delivered_orders.where(served)).astype(float)
    out["unallocated_cost"] = out.store_cost.where(~served, 0.0)
    return out


def experiment_users(ref):
    """Every assigned user, including those who never ordered (intention-to-treat spine)."""
    cust = ref["customers"].rename(columns={"city": "home_city"})
    return ref["experiment"].merge(cust, on="customer_id", validate="one_to_one")

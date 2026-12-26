"""Independent recomputation from the raw ZIP with pandas only.

Deliberately imports nothing from backend.pipeline and reads no database, so it re-implements
cleaning, time conversion, refund linkage and costing on its own.
"""
import io
import json
import zipfile

import pandas as pd

LAUNCH = pd.Timestamp("2026-09-28")
CITY = {"bengaluru": "Bengaluru", "bangalore": "Bengaluru", "blr": "Bengaluru", "mumbai": "Mumbai",
        "bombay": "Mumbai", "gurugram": "Gurugram", "gurgaon": "Gurugram", "hyderabad": "Hyderabad", "hyd": "Hyderabad"}


def load(zip_path):
    z = zipfile.ZipFile(zip_path)
    read = lambda name: pd.read_csv(io.BytesIO(z.read(name)))
    raw = read("orders.csv")
    d = raw.drop_duplicates("order_id")
    d = d[~d.is_test].copy()
    utc = d.created_at.str.endswith("Z")
    ts = pd.to_datetime(d.created_at.str.replace("T", " ").str.rstrip("Z"))
    d["ts"] = ts + pd.to_timedelta(utc.astype(int) * 330, unit="min")
    d["city"] = d.city.str.strip().str.lower().map(CITY)
    d["night"] = d.ts.dt.hour < 4
    d["segment"] = d.night.map({True: "night", False: "day"})
    d["post"] = d.ts >= LAUNCH
    d["date"] = d.ts.dt.normalize()
    d["hour"] = d.ts.dt.hour
    d["week"] = (d.date - pd.Timestamp("2026-08-03")).dt.days // 7 + 1
    refunds = d[d.status == "REFUNDED"]
    amount = pd.Series(-refunds.gmv.values, index=refunds.order_id.str[:-2])
    placed = d[d.status != "REFUNDED"]
    o = d[d.status == "DELIVERED"].copy()
    o["refund"] = o.order_id.map(amount).fillna(0)
    costs = json.loads(z.read("cost_sheet.json"))
    o["rider"] = o.hour.map(read("cost_rider_by_hour.csv").set_index("hour").rider_cost_per_order)
    o["packaging"] = costs["packaging_cost_per_order"]
    o["goods"] = costs["gross_margin_on_goods"] * (o.gmv - o.discount)
    o["cm0"] = o.goods + o.delivery_fee - o.rider - o.packaging
    stores = read("stores.csv")
    enabled = stores[stores.night_enabled][["store_id", "city"]]
    grid = enabled.merge(pd.DataFrame({"date": pd.date_range(LAUNCH, o.date.max())}), how="cross")
    grid["cost"] = costs["night_store_cost_per_store_per_night_inr"]
    for column, frame in [("n", o), ("placed", placed)]:
        counts = frame[frame.post & frame.night].groupby(["store_id", "date"]).size().rename(column)
        grid = grid.join(counts, on=["store_id", "date"])
        grid[column] = grid[column].fillna(0)
    share = (grid.cost / grid.n.where(grid.n > 0)).rename("share")
    keys = pd.concat([grid[["store_id", "date"]], share], axis=1)
    o = o.merge(keys, on=["store_id", "date"], how="left")
    o["share"] = o.share.where(o.night & o.post, 0).fillna(0)
    grid["week"] = (grid.date - pd.Timestamp("2026-08-03")).dt.days // 7 + 1
    return raw, o, grid, read("experiment_assignment.csv")


def one_row(**values):
    return pd.DataFrame([values])


def answers(zip_path):
    """The twelve result tables, with every column and in the displayed row order."""
    raw, o, grid, exp = load(zip_path)
    p = o[o.post]
    night = p[p.night]
    segments = [("night", night), ("day", p[~p.night])]
    by_segment = lambda row: pd.DataFrame([{"segment": s, **row(s, g)} for s, g in segments])
    out = {"q01": one_row(delivered_orders=len(o))}

    t = p.groupby("city").agg(delivered_gmv=("gmv", "sum"), refunded_gmv=("refund", "sum")).reset_index()
    t["net_gmv"] = t.delivered_gmv - t.refunded_gmv
    t = t.sort_values("net_gmv", ascending=False)
    out["q02"] = t.assign(rank=range(1, len(t) + 1))
    out["q03"] = one_row(night_delivered_orders=len(night), all_delivered_orders=len(p),
                         night_share_pct=100 * len(night) / len(p))
    out["q04"] = by_segment(lambda s, g: {"delivered_orders": len(g), "gmv": g.gmv.sum(),
                                          "average_order_value": g.gmv.mean()})

    def on_time(s, g):
        n = int((g.delivered_minutes <= g.promised_minutes).sum())
        return {"on_time_orders": n, "delivered_orders": len(g), "on_time_pct": 100 * n / len(g)}
    out["q05"] = by_segment(on_time)

    def margin(s, g):
        income = g.goods.sum() + g.delivery_fee.sum()
        store = grid.cost.sum() if s == "night" else 0
        cm = income - g.rider.sum() - g.packaging.sum() - store
        return {"delivered_orders": len(g), "goods_margin_plus_delivery_fee": income, "rider_cost": g.rider.sum(),
                "packaging_cost": g.packaging.sum(), "night_store_cost": store, "contribution_margin": cm,
                "cm_per_order": cm / len(g)}
    out["q06"] = by_segment(margin)

    t = night.groupby("city").agg(night_orders=("cm0", "size"), cm_before_store_cost=("cm0", "sum"))
    t["night_store_cost"] = grid.groupby("city").cost.sum()
    t["contribution_margin"] = t.cm_before_store_cost - t.night_store_cost
    t["cm_per_night_order"] = t.contribution_margin / t.night_orders
    t = t.sort_values("cm_per_night_order").reset_index()
    out["q07"] = t.assign(rank_most_negative_first=range(1, len(t) + 1))

    n = night.groupby("customer_id").size()
    out["q08"] = one_row(repeat_customers=int((n >= 2).sum()), night_customers=len(n),
                         night_repeat_rate_pct=100 * (n >= 2).mean())
    out["q09"] = by_segment(lambda s, g: {"refunded_gmv": g.refund.sum(), "delivered_gmv": g.gmv.sum(),
                                          "refund_rate_pct": 100 * g.refund.sum() / g.gmv.sum()})
    unique = raw.order_id.nunique()
    out["q10"] = one_row(raw_rows=len(raw), unique_order_ids=unique, duplicate_rows_removed=len(raw) - unique)
    out["q11"] = one_row(utc_stamped_rows=int(raw.created_at.str.endswith("Z").sum()), raw_rows=len(raw))

    u = exp.assign(n=exp.customer_id.map(n).fillna(0))
    rows = []
    control = u[u.experiment_group == "control"].n.mean()
    for arm in ["free_delivery", "control"]:
        a = u[u.experiment_group == arm].n
        rows.append({"experiment_group": arm, "assigned_users": len(a), "users_with_a_night_order": int((a > 0).sum()),
                     "night_orders": a.sum(), "night_orders_per_assigned_user": a.mean(),
                     "lift_vs_control_pct": 100 * (a.mean() / control - 1)})
    out["q12"] = pd.DataFrame(rows)
    return out


def economics(zip_path):
    """The seven economics tables, with every column."""
    _, o, grid, _ = load(zip_path)
    out = {}
    for name, keys, frame, store_key in [
            ("segment", ["segment"], o[o.post], None), ("city", ["city", "segment"], o[o.post], "city"),
            ("week", ["week", "segment"], o, "week")]:
        t = frame.groupby(keys).agg(
            delivered_orders=("cm0", "size"), gmv=("gmv", "sum"), discount=("discount", "sum"),
            goods_margin=("goods", "sum"), delivery_fee=("delivery_fee", "sum"), rider_cost=("rider", "sum"),
            packaging_cost=("packaging", "sum"), cm_before_store_cost=("cm0", "sum"),
            refunds=("refund", "sum")).reset_index()
        if store_key:
            store = t[store_key].map(grid.groupby(store_key).cost.sum())
        else:
            store = grid.cost.sum()
        t["night_store_cost"] = (t.segment == "night") * store
        t["night_store_cost"] = t.night_store_cost.fillna(0)
        t["contribution_margin"] = t.cm_before_store_cost - t.night_store_cost
        t["cm_per_order"] = t.contribution_margin / t.delivered_orders
        t["refund_adjusted_cm"] = t.contribution_margin - t.refunds
        t["refund_adjusted_cm_per_order"] = t.refund_adjusted_cm / t.delivered_orders
        out[name] = t.rename(columns={"week": "week_number"})
    for name, keys in [("hour", ["hour"]), ("city_hour", ["city", "hour"])]:
        t = o[o.post].groupby(keys + ["segment"]).agg(
            delivered_orders=("cm0", "size"), cm_before_store_cost=("cm0", "sum"),
            allocated_store_cost=("share", "sum"), refunds=("refund", "sum")).reset_index()
        per = lambda v: v / t.delivered_orders
        t["cm_per_order_before_store_cost"] = per(t.cm_before_store_cost)
        t["store_cost_per_order"] = per(t.allocated_store_cost)
        t["cm_per_order"] = per(t.cm_before_store_cost - t.allocated_store_cost)
        t["refund_adjusted_cm_per_order"] = per(t.cm_before_store_cost - t.allocated_store_cost - t.refunds)
        out[name] = t

    night = o[o.post & o.night]
    sums = night.groupby(["store_id", "date"]).agg(cm=("cm0", "sum"), refund=("refund", "sum"))
    s = grid.join(sums, on=["store_id", "date"]).fillna({"cm": 0, "refund": 0})
    out["store_night"] = pd.DataFrame({
        "store_id": s.store_id, "city": s.city, "night_date": s.date, "placed_orders": s.placed,
        "delivered_orders": s.n, "store_cost": s.cost, "cost_per_delivered_order": s.cost / s.n.where(s.n > 0),
        "unallocated_cost": s.cost.where(s.n == 0, 0), "cm_before_store_cost": s.cm,
        "contribution_margin": s.cm - s.cost, "refund_adjusted_cm": s.cm - s.cost - s.refund,
    }).sort_values(["store_id", "night_date"])

    t = night.groupby("city").agg(avg_cm_before_store_cost=("cm0", "mean"), night_orders=("cm0", "size")).reset_index()
    cost, nights = grid.groupby("city").cost.max(), grid.groupby("city").size()
    t["cost_per_store_night"] = t.city.map(cost)
    t["breakeven_orders_per_store_night"] = t.cost_per_store_night / t.avg_cm_before_store_cost.where(
        t.avg_cm_before_store_cost > 0)
    t["actual_orders_per_store_night"] = t.night_orders / t.city.map(nights)
    out["breakeven"] = t.drop(columns="night_orders")
    return out

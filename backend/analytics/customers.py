"""Descriptive night-customer behaviour. All customers signed up before the data starts,
so there are no acquisition cohorts; cohorts here are by week of first night order."""
import numpy as np
import pandas as pd

WEEKS = list(range(9, 17))


def summarise(users, orders, city=None, group=None):
    if city:
        users, orders = users[users.home_city == city], orders[orders.city == city]
    if group:
        users = users[users.experiment_group == group]
        orders = orders[orders.experiment_group == group]
    post = orders[orders.post_launch]
    night, day = post[post.segment == "night"], post[post.segment == "day"]
    n = night.groupby("customer_id").size()
    total = len(n)
    if total == 0:
        return None
    day_users = set(day.customer_id)
    buckets = [("1", n == 1), ("2", n == 2), ("3", n == 3), ("4–5", n.between(4, 5)), ("6+", n >= 6)]

    weekly = []
    for w in WEEKS:
        nu = set(night[night.week_number == w].customer_id)
        du = set(day[day.week_number == w].customer_id)
        weekly.append(dict(week=f"W{w}", nightOnly=len(nu - du), nightAndDay=len(nu & du)))

    first = night.groupby("customer_id").week_number.min()
    active = night[["customer_id", "week_number"]].drop_duplicates()
    cohorts = []
    for start in WEEKS:
        members = first.index[first == start]
        if len(members) == 0:
            continue
        a = active[active.customer_id.isin(members)]
        retained = [float(100 * a[a.week_number == w].customer_id.nunique() / len(members))
                    for w in range(start, 17)]
        cohorts.append(dict(cohort=f"W{start}", size=int(len(members)), retained=retained))

    # Segments by behaviour, with customer-level night and day contribution (order-level, before store cost)
    pre = orders[~orders.post_launch].groupby("customer_id").size()
    t = pd.DataFrame({"night": n})
    t["night_cm"] = night.groupby("customer_id").unit_cm.sum()
    t["day_cm"] = day.groupby("customer_id").unit_cm.sum()
    t["night_cm_alloc"] = t.night_cm - night.groupby("customer_id").allocated_store_cost.sum()
    t["day_cm"] = t.day_cm.fillna(0)
    t["pre"] = pre.reindex(t.index).fillna(0)
    t["segment"] = np.select([t.night == 1, t.night.between(2, 3), t.night >= 4], ["One-time (1)", "Repeat (2–3)", "Frequent (4+)"], default="")
    t["daytime"] = np.where(t.index.isin(day_users), "night and day", "night only")
    segments = [dict(segment=f"{a}, {b}", customers=int(len(g)), share=float(100 * len(g) / total),
                     nightOrdersPerCustomer=float(g.night.mean()), nightCmPerCustomer=float(g.night_cm.mean()),
                     nightCmAfterStorePerCustomer=float(g.night_cm_alloc.mean()),
                     dayCmPerCustomer=float(g.day_cm.mean()), preLaunchOrders=float(g.pre.mean()))
                for (a, b), g in t.groupby(["segment", "daytime"])]

    adopters = set(n.index)
    change = []
    for label, ids in [("Night adopters", adopters), ("Non-adopters", set(users.customer_id) - adopters)]:
        o = orders[orders.customer_id.isin(ids)]
        k = max(len(ids), 1)
        change.append(dict(group=label, users=len(ids),
                           preDayOrdersPerWeek=float((~o.post_launch).sum() / k / 8),
                           postDayOrdersPerWeek=float((o.post_launch & (o.segment == "day")).sum() / k / 8)))

    ordered = t.night_cm.sort_values(ascending=False)
    contribution = dict(
        negativeAfterStorePct=float(100 * (t.night_cm_alloc < 0).mean()),
        negativeBeforeStorePct=float(100 * (t.night_cm < 0).mean()),
        topDecileSharePct=float(100 * ordered.head(max(total // 10, 1)).sum() / ordered.sum()),
        medianNightCm=float(t.night_cm.median()))

    return dict(
        uniqueNightCustomers=total, nightRepeatRate=float(100 * (n >= 2).mean()),
        ordersPerNightCustomer=float(n.mean()),
        daytimeOrderingShare=float(100 * len(set(n.index) & day_users) / total),
        repeatSplit=[dict(segment="One night order", customers=int((n == 1).sum())),
                     dict(segment="Two or more", customers=int((n >= 2).sum()))],
        frequency=[dict(bucket=b, customers=int(m.sum())) for b, m in buckets],
        daytimeBehaviour=weekly,
        cohortRetention=[dict(week=f"W{9 + i}", retained=v) for i, v in enumerate(cohorts[0]["retained"])]
        if cohorts and cohorts[0]["cohort"] == "W9" else [],
        cohorts=cohorts, segments=segments, dayBehaviourChange=change, contribution=contribution)

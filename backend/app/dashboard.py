"""Overview, Night vs Day and Unit Economics: parameterised SQL over the approved economics views."""
import math

from backend.analytics.run import SQL

from . import config

VIEW = """create or replace temp view api_orders as
select a.*, m.delivered_minutes <= m.promised_minutes as on_time, m.experiment_group
from order_allocation a join mart.orders m using (order_id)"""

SUMS = """count(*) as orders, count(*) filter (where segment = 'night') as night_orders,
    sum(gmv)::double as gmv, sum(discount)::double as discount, sum(refund_amount)::double as refunds,
    sum(goods_margin)::double as goods, sum(delivery_fee)::double as fee, sum(rider_cost)::double as rider,
    sum(packaging_cost)::double as packaging, sum(unit_cm)::double as cm0,
    sum(allocated_store_cost)::double as alloc, count(*) filter (where on_time) as on_time"""


def prepare(cur):
    cur.execute((SQL / "economics" / "views.sql").read_text())
    cur.execute(VIEW)


def rows(cur, sql, params=None):
    result = cur.execute(sql, params or {})
    names = [d[0] for d in result.description]
    return [dict(zip(names, r)) for r in result.fetchall()]


def where(f, date_column="order_date_ist", orders=True):
    clauses, params = [f"{date_column} between $date_from and $date_to"], {"date_from": f.date_from, "date_to": f.date_to}
    if f.city:
        clauses.append("city = $city")
        params["city"] = f.city
    if f.week:
        column = "week_number" if orders else f"(date_diff('day', date '{config.DATA_START}', {date_column}) // 7 + 1)"
        clauses.append(f"{column} = $week")
        params["week"] = f.week
    if orders and f.hour_band:
        clauses.append("segment = $segment")
        params["segment"] = f.hour_band
    if orders and f.group:
        clauses.append("experiment_group = $grp")
        params["grp"] = f.group
    return " and ".join(clauses), params


def grouped(cur, f, dims):
    clause, params = where(f)
    cols = ", ".join(dims)
    group = f"group by {cols} order by {cols}" if dims else "having count(*) > 0"
    select = f"{cols}, " if dims else ""
    return rows(cur, f"select {select}{SUMS} from api_orders where {clause} {group}", params)


def store_nights(cur, f):
    """Eligible store-nights under the city/date/week filters. None apply to a day-only view."""
    if f.hour_band == "day":
        return []
    clause, params = where(f, "night_date", orders=False)
    return rows(cur, f"""select city, night_date, date_diff('day', date '{config.DATA_START}', night_date) // 7 + 1 as week_number,
        delivered_orders, store_cost::double as cost, unallocated_cost::double as unallocated
        from mart.store_night where {clause}""", params)


def unallocated(f, nights, **match):
    """Cost of empty store-nights: not attributable to an arm, so excluded when a group is selected."""
    if f.group:
        return 0.0
    return sum(n["unallocated"] for n in nights if all(n[k] == v for k, v in match.items()))


def div(a, b, scale=1.0):
    return None if not b else scale * a / b


def segment_cm(row, extra=0.0):
    return row["cm0"] - row["alloc"] - extra


def cities(cur, f, nights):
    basis = "day" if f.hour_band == "day" else "night"
    data = grouped(cur, f, ["city", "segment"])
    out = []
    for city in sorted({r["city"] for r in data}):
        mine = [r for r in data if r["city"] == city]
        total = {k: sum(r[k] for r in mine) for k in ["orders", "night_orders", "gmv", "refunds", "on_time"]}
        chosen = next((r for r in mine if r["segment"] == basis), None)
        extra = unallocated(f, nights, city=city) if basis == "night" else 0.0
        cm = segment_cm(chosen, extra) if chosen else None
        out.append(dict(city=city, orders=total["orders"], nightOrders=total["night_orders"],
                        netGmv=total["gmv"] - total["refunds"], aov=div(total["gmv"], total["orders"]),
                        cmPerOrder=div(cm, chosen["orders"]) if chosen else None, totalCm=cm,
                        nightShare=div(total["night_orders"], total["orders"], 100),
                        onTimePct=div(total["on_time"], total["orders"], 100),
                        refundRate=div(total["refunds"], total["gmv"], 100)))
    return out


def weekly(cur, f, nights):
    data = grouped(cur, f, ["week_number", "segment"])
    out = []
    for week in sorted({r["week_number"] for r in data}):
        by = {r["segment"]: r for r in data if r["week_number"] == week}
        n, d = by.get("night"), by.get("day")
        out.append(dict(week=f"W{week}", nightOrders=n["orders"] if n else 0, dayOrders=d["orders"] if d else 0,
                        nightCmPerOrder=div(segment_cm(n, unallocated(f, nights, week_number=week)), n["orders"]) if n else None,
                        dayCmPerOrder=div(segment_cm(d), d["orders"]) if d else None))
    return out


def hourly(cur, f):
    by = {r["hour"]: r for r in grouped(cur, f, ["hour"])}
    return [dict(hour=h, label=f"{h:02d}:00", isNight=h < 4, orders=by[h]["orders"] if h in by else 0,
                 cmPerOrder=div(segment_cm(by[h]), by[h]["orders"]) if h in by else None) for h in range(24)]


def segments(cur, f):
    data = {r["segment"]: r for r in grouped(cur, f, ["segment"])}
    total = sum(r["orders"] for r in data.values())
    return data, [dict(segment=s.title(), orderShare=div(r["orders"], total, 100), orders=r["orders"], gmv=r["gmv"],
                       netGmv=r["gmv"] - r["refunds"], aov=r["gmv"] / r["orders"],
                       onTimePct=div(r["on_time"], r["orders"], 100), refundRate=div(r["refunds"], r["gmv"], 100))
                  for s in ["night", "day"] if (r := data.get(s))]


def kpis(cur, f, nights):
    data, _ = segments(cur, f)
    weeks = weekly(cur, f, nights)
    wk = grouped(cur, f, ["week_number"])
    n, d = data.get("night"), data.get("day")
    total = sum(r["orders"] for r in data.values())
    night_orders = n["orders"] if n else 0

    def kpi(id, label, value, fmt, series, description, change=True):
        clean = [float(v) for v in series if v is not None and not math.isnan(v)]
        delta = 100 * (clean[-1] / clean[-2] - 1) if change and len(clean) > 1 and clean[-2] > 0 else None
        return dict(id=id, label=label, value=value, format=fmt, changePct=delta,
                    changeLabel="last week vs prior" if delta is not None else "", sparkline=clean,
                    description=description)

    return [
        kpi("orders", "Delivered orders", total or None, "number", [r["orders"] for r in wk],
            "Delivered orders after cleaning, within the filters."),
        kpi("night-orders", "Night orders", night_orders if total else None, "number", [w["nightOrders"] for w in weeks],
            "Delivered orders placed 00:00 to before 04:00 IST."),
        kpi("night-share", "Night share", div(night_orders, total, 100), "percent",
            [div(w["nightOrders"], w["nightOrders"] + w["dayOrders"], 100) for w in weeks],
            "Night delivered orders / all delivered orders."),
        kpi("net-gmv", "Net GMV", sum(r["gmv"] - r["refunds"] for r in data.values()) if total else None, "currency",
            [r["gmv"] - r["refunds"] for r in wk], "GMV minus refunds. GMV is before discounts."),
        kpi("night-cm", "Night CM / order",
            div(segment_cm(n, unallocated(f, nights)), n["orders"]) if n else None, "currency",
            [w["nightCmPerOrder"] for w in weeks], "After rider, packaging and store-night cost. Refunds not deducted.", False),
        kpi("day-cm", "Day CM / order", div(segment_cm(d), d["orders"]) if d else None, "currency",
            [w["dayCmPerOrder"] for w in weeks], "No fixed store cost is supplied for daytime.", False),
    ], data


def overview(cur, f):
    nights = store_nights(cur, f)
    cards, data = kpis(cur, f, nights)
    return dict(kpis=cards, weekly=weekly(cur, f, nights), hourly=hourly(cur, f), cities=cities(cur, f, nights),
                split=[dict(segment=s.title(), orders=data[s]["orders"]) for s in ["night", "day"] if s in data],
                cmBasis="Day" if f.hour_band == "day" else "Night")


def night_vs_day(cur, f):
    nights = store_nights(cur, f)
    return dict(segments=segments(cur, f)[1], cities=cities(cur, f, nights), hourly=hourly(cur, f),
                weekly=weekly(cur, f, nights))


def unit_economics(cur, f):
    nights = store_nights(cur, f)
    data = {r["segment"]: r for r in grouped(cur, f, ["segment"])}
    n, d = data.get("night"), data.get("day")
    empty = unallocated(f, nights)
    night_cm = segment_cm(n, empty) if n else (-empty if empty else None)
    day_cm = segment_cm(d) if d else None
    waterfall = []
    if n:
        store = n["alloc"] + empty
        cogs = n["gmv"] - n["discount"] - n["goods"]
        waterfall = [dict(label=l, value=v, type=t) for l, v, t in [
            ("GMV", n["gmv"], "total"), ("Discounts", -n["discount"], "decrease"),
            ("Cost of goods", -cogs, "decrease"), ("Delivery fees", n["fee"], "increase"),
            ("Rider", -n["rider"], "decrease"), ("Packaging", -n["packaging"], "decrease"),
            ("Store nights", -store, "decrease"), ("Night CM", night_cm, "subtotal")]]
    per = lambda r, key: div(r[key], r["orders"]) if r else None
    composition = [dict(component=c, night=per(n, k), day=per(d, k) if k != "alloc" else (0.0 if d else None))
                   for c, k in [("Discount", "discount"), ("Rider", "rider"), ("Packaging", "packaging"), ("Store night", "alloc")]]
    clause, params = where(f, "night_date", orders=False)
    sn = []
    if f.hour_band != "day":
        sn = rows(cur, f"""
            with o as (select store_id, order_date_ist as night_date, sum(unit_cm)::double as cm,
                       sum(refund_amount)::double as refunds from order_economics
                       where segment = 'night' and post_launch group by 1, 2)
            select s.delivered_orders, s.store_cost::double as cost, s.unallocated_cost::double as unallocated,
                   coalesce(o.cm, 0) - s.store_cost::double as margin,
                   coalesce(o.cm, 0) - s.store_cost::double - coalesce(o.refunds, 0) as adjusted
            from mart.store_night s left join o using (store_id, night_date) where {clause}""", params)
    heat = grouped(cur, f, ["city", "hour"])
    idle = [s for s in sn if s["delivered_orders"] == 0]
    return dict(
        waterfall=waterfall,
        cmPerOrder=dict(night=div(night_cm, n["orders"]) if n else None, day=div(day_cm, d["orders"]) if d else None),
        totalCm=dict(night=night_cm, day=day_cm),
        refundAdjustedCmPerOrder=dict(night=div(night_cm - n["refunds"], n["orders"]) if n else None,
                                      day=div(day_cm - d["refunds"], d["orders"]) if d else None),
        zeroOrderStoreNights=len(idle), zeroOrderStoreNightCost=sum(s["cost"] for s in idle),
        storeNights=dict(total=len(sn), totalCost=sum(s["cost"] for s in sn),
                         allocatedCost=sum(s["cost"] - s["unallocated"] for s in sn),
                         unallocatedCost=sum(s["unallocated"] for s in sn),
                         coveringCost=sum(s["margin"] > 0 for s in sn),
                         coveringCostRefundAdjusted=sum(s["adjusted"] > 0 for s in sn)),
        costComposition=composition if data else [], cities=cities(cur, f, nights), hourly=hourly(cur, f),
        heatmap=[dict(city=r["city"], hour=r["hour"], orders=r["orders"],
                      cmPerOrder=div(segment_cm(r), r["orders"])) for r in heat])

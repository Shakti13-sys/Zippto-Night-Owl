"""Template-based Q&A. The question text only selects a template and a city from fixed lists;
it is never placed into SQL (decision A11)."""
import re

from backend.analytics.run import SQL

from . import config
from .content import inr
from .dashboard import rows

CITY_ALIASES = {"bengaluru": "Bengaluru", "bangalore": "Bengaluru", "mumbai": "Mumbai", "bombay": "Mumbai",
                "gurugram": "Gurugram", "gurgaon": "Gurugram", "hyderabad": "Hyderabad"}
MARGIN = r"(contribution|margin|\bcm\b|profit|los[es]|loss|money)"
RULES = [  # first match wins; every pattern in the tuple must be present
    ("duplicates", (r"duplicate",)), ("utc", (r"\butc\b|timestamp",)),
    ("forecast", (r"forecast|predict|next (four |4 )?weeks",)),
    ("free_delivery", (r"free[- ]delivery|experiment|treatment|control (group|arm)",)),
    ("store_nights", (r"store[- ]nights?|break[- ]?even",)),
    ("day_overlap", (r"night customers?", r"\bday|daytime")),
    ("hourly_cm", (r"\bhours?\b|hourly", MARGIN)),
    ("repeat", (r"repeat|retention|come back",)),
    ("refund", (r"refund",)), ("on_time", (r"on[- ]time|delivery time",)),
    ("aov", (r"\baov\b|average order value|basket",)),
    ("night_share", (r"night", r"share|percentage|proportion")),
    ("cm_by_city", (MARGIN,)), ("city_gmv", (r"\bgmv\b|revenue|sales",)),
    ("orders", (r"how many", r"orders")),
]
TEMPLATE = {"refund": "segments", "on_time": "segments", "aov": "segments", "night_share": "segments", "orders": "segments"}
HELP = ("I can answer from fixed, validated query templates only. Try: night contribution margin by city; the free-delivery "
        "experiment; which night hours lose money; night customers who also order by day; net GMV by city; AOV, on-time or "
        "refund rate; night share; repeat rate; store-night break-even; duplicates; UTC rows; or the forecast.")


def match(question):
    q = question.lower()
    return next((name for name, patterns in RULES if all(re.search(p, q) for p in patterns)), None)


def find_city(question, filter_city):
    named = {v for k, v in CITY_ALIASES.items() if re.search(rf"\b{k}\b", question.lower())}
    if len(named) == 1:
        return named.pop()
    return None if named or filter_city == "all" else filter_city


def bar(data, label, value):
    return dict(type="bar", data=[dict(label=str(r[label]), value=round(float(r[value]), 4)) for r in data])


def answer(cur, artifacts, question, filter_city="all"):
    intent = match(question)
    if intent is None:
        return dict(answer=HELP, sql=None, sources=[], chart=None)
    city = find_city(question, filter_city if filter_city in config.CITIES else "all")
    where = city or "all cities"

    def reply(text, sql=None, sources=(), chart=None):
        shown = None if sql is None else sql + (f"\n-- parameter $city = {city or 'NULL (all cities)'}" if "$city" in sql else "")
        return dict(answer=text, sql=shown, sources=list(sources), chart=chart)

    if intent == "forecast":
        d = artifacts["forecast"]["delivered"][city or "all"]
        return reply(f"Forecast delivered night orders for {where}, weeks 17–20 (23 Nov–20 Dec): "
                     + ", ".join(f"{v:,.0f}" for v in d["forecast"]) + f". Model: {artifacts['forecast']['chosen']}. See the "
                     "Demand Forecast page for intervals and backtests.", sources=["forecast model artifact"],
                     chart=dict(type="line", data=[dict(label=w, value=round(v, 1)) for w, v in
                                                   zip(artifacts["forecast"]["forecastWeeks"], d["forecast"])]))
    if intent in ("duplicates", "utc"):
        sql = (SQL / "questions" / ("q10.sql" if intent == "duplicates" else "q11.sql")).read_text()
        r = rows(cur, sql)[0]
        text = (f"{r['duplicate_rows_removed']:,} duplicate rows were removed." if intent == "duplicates"
                else f"{r['utc_stamped_rows']:,} raw rows are stamped in UTC.")
        return reply(text + " This covers the whole dataset.", sql, ["raw.orders"])

    sql = (SQL / "ask" / f"{TEMPLATE.get(intent, intent)}.sql").read_text()
    data = rows(cur, sql, {"city": city} if "$city" in sql else None)
    scope = f" ({where}, all 8 weeks since launch)"
    if not data:
        return reply("No data for that selection.", sql)
    if intent == "cm_by_city":
        text = "Night contribution margin per order: " + "; ".join(f"{r['city']} {inr(float(r['cm_per_night_order']), 2)}" for r in data)
        return reply(text + scope + ".", sql, ["mart.orders", "mart.store_night"], bar(data, "city", "cm_per_night_order"))
    if intent == "free_delivery":
        by = {r["experiment_group"]: r for r in data}
        c, t = by["control"], by["free_delivery"]
        lift = 100 * (float(t["night_orders_per_user"]) / float(c["night_orders_per_user"]) - 1)
        return reply(f"Free delivery: {float(t['night_orders_per_user']):.4f} night orders per assigned user against "
                     f"{float(c['night_orders_per_user']):.4f} ({lift:+.1f}%), but night contribution per user "
                     f"{inr(float(t['night_cm_per_user']), 2)} against {inr(float(c['night_cm_per_user']), 2)}{scope}. "
                     "Intervals and the fading effect are on the Experiment page.", sql,
                     ["mart.experiment_user", "mart.orders"], bar(data, "experiment_group", "night_orders_per_user"))
    if intent == "hourly_cm":
        losing = [f"{r['hour']:02d}:00 ({inr(float(r['cm_per_order']), 2)})" for r in data if r["cm_per_order"] < 0]
        return reply((f"Hours losing money per order after store cost: {', '.join(losing)}." if losing else
                      "No night hour loses money per order after store cost.") + scope, sql,
                     ["mart.orders", "mart.store_night"], bar(data, "hour", "cm_per_order"))
    if intent == "day_overlap":
        r = data[0]
        return reply(f"{r['also_order_in_day']:,} of {r['night_customers']:,} night customers ({float(r['share_pct']):.1f}%) "
                     f"also ordered in the daytime{scope}.", sql, ["mart.orders"])
    if intent == "repeat":
        r = data[0]
        return reply(f"Night repeat rate {float(r['repeat_rate_pct']):.2f}%: {r['repeat_customers']:,} of "
                     f"{r['night_customers']:,}{scope}.", sql, ["mart.orders"])
    if intent == "store_nights":
        text = "; ".join(f"{r['city']} {r['covering_cost']} of {r['store_nights']}" for r in data)
        return reply(f"Store-nights covering their ₹2,300: {text}{scope}.", sql, ["mart.store_night"],
                     bar(data, "city", "covering_cost"))
    if intent == "city_gmv":
        text = "; ".join(f"{r['city']} {inr(float(r['net_gmv']))}" for r in data)
        return reply(f"Net GMV: {text}{scope}.", sql, ["mart.orders"], bar(data, "city", "net_gmv"))
    by = {r["segment"]: r for r in data}
    n, d = by["night"], by["day"]
    total = n["delivered_orders"] + d["delivered_orders"]
    text, column = {
        "refund": (f"Refund rate: night {float(n['refund_rate_pct']):.2f}%, day {float(d['refund_rate_pct']):.2f}% of GMV", "refund_rate_pct"),
        "on_time": (f"On time: night {float(n['on_time_pct']):.2f}%, day {float(d['on_time_pct']):.2f}% (promises differ: 15 vs 10 minutes)", "on_time_pct"),
        "aov": (f"Average order value: night {inr(float(n['average_order_value']), 2)}, day {inr(float(d['average_order_value']), 2)}", "average_order_value"),
        "night_share": (f"Night share of delivered orders: {100 * n['delivered_orders'] / total:.2f}%", "delivered_orders"),
        "orders": (f"Delivered orders since launch: {total:,} ({n['delivered_orders']:,} night, {d['delivered_orders']:,} day). "
                   "For all 16 weeks see business question 1", "delivered_orders"),
    }[intent]
    return reply(text + scope + ".", sql, ["mart.orders"], bar(data, "segment", column))

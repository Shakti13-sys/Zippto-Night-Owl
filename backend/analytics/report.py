"""Write the Phase 3 reports from executed query results:  python -m backend.analytics.report"""
import pandas as pd

from backend.pipeline import config

from .run import QUESTIONS, SQL, main

OUT = config.ROOT / "documentation"


def inr(v, d=0):
    return ("−" if v < 0 else "") + f"₹{abs(v):,.{d}f}"


def table(headers, rows):
    lines = ["| " + " | ".join(headers) + " |", "|" + "---|" * len(headers)]
    return "\n".join(lines + ["| " + " | ".join(str(c) for c in r) + " |" for r in rows])


def fmt(column, v):
    if isinstance(v, str):
        return v
    if pd.isna(v):
        return "—"
    if column.endswith("_pct"):
        return f"{v:.2f}%"
    if "per_assigned_user" in column:
        return f"{v:.4f}"
    if any(k in column for k in ["gmv", "cm_", "margin", "revenue", "cost", "value"]):
        return inr(v, 2)
    return f"{int(v):,}"


def result_table(frame):
    return table([c.replace("_", " ") for c in frame.columns],
                 [[fmt(c, v) for c, v in zip(frame.columns, row)] for row in frame.itertuples(index=False)])


def economics_report(r):
    s = r["segment"].set_index("segment").astype(float)
    n, d = s.loc["night"], s.loc["day"]
    per = lambda x, c: x[c] / x.delivered_orders
    rows = [("Delivered orders", f"{n.delivered_orders:,.0f}", f"{d.delivered_orders:,.0f}")]
    for label, col in [("GMV", "gmv"), ("Discounts", "discount"), ("22% goods margin", "goods_margin"),
                       ("Delivery fees", "delivery_fee"), ("Rider cost", "rider_cost"), ("Packaging", "packaging_cost"),
                       ("Margin before store cost", "cm_before_store_cost"), ("Night store cost", "night_store_cost"),
                       ("**Contribution margin (primary)**", "contribution_margin"),
                       ("Refunds (sensitivity only)", "refunds"), ("Refund-adjusted margin", "refund_adjusted_cm")]:
        rows.append((label, inr(n[col]), inr(d[col])))
    per_order = [(label, inr(per(n, c), 2), inr(per(d, c), 2), inr(per(n, c) - per(d, c), 2)) for label, c in [
        ("Goods margin", "goods_margin"), ("Delivery fee", "delivery_fee")]]
    for label, c in [("Rider cost", "rider_cost"), ("Packaging", "packaging_cost"), ("Store cost", "night_store_cost")]:
        per_order.append((label, inr(-per(n, c), 2), inr(-per(d, c), 2), inr(per(d, c) - per(n, c), 2)))
    per_order.append(("**CM per order**", inr(n.cm_per_order, 2), inr(d.cm_per_order, 2), inr(n.cm_per_order - d.cm_per_order, 2)))
    per_order.append(("Refund-adjusted CM per order", inr(n.refund_adjusted_cm_per_order, 2),
                      inr(d.refund_adjusted_cm_per_order, 2), inr(n.refund_adjusted_cm_per_order - d.refund_adjusted_cm_per_order, 2)))

    city = r["city"]
    city_rows = [(x.city, x.segment, f"{x.delivered_orders:,}", inr(float(x.cm_before_store_cost)), inr(float(x.night_store_cost)),
                  inr(float(x.contribution_margin)), inr(x.cm_per_order, 2), inr(x.refund_adjusted_cm_per_order, 2))
                 for x in city.itertuples()]
    hour_rows = [(f"{x.hour:02d}", x.segment, f"{x.delivered_orders:,}", inr(x.cm_per_order_before_store_cost, 2),
                  inr(x.store_cost_per_order, 2), inr(x.cm_per_order, 2), inr(x.refund_adjusted_cm_per_order, 2))
                 for x in r["hour"].itertuples()]
    ch = r["city_hour"]
    ch = ch[ch.segment == "night"].pivot(index="city", columns="hour", values="cm_per_order")
    week = r["week"]
    wk_rows = []
    for w, g in week.groupby("week_number"):
        g = g.set_index("segment")
        has = "night" in g.index
        wk_rows.append((w, f"{g.loc['night', 'delivered_orders']:,}" if has else "—",
                        inr(float(g.loc['night', 'contribution_margin'])) if has else "—",
                        inr(g.loc['night', 'cm_per_order'], 2) if has else "—",
                        f"{g.loc['day', 'delivered_orders']:,}", inr(g.loc['day', 'cm_per_order'], 2)))
    be_rows = [(x.city, inr(x.avg_cm_before_store_cost, 2), f"{x.breakeven_orders_per_store_night:.1f}",
                f"{x.actual_orders_per_store_night:.1f}") for x in r["breakeven"].itertuples()]
    sn = r["store_night"]
    covering, adj_covering = int((sn.contribution_margin > 0).sum()), int((sn.refund_adjusted_cm > 0).sum())
    unallocated = sn.unallocated_cost.sum()
    empty = int((sn.delivered_orders == 0).sum())

    return f"""# Phase 3: Unit economics and completion report

All figures are since launch (28 Sep to 22 Nov 2026, 8 weeks) unless stated, on delivered orders. Twelve-question answers are in `business_questions.md`.

## 1. Headline

- **Night delivery has a negative contribution margin: {inr(n.contribution_margin)} over 8 weeks, or {inr(n.cm_per_order, 2)} per order.** Day orders make {inr(d.cm_per_order, 2)}.
- Night orders are positive before the store cost ({inr(per(n, 'cm_before_store_cost'), 2)} each). The {inr(n.night_store_cost)} of store-night cost turns them negative.
- All four cities are negative at night. Only {covering} of {len(sn)} store-nights cover their ₹2,300.

This is the result under the current experiment mix (part of the night orders pay ₹0 delivery, part ₹25). It is not yet a go/no-go recommendation.

## 2. Method

`unit_cm = 0.22 × (gmv − discount) + delivery_fee − rider_cost(IST hour) − 7`

Night CM = sum of night `unit_cm` − ₹2,300 × every eligible store-night. Day CM = sum of day `unit_cm`. CM per order = segment CM / delivered orders. The refund-adjusted sensitivity (A1) also deducts the full refunded amount, attributed to the original order. It never enters the primary figure.

## 3. Night versus day

{table(['Total', 'Night', 'Day'], rows)}

Per delivered order (costs shown as negatives; the last column is night's advantage or shortfall against day):

{table(['Component', 'Night', 'Day', 'Night − day'], per_order)}

Day margin carries no fixed store cost because the data supplies none for daytime, so the two are not like for like. Before store cost the comparison is {inr(per(n, 'cm_before_store_cost'), 2)} against {inr(per(d, 'cm_before_store_cost'), 2)}.

## 4. Store-night cost allocation

- 16 night-enabled stores × 56 nights = {len(sn)} store-nights × ₹2,300 = {inr(sn.store_cost.sum())}.
- Each store-night's ₹2,300 is split equally over its delivered night orders. Cost on a night with no orders stays unallocated and still counts in city and total margin.
- Actual data: **{empty} zero-order store-nights**, so unallocated cost is {inr(unallocated)}. The empty-night path is tested synthetically.
- Delivered orders per store-night: minimum {sn.delivered_orders.min()}, median {sn.delivered_orders.median():.0f}, maximum {sn.delivered_orders.max()}.
- `store_night.csv` lists every store-night with its orders, cost per order and margin. With refunds deducted, {adj_covering} store-nights cover their cost.

## 5. By city

{table(['City', 'Segment', 'Orders', 'Before store cost', 'Store cost', 'CM', 'CM / order', 'Refund-adj. / order'], city_rows)}

### Break-even volume

{table(['City', 'Night margin per order before store cost', 'Orders per store-night to break even', 'Actual'], be_rows)}

This holds order margin fixed at what was observed. It is arithmetic, not a demand forecast.

## 6. By hour (IST)

{table(['Hour', 'Segment', 'Orders', 'Before store cost', 'Store cost / order', 'CM / order', 'Refund-adj.'], hour_rows)}

Hours 04 and 05 have no orders. Store cost is a per-night charge, so its split across the four night hours is an allocation convention, not a measured hourly cost.

### City × night hour, CM per order

{table(['City'] + [f'{h:02d}' for h in ch.columns], [[c] + [inr(v, 2) for v in row] for c, row in ch.iterrows()])}

The full 24-hour grid is in `city_hour.csv`.

## 7. By week (launch is week 9)

{table(['Week', 'Night orders', 'Night CM', 'Night CM / order', 'Day orders', 'Day CM / order'], wk_rows)}

## 8. Validation

- `crosscheck.py` rebuilds all 12 result tables and all 7 economics tables (including break-even) from the raw ZIP in Pandas, and every column and row is compared (relative tolerance 1e-9, absolute 1e-6). It shares the same definitions, so it cannot detect a misread definition.
- City, week and hour tables add up to segment totals; allocated plus unallocated store cost equals total cost.
- Current test results are in `testing_report.md`.

## 9. Unresolved assumptions and open items

1. **Night delivery fees blend both arms** (average {inr(per(n, 'delivery_fee'), 2)}). Margin by arm and by pricing policy is in `results_and_findings.md`.
2. **The ₹2,300 is taken as incremental and avoidable**, as the cost sheet applies it. The data cannot show whether closing nights would save all of it.
3. **Shift from day to night** shows no detectable change in day orders between arms, but that tests free delivery, not the launch itself.
4. **No other night costs** (support, wastage, payment fees) are supplied, so none are included.
"""


def question_text(r):
    """(answer, caveat) per question, derived from the executed results."""
    s = r["segment"].set_index("segment")
    q = {k: r[k] for k in QUESTIONS}
    net, cm7, q12 = q["q02"], q["q07"], q["q12"].set_index("experiment_group")
    by = lambda k, c: q[k].set_index("segment")[c]
    t, c = q12.loc["free_delivery"], q12.loc["control"]
    text = {
        "q01": (f"{int(q['q01'].delivered_orders[0]):,} delivered orders across 16 weeks.",
                "Includes orders later refunded, fully or partly (A2). Cancelled and test orders are excluded."),
        "q02": (f"{', '.join(f'{i}. {x}' for i, x in zip(net['rank'], net.city))}. {net.city[0]} leads with {inr(float(net.net_gmv[0]))}.",
                "GMV is before discounts. Refunds follow the original order's date, not the refund's. City size is not adjusted for."),
        "q03": (f"{q['q03'].night_share_pct[0]:.2f}% of delivered orders since launch are night orders.",
                "Delivered-order basis (A4). Day includes all 28 stores; night only the 16 night-enabled ones."),
        "q04": (f"Night baskets average {inr(by('q04', 'average_order_value')['night'], 2)} against {inr(by('q04', 'average_order_value')['day'], 2)} by day.",
                "Pre-discount, pre-refund GMV, as the question specifies. Descriptive: night and day shoppers and baskets may differ."),
        "q05": (f"Night {by('q05', 'on_time_pct')['night']:.2f}% on time, day {by('q05', 'on_time_pct')['day']:.2f}%.",
                "Night is promised 15 minutes and day 10, so this does not show that night delivery is faster."),
        "q06": (f"Night {inr(s.loc['night', 'cm_per_order'], 2)} per order, day {inr(s.loc['day', 'cm_per_order'], 2)}.",
                f"Primary formula; with refunds deducted the figures are {inr(s.loc['night', 'refund_adjusted_cm_per_order'], 2)} and {inr(s.loc['day', 'refund_adjusted_cm_per_order'], 2)}. Day bears no fixed store cost. Night fees reflect the experiment mix."),
        "q07": (f"{cm7.city[0]}, at {inr(cm7.cm_per_night_order[0], 2)} per night order. All four cities are negative.",
                f"{cm7.city[1]} is only {inr(abs(cm7.cm_per_night_order[1] - cm7.cm_per_night_order[0]), 2)} better, so the order of these two could easily change."),
        "q08": (f"{q['q08'].night_repeat_rate_pct[0]:.2f}% of night customers placed two or more night orders.",
                "Delivered orders (A7). Customers who started late had less time to repeat, and the figure blends both arms. It does not show that night delivery created the habit."),
        "q09": (f"Night {by('q09', 'refund_rate_pct')['night']:.2f}%, day {by('q09', 'refund_rate_pct')['day']:.2f}% of GMV.",
                "Value-based, not a share of orders. Each refund counts in its original order's segment. The data gives no refund reason."),
        "q10": (f"{int(q['q10'].duplicate_rows_removed[0]):,} duplicate rows were removed.",
                "Deduplication runs before test removal (A5). Comprises 1,133 exact copies and 2,569 that differ only in representation."),
        "q11": (f"{int(q['q11'].utc_stamped_rows[0]):,} raw rows are stamped in UTC.",
                "Raw rows (A6), so duplicates, test and refund rows are included. These are the `legacy_pos` rows."),
        "q12": (f"Free delivery {t.night_orders_per_assigned_user:.4f}, control {c.night_orders_per_assigned_user:.4f} night orders per assigned user: a {t.lift_vs_control_pct:.2f}% lift.",
                "All assigned users count, including those with no orders. This is a point estimate; the experiment analysis gives its interval and significance. More orders does not imply more margin."),
    }
    return text


def questions_report(r):
    text = question_text(r)
    q = {k: r[k] for k in QUESTIONS}
    parts = ["# Zippto Night Owl: the 12 business questions\n\nQuestion wording is copied from `questions.md`. The SQL below is the file the runner executes against `data/warehouse.duckdb`. Money is shown to 2 decimals."]
    for name in QUESTIONS:
        sql = (SQL / "questions" / f"{name}.sql").read_text().rstrip()
        first, body = sql.split("\n", 1)
        number, question = first[3:].split(". ", 1)
        answer, caveat = text[name]
        parts.append(f"## Q{number}\n\n{question}\n\n**Answer:** {answer}\n\n{result_table(q[name])}\n\n**Caveats:** {caveat}\n\n```sql\n{body}\n```")
    return "\n\n".join(parts) + "\n"


if __name__ == "__main__":
    results = main()
    (OUT / "phase3_report.md").write_text(economics_report(results))
    (OUT / "business_questions.md").write_text(questions_report(results))

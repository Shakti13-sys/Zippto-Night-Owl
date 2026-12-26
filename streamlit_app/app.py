"""Zippto Night Owl: After Dark Intelligence. Reads pre-aggregated results in data/dashboard.json."""
import json
import sys
from html import escape
from pathlib import Path

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

sys.path.insert(0, str(Path(__file__).parent))
import cinema  # noqa: E402
import theme as ui  # noqa: E402

st.set_page_config(page_title="Night Owl", page_icon=":material/nights_stay:", layout="wide")
cinema.intro()


@st.cache_data
def load():
    return json.loads((Path(__file__).parent / "data" / "dashboard.json").read_text(encoding="utf-8"))


D = load()
cube = pd.DataFrame(D["cube"])


def inr(v, d=0):
    return ("−" if v < 0 else "") + f"₹{abs(v):,.{d}f}"


def lakh(v):
    return ("−" if v < 0 else "") + f"₹{abs(v) / 1e5:.2f} L"


def summary(frame, by):
    g = frame.groupby(by, as_index=False).sum(numeric_only=True)
    g["cm"] = g.cm0 - g.store
    g["cm_per_order"] = g.cm / g.orders
    g["aov"] = g.gmv / g.orders
    g["on_time_pct"] = 100 * g.on_time / g.orders
    g["refund_pct"] = 100 * g.refunds / g.gmv
    return g


PAGES = {
    "Overview": ("space_dashboard", "The verdict on the night, at a glance"),
    "Unit economics": ("payments", "Where each night rupee goes"),
    "Night vs day": ("contrast", "The same business, two shifts"),
    "Experiment": ("science", "Randomised test: free delivery against paid"),
    "Customers": ("groups", "Who comes back after dark"),
    "Forecast": ("trending_up", "The next four weeks, with their uncertainty"),
    "12 business questions": ("quiz", "Each answer with its SQL and caveats"),
    "Data quality": ("verified", "From raw rows to trusted orders"),
    "CFO memo": ("description", "The executive decision"),
}
with st.sidebar:
    st.markdown(f'<div class="brand">{ui.OWL.format(s=44)}<div><b>NIGHT OWL</b><small>Intelligence beyond business hours</small></div></div>',
                unsafe_allow_html=True)
    page = st.radio("Navigate", list(PAGES), format_func=lambda p: f":material/{PAGES[p][0]}: {p}", label_visibility="collapsed")
    st.markdown('<div class="side">Smarter decisions.<br>Brighter tomorrow.</div>', unsafe_allow_html=True)
    st.caption("Zippto quick commerce. Night = 00:00 to before 04:00 IST.")

title, switch = st.columns([4, 1], vertical_alignment="bottom")
dark = switch.radio("Theme", ["Light", "Dark"], index=1, horizontal=True, key="mode", label_visibility="collapsed",
                    format_func=lambda m: f":material/{'light_mode' if m == 'Light' else 'dark_mode'}: {m}") == "Dark"
T = ui.apply("dark" if dark else "light")
cinema.backdrop(dark)
title.markdown(f'<div class="eyebrow">28 Sep – 22 Nov 2026 · 8 weeks since launch</div>', unsafe_allow_html=True)
title.title(page)
title.caption(PAGES[page][1])
COLORS = {"night": T["good"], "day": T["alt"]}

CITIES = sorted(cube.city.unique())
city, weeks = "All cities", (9, 16)
left, right, _ = st.columns([1, 2, 1])
if page in ("Overview", "Unit economics", "Night vs day", "Experiment", "Forecast"):
    city = left.selectbox("City", ["All cities", *CITIES])
if page in ("Overview", "Unit economics", "Night vs day"):
    weeks = right.slider("Weeks (9 = launch week)", 9, 16, (9, 16))
f = cube[cube.week_number.between(*weeks)]
if city != "All cities":
    f = f[f.city == city]
scope = "all" if city == "All cities" else city


def chart(fig, title=None, x=None, y=None, height=380):
    fig.update_layout(title=dict(text=title, font=dict(family="Georgia", size=16)), height=height, paper_bgcolor="rgba(0,0,0,0)",
                      plot_bgcolor="rgba(0,0,0,0)", font=dict(color=T["ink"]), margin=dict(l=10, r=10, t=56, b=46),
                      legend=dict(orientation="h", y=1.02, x=1, xanchor="right", yanchor="bottom", title_text=""),
                      hoverlabel=dict(bgcolor=T["solid"], font_color=T["ink"]))
    fig.update_xaxes(gridcolor=T["line"], zerolinecolor=T["mute"], automargin=True)
    fig.update_yaxes(gridcolor=T["line"], zerolinecolor=T["mute"], automargin=True)
    if x is not None:
        fig.update_xaxes(title_text=x)
    if y is not None:
        fig.update_yaxes(title_text=y)
    st.plotly_chart(fig, width="stretch", theme=None, config={"displaylogo": False})


def table(rows, name):
    frame = pd.DataFrame(rows)
    frame.columns = [str(c).replace("_", " ") for c in frame.columns]
    cell = lambda v: "—" if pd.isna(v) else f"{v:,}" if isinstance(v, (int, float)) else escape(str(v))
    head = "".join(f"<th>{escape(c)}</th>" for c in frame.columns)
    body = "".join("<tr>" + "".join(f"<td>{cell(v)}</td>" for v in r) + "</tr>" for r in frame.astype(object).itertuples(index=False))
    ui.html(f'<div class="scroll"><table><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table></div>')
    st.download_button("Download CSV", frame.to_csv(index=False), f"{name}.csv", "text/csv", key=name, icon=":material/download:")


def note(item, kind=""):
    ui.note(item if isinstance(item, str) else f"{item['title']}. {item['detail']}", kind)


def tone(v):
    return "bad" if v < 0 else "good"


if page == "Overview":
    plate = cinema.asset("city-dark.jpg" if dark else "city-light.jpg")
    flier = cinema.asset("owl.png")
    st.markdown(f'<div class="banner" style="background-image:url({plate if dark else cinema.asset("city-dark.jpg")})"><div class="logo">{ui.OWL.format(s=56)}'
                f'<b>NIGHT <em>OWL</em></b><small>Intelligence Beyond Business Hours</small></div><img src="{flier}" alt="Owl in flight"></div>',
                unsafe_allow_html=True)
    s = summary(f, ["segment"]).set_index("segment")
    n, d = s.loc["night"], s.loc["day"]
    e = D["experiment"][scope]
    lift = next(r for r in e["results"] if r["key"] == "night_orders")["liftPct"]
    wk = summary(f, ["week_number", "segment"])
    nw, dw = (wk[wk.segment == x].sort_values("week_number") for x in ("night", "day"))
    share = 100 * nw.orders.to_numpy() / (nw.orders.to_numpy() + dw.orders.to_numpy())
    ui.cards(
        ui.card("Night contribution margin", lakh(n.cm), "", "After store cost. Line: weekly", "money", tone(n.cm), trend=ui.spark(list(nw.cm), T["bad"])),
        ui.card("Night CM per order", inr(n.cm_per_order, 2), "", "per night order", "orders", tone(n.cm_per_order), trend=ui.spark(list(nw.cm_per_order), T["bad"])),
        ui.card("Day CM per order", inr(d.cm_per_order, 2), "", "per day order, no store cost", "sun", tone(d.cm_per_order), trend=ui.spark(list(dw.cm_per_order), T["good"])),
        ui.card("Night share of orders", f"{100 * n.orders / (n.orders + d.orders):.1f}%", "", "of delivered orders", "moon", trend=ui.spark(list(share), T["alt"])),
        ui.card("Delivered orders", f"{int(n.orders + d.orders):,}", "orders", f"{int(n.orders):,} at night", "store"),
        ui.card("Day contribution margin", lakh(d.cm), "", "No fixed store cost in the data", "money", tone(d.cm)),
        ui.card("Night refund rate", f"{n.refund_pct:.2f}%", "of GMV", f"Day: {d.refund_pct:.2f}%", "return", "warn"),
        ui.card("Night repeat rate", f"{D['customers']['nightRepeatRate']:.1f}%", "", "All cities, all 8 weeks", "people"),
        ui.card("Free delivery lift", f"{lift:+.1f}%", "orders per user", "Experiment, all 8 weeks. It lowers margin.", "rider", "warn full"),
    )
    st.markdown(f'<div class="note warn"><b>Recommendation (all cities, 8 weeks):</b> {escape(D["memo"]["decision"])}</div>', unsafe_allow_html=True)
    a, b = st.columns([3, 2])
    with a:
        w = summary(f, ["week_number"  , "segment"])
        fig = px.area(w[w.segment == "night"], x="week_number", y="orders", markers=True, color_discrete_sequence=[T["good"]])
        last = w[w.segment == "night"].sort_values("week_number").iloc[-1]
        fig.add_annotation(x=last.week_number, y=last.orders, text=f"{int(last.orders):,} orders<br>Week {int(last.week_number)}",
                           showarrow=True, arrowcolor=T["mute"], ax=-40, ay=-46, bgcolor=T["solid"], bordercolor=T["line"])
        chart(fig.update_yaxes(rangemode="tozero"), "Night orders by week", "Week", "Orders")
    with b:
        cm = summary(f[f.segment == "night"], ["city"])
        fig = px.bar(cm, x="city", y="cm_per_order", color_discrete_sequence=[T["bad"]], text_auto=".2f")
        chart(fig, "Night CM per order by city (₹)", "", "")
    ui.section("Why")
    for item in D["memo"]["evidence"]:
        note(item)
    st.caption("The recommendation and evidence cover all cities and all 8 weeks; filters change only the cards and charts.")

elif page == "Unit economics":
    n = f[f.segment == "night"].sum(numeric_only=True)
    cm = n.cm0 - n.store
    ui.cards(
        ui.card("Margin before store cost", inr(n.cm0 / n.orders, 2), "per night order", "Goods margin + fee − rider − packaging", "orders", tone(n.cm0), True),
        ui.card("Store cost", inr(n.store / n.orders, 2), "per night order", "Allocated from ₹2,300 per store-night", "store", "warn"),
        ui.card("Night CM", inr(cm / n.orders, 2), "per order", lakh(cm) + " in total", "money", tone(cm)),
    )
    st.latex(r"CM = 0.22(GMV - discount) + delivery\ fee - rider\ cost - 7 - store\ cost")
    steps = [("GMV", n.gmv), ("Discounts", -n.discount), ("Cost of goods", -(n.gmv - n.discount - n.goods)),
             ("Delivery fees", n.fee), ("Rider", -n.rider), ("Packaging", -n.packaging), ("Store nights", -n.store)]
    fig = go.Figure(go.Waterfall(x=[s[0] for s in steps] + ["Night CM"], y=[s[1] for s in steps] + [0],
                                 measure=["absolute"] + ["relative"] * 6 + ["total"],
                                 increasing_marker_color=T["good"], decreasing_marker_color=T["bad"], totals_marker_color=T["warn"]))
    chart(fig, "Night contribution margin waterfall", "", "₹", 440)
    h = summary(f, ["hour", "segment"])
    chart(px.bar(h, x="hour", y="cm_per_order", color="segment", color_discrete_map=COLORS), "CM per order by hour", "Hour (IST)", "₹ per order")
    heat = summary(f[f.segment == "night"], ["city", "hour"]).pivot(index="city", columns="hour", values="cm_per_order")
    chart(px.imshow(heat.round(1), text_auto=True, aspect="auto", color_continuous_scale=[T["bad"], T["solid"], T["good"]],
                    color_continuous_midpoint=0), "Night CM per order: city × hour (₹)", "Hour (IST)", "", 320)
    note(f"Across all cities and weeks, {D['store_nights']['covering']} of {D['store_nights']['total']} store-nights cover "
         "their ₹2,300. No store-night had zero orders. The hourly split of store cost is an allocation convention.")

elif page == "Night vs day":
    s = summary(f, ["segment"]).set_index("segment")
    for col, seg, icon in zip(st.columns(2), ["night", "day"], ["moon", "sun"]):
        r = s.loc[seg]
        with col:
            ui.section(f"{seg.title()} shift")
            ui.cards(ui.card("CM per order", inr(r.cm_per_order, 2), "", lakh(r.cm) + " total", icon, tone(r.cm), True),
                     ui.card("Average order value", inr(r.aov, 2), "", "GMV before discounts", "orders", "", True))
    table(s.reset_index()[["segment", "orders", "gmv", "aov", "on_time_pct", "refund_pct", "cm", "cm_per_order"]].round(2), "night-vs-day")
    note("Night is promised in 15 minutes and day in 10, so on-time % is not like for like.", "warn")
    c = summary(f, ["city", "segment"])
    cols = st.columns(2)
    for i, (column, label, unit) in enumerate([("aov", "Average order value", "₹"), ("on_time_pct", "On-time", "%"),
                                               ("refund_pct", "Refunds as share of GMV", "%"), ("cm_per_order", "CM per order", "₹")]):
        with cols[i % 2]:
            chart(px.bar(c, x="city", y=column, color="segment", barmode="group", color_discrete_map=COLORS), label, "", unit, 340)

elif page == "Experiment":
    e = D["experiment"][scope]
    results = {r["key"]: r for r in e["results"]}
    srm = e["srm"]
    ui.cards(
        ui.card("Control: paid delivery", f"{srm['control']:,}", "users", f"{results['night_orders']['control']:.3f} night orders each", "people", "", True),
        ui.card("Treatment: free delivery", f"{srm['freeDelivery']:,}", "users", f"{results['night_orders']['treatment']:.3f} night orders each", "rider", "", True),
        ui.card("Night orders per user", f"{results['night_orders']['liftPct']:+.1f}%", "lift", "Free delivery vs control", "orders", "good"),
        ui.card("Night CM per user", inr(results["night_cm"]["diff"], 2), "difference", "Before store cost", "money", "bad"),
        ui.card("Lift needed to break even", f"{e['policy']['breakEvenLiftPct']:.0f}%", "lift", "To pay for the waived fee", "return", "warn", True),
    )
    note(f"Users were randomly assigned. Sample ratio p = {srm['pValue']:.2f}. All assigned users count, including zero-order users.")
    w = pd.DataFrame(e["weekly"])
    fig = px.bar(w, x="week", y="diff", error_y=w.diffCiHigh - w["diff"], error_y_minus=w["diff"] - w.diffCiLow,
                 color_discrete_sequence=[T["good"]])
    chart(fig, "Extra night orders per user from free delivery (95% CI)", "Week", "Orders per user")
    note("Novelty effect: the lift was large in week 9 and about zero by week 16.", "warn")
    ui.section("All outcomes")
    table([{"metric": r["metric"], "control": round(r["control"], 4), "free delivery": round(r["treatment"], 4),
            "difference": round(r["diff"], 4), "95% CI low": round(r["diffCiLow"], 4), "95% CI high": round(r["diffCiHigh"], 4),
            "p (adjusted)": "<0.001" if r["pAdjusted"] < 0.001 else f"{r['pAdjusted']:.3f}"} for r in e["results"]], "experiment")
    ui.section("Modelled 8-week night margin if every user had the same terms")
    table([{"policy": label, "night CM": lakh(e["policy"][k]["nightCm"]), "weeks 13–16 only": lakh(e["latePolicy"][k]["nightCm"])}
           for k, label in [("free_delivery", "Everyone free delivery"), ("control", "Everyone pays")]], "policy")
    with st.expander("Randomisation balance (before launch)"):
        table(e["balance"], "balance")

elif page == "Customers":
    c = D["customers"]
    ui.cards(
        ui.card("Night customers", f"{c['uniqueNightCustomers']:,}", "people", "All cities, 8 weeks", "people"),
        ui.card("Night repeat rate", f"{c['nightRepeatRate']:.1f}%", "", "Ordered at night 2+ times", "return", "good"),
        ui.card("Night orders each", f"{c['ordersPerNightCustomer']:.2f}", "orders", "Per night customer", "orders"),
        ui.card("Also order by day", f"{c['daytimeOrderingShare']:.1f}%", "", "Of night customers", "sun"),
    )
    a, b = st.columns([2, 3])
    with a:
        chart(px.bar(pd.DataFrame(c["frequency"]), x="bucket", y="customers", color_discrete_sequence=[T["good"]], text_auto=True),
              "Night orders per customer", "Orders", "Customers")
    with b:
        z = [[x["retained"][k] if k < len(x["retained"]) else None for k in range(1, 8)] for x in c["cohorts"]]
        fig = px.imshow(z, x=[f"+{k}" for k in range(1, 8)], y=[x["cohort"] for x in c["cohorts"]], text_auto=".1f", aspect="auto",
                        color_continuous_scale=[T["solid"], T["good"]])
        chart(fig, "Retention by first night-order week (%)", "Weeks later", "First week")
    ui.section("Retention table")
    table([{"first week": x["cohort"], "customers": x["size"],
            **{f"+{k}": round(x["retained"][k], 1) if k < len(x["retained"]) else None for k in range(1, 8)}} for x in c["cohorts"]], "retention")
    ui.section("Segments (contribution per customer, ₹)")
    table(pd.DataFrame(c["segments"]).round(2), "segments")
    ui.section("Day orders per user per week")
    table(pd.DataFrame(c["dayBehaviourChange"]).round(3), "day-behaviour")
    note("Descriptive only; repeaters are self-selected. Only 8 weeks of data and no acquisition cohorts.", "warn")

elif page == "Forecast":
    fc = D["forecast"]
    d = fc["delivered"][scope]
    best = next(m for m in fc["comparison"] if m["model"] == fc["chosen"])
    ui.cards(
        ui.card("Forecast, next four weeks", f"{sum(d['forecast']):,.0f}", "night orders", "Delivered, 23 Nov to 20 Dec", "orders", "good", True),
        ui.card("Backtest weekly MAE", f"{best['weeklyMAE']:.1f}", "orders", "All cities model", "moon"),
        ui.card("Backtest MAPE", f"{best['weeklyMAPE']:.2f}%", "", "Optimistic: 10 test points", "return", "warn"),
    )
    fig = go.Figure()
    fig.add_scatter(x=fc["forecastWeeks"], y=d["upper"], line_width=0, showlegend=False, hoverinfo="skip")
    fig.add_scatter(x=fc["forecastWeeks"], y=d["lower"], line_width=0, fill="tonexty", fillcolor="rgba(242,184,91,.28)", name="95% interval")
    fig.add_scatter(x=fc["historyWeeks"], y=d["history"], name="Actual", mode="lines+markers", line_color=T["good"])
    fig.add_scatter(x=fc["forecastWeeks"], y=d["forecast"], name="Forecast", mode="lines+markers", line=dict(color=T["warn"], dash="dash"))
    chart(fig.update_yaxes(rangemode="tozero"), "Delivered night orders per week", "Week (W17–W20 are forecast)", "Orders", 440)
    ui.section("Pricing scenarios, next four weeks")
    names = {"current": "Current mix", "all_free": "All free delivery", "all_paid": "All paid delivery"}
    table([{"scenario": names[k], "night orders": round(v["orders"]), "night CM": lakh(v["nightCm"])}
           for k, v in fc["scenarios"][scope].items()], "scenarios")
    ui.section("Model backtest (all cities)")
    table([{"model": m["model"], "weekly MAE": round(m["weeklyMAE"], 1), "weekly RMSE": round(m["weeklyRMSE"], 1),
            "MAPE %": round(m["weeklyMAPE"], 2), "selected": "✓" if m["model"] == fc["chosen"] else ""} for m in fc["comparison"]], "backtest")
    note("The model was chosen on the same backtests that score it (10 test points), so the error is optimistic. "
         "Scenarios are assumptions based on experiment weeks 13–16.", "warn")

elif page == "12 business questions":
    for q in D["questions"]:
        with st.container(border=True):
            answer = escape(q["answer"].replace("`", ""))
            st.markdown(f'<div class="eyebrow">Question {q["id"]} of {len(D["questions"])}</div>'
                        f'<div style="font:700 1.3rem Georgia,serif;margin:4px 0 10px">{escape(q["question"])}</div>'
                        f'<div class="note" style="font-size:1.12rem;font-weight:600">{answer}</div>', unsafe_allow_html=True)
            table(q["table"], f"q{q['id']:02d}")
            for column, label, text, kind in zip(st.columns(2), ["What it means", "Caveat"],
                                                  [q["takeaway"], q["caveat"]], ["", "warn"]):
                column.markdown(f'<div class="eyebrow">{label}</div>', unsafe_allow_html=True)
                with column:
                    note(text.replace("`", ""), kind)
            with st.expander("View SQL Query", expanded=False):
                st.code(q["sql"], language="sql")

elif page == "Data quality":
    q = D["quality"]
    hit = {i["id"]: i["rowsAffected"] for i in q["issues"]}
    ui.cards(
        ui.card("Raw rows", f"{q['rawRows']:,}", "rows", "Original file, never modified", "orders"),
        ui.card("Duplicates removed", f"{hit['R04'] + hit['R05']:,}", "rows", f"Plus {hit['R06']:,} test rows", "return", "warn"),
        ui.card("Refunds set aside", f"{hit['R07']:,}", "rows", "Linked to their orders", "money"),
        ui.card("Clean orders", f"{q['cleanRows']:,}", "orders", "Delivered and cancelled", "store", "good"),
    )
    ui.section("Cleaning steps")
    table([{"step": i["issue"], "rows affected": i["rowsAffected"], "treatment": i["method"]} for i in q["issues"]], "cleaning")
    ui.section("City spellings")
    table(q["cityVariants"], "cities")
    ui.section(f"{sum(v['status'] == 'pass' for v in q['validationStatus'])} of {len(q['validationStatus'])} build checks passed")
    table(q["validationStatus"], "checks")

else:
    m = D["memo"]
    items = lambda xs, tag: f"<{tag}>" + "".join(f"<li>{escape(x)}</li>" for x in xs) + f"</{tag}>"
    parts = [f'<div class="paper"><div class="eyebrow">Zippto Night Owl · Decision memo · To: Chief Financial Officer</div><h2>{escape(m["decision"])}</h2>',
             "<h4>Evidence</h4>", items([f"{e['title']}. {e['detail']}" for e in m["evidence"]], "ol")]
    for label, key in [("Economics and free delivery", "financialImplications"), ("Cities", "cityImplications"),
                       ("Recommended action", "recommendedAction")]:
        parts.append(f"<h4>{label}</h4><p>{escape(m[key])}</p>")
    parts += ["<h4>Risks and limitations</h4>", items(m["risks"], "ul"), "<h4>Next steps</h4>", items(m["nextSteps"], "ul"), "</div>"]
    st.markdown("".join(parts), unsafe_allow_html=True)
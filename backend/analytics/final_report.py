"""Write the findings document, CFO memo (Markdown and one-page PDF) and data dictionary from computed results."""
from pathlib import Path
from xml.sax.saxutils import escape

import duckdb
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import Paragraph, SimpleDocTemplate

from backend.app import content
from backend.app.content import inr, lakh, pct
from backend.pipeline import config

from .report import OUT, table

FONT_DIRS = ["/usr/share/fonts/truetype/dejavu", "/usr/share/fonts/dejavu", "C:/Windows/Fonts", "/Library/Fonts"]


def memo_markdown(m):
    lines = ["# CFO decision memo: Zippto Night Owl", "",
             f"**To:** Chief Financial Officer  \n**From:** {m['preparedBy'] or 'Not specified'}  \n**Date:** {m['date']}  \n**Re:** Night delivery pilot: go / no-go",
             "", "## Recommendation", "", m["decision"], "", "## Three strongest evidence points", ""]
    lines += [f"{i}. **{e['title']}.** {e['detail']}" for i, e in enumerate(m["evidence"], 1)]
    for title, key in [("Night delivery economics and free delivery", "financialImplications"), ("Cities", "cityImplications")]:
        lines += ["", f"## {title}", "", m[key]]
    lines += ["", "## Risks and limitations", ""] + [f"- {r}" for r in m["risks"]]
    lines += ["", "## Next steps", "", m["recommendedAction"], ""] + [f"{i}. {s}" for i, s in enumerate(m["nextSteps"], 1)]
    return "\n".join(lines) + "\n"


def memo_pdf(m, path):
    folder = next((Path(d) for d in FONT_DIRS if (Path(d) / "DejaVuSans.ttf").exists()), None)
    if folder:
        pdfmetrics.registerFont(TTFont("Body", folder / "DejaVuSans.ttf"))
        pdfmetrics.registerFont(TTFont("Bold", folder / "DejaVuSans-Bold.ttf"))
        clean = lambda t: escape(t)
        body_font, bold_font = "Body", "Bold"
    else:                                   # built-in fonts have no rupee or minus glyph
        clean = lambda t: escape(t.replace("₹", "Rs ").replace("−", "-"))
        body_font, bold_font = "Helvetica", "Helvetica-Bold"
    body = ParagraphStyle("b", fontName=body_font, fontSize=8.6, leading=11.6, spaceAfter=2)
    head = ParagraphStyle("h", parent=body, fontName=bold_font, fontSize=9.6, spaceBefore=6, spaceAfter=3)
    title = ParagraphStyle("t", parent=body, fontName=bold_font, fontSize=14, leading=18, spaceAfter=4)
    big = ParagraphStyle("d", parent=body, fontName=bold_font, fontSize=10, leading=13.5)
    bullet = ParagraphStyle("u", parent=body, leftIndent=10, bulletIndent=0)
    P = lambda t, s=body, **kw: Paragraph(clean(t), s, **kw)
    story = [P("CFO decision memo: Zippto Night Owl", title),
             P(f"To: Chief Financial Officer   |   From: {m['preparedBy'] or 'Not specified'}   |   Date: {m['date']}"),
             P("Recommendation", head), P(m["decision"], big), P("Evidence", head)]
    story += [P(f"{e['title']}. {e['detail']}", bullet, bulletText=f"{i}.") for i, e in enumerate(m["evidence"], 1)]
    story += [P("Night economics and free delivery", head), P(m["financialImplications"]),
              P("Cities", head), P(m["cityImplications"]), P("Risks and limitations", head)]
    story += [P(r, bullet, bulletText="•") for r in m["risks"]]
    story += [P("Next steps", head), P(m["recommendedAction"])]
    story += [P(s, bullet, bulletText=f"{i}.") for i, s in enumerate(m["nextSteps"], 1)]
    SimpleDocTemplate(str(path), pagesize=A4, leftMargin=17 * mm, rightMargin=17 * mm, topMargin=14 * mm,
                      bottomMargin=14 * mm, title="Zippto Night Owl CFO memo").build(story)


def findings(a, results):
    exp = a["experiment"]["all"]
    r = content.by_key(exp)
    seg = {x["segment"]: x for x in results["segment"].to_dict("records")}
    c, fc = a["customers"], a["forecast"]
    value = lambda x, f: {"currency": inr(x, 2), "percent": f"{x:.2f}%", "decimal": f"{x:.4f}"}.get(f, f"{x:,.2f}")
    ptext = lambda p: "<0.001" if p < 0.001 else f"{p:.3f}"
    effects = table(["Metric", "Role", "Control", "Free", "Difference (95% CI)", "Lift (95% CI)", "p (Holm)"], [(
        x["metric"], x["role"], value(x["control"], x["format"]), value(x["treatment"], x["format"]),
        f"{value(x['diff'], x['format'])} ({value(x['diffCiLow'], x['format'])} to {value(x['diffCiHigh'], x['format'])})",
        "n/a" if x["liftPct"] is None else f"{x['liftPct']:+.1f}% ({x['ciLow']:.1f} to {x['ciHigh']:.1f})",
        ptext(x["pAdjusted"])) for x in exp["results"]])
    week = table(["Week", "Control", "Free", "Lift", "Difference 95% CI"], [(
        w["week"], f"{w['control']:.4f}", f"{w['treatment']:.4f}", pct(w["liftPct"]),
        f"{w['diffCiLow']:.4f} to {w['diffCiHigh']:.4f}") for w in exp["weekly"]])
    bal = table(["Covariate", "Control", "Free", "Std. difference"], [
        (b["covariate"], f"{b['control']:.3f}", f"{b['treatment']:.3f}", f"{b['standardisedDiff']:.3f}") for b in exp["balance"]])
    policy = table(["Scope", "All free: 8-week night CM", "All paid: 8-week night CM (95% CI)", "Paid, weeks 13–16", "Paid orders / store-night", "Break-even"], [(
        s if s != "all" else "All cities", lakh(e["policy"]["free_delivery"]["nightCm"]),
        f"{lakh(e['policy']['control']['nightCm'])} ({lakh(e['policy']['control']['ciLow'])} to {lakh(e['policy']['control']['ciHigh'])})",
        lakh(e["latePolicy"]["control"]["nightCm"]), f"{e['policy']['control']['ordersPerStoreNight']:.1f}",
        f"{e['policy']['control']['breakEvenOrdersPerStoreNight']:.1f}") for s, e in a["experiment"].items()])
    segments = table(["Segment", "Customers", "Share", "Night orders", "Night CM before store", "Night CM after store", "Day CM"], [(
        s["segment"], f"{s['customers']:,}", f"{s['share']:.1f}%", f"{s['nightOrdersPerCustomer']:.2f}",
        inr(s["nightCmPerCustomer"], 2), inr(s["nightCmAfterStorePerCustomer"], 2), inr(s["dayCmPerCustomer"], 2)) for s in c["segments"]])
    change = table(["Group", "Users", "Day orders/user/week before", "After"], [(
        g["group"], f"{g['users']:,}", f"{g['preDayOrdersPerWeek']:.3f}", f"{g['postDayOrdersPerWeek']:.3f}") for g in c["dayBehaviourChange"]])
    cohorts = table(["First night week", "Customers"] + [f"+{k} wk" for k in range(1, 8)], [
        [x["cohort"], f"{x['size']:,}"] + [f"{x['retained'][k]:.1f}%" if k < len(x["retained"]) else "—" for k in range(1, 8)] for x in c["cohorts"]])
    models = table(["Model", "Weekly MAE", "RMSE", "MAPE", "WAPE", "Daily MAE", "Daily RMSE", "95% coverage"], [(
        m["model"] + (" (selected)" if m["model"] == fc["chosen"] else ""), f"{m['weeklyMAE']:.1f}", f"{m['weeklyRMSE']:.1f}",
        f"{m['weeklyMAPE']:.2f}%", f"{m['weeklyWAPE']:.2f}%", f"{m['dailyMAE']:.1f}", f"{m['dailyRMSE']:.1f}", f"{m['coveragePct']:.0f}%") for m in fc["comparison"]])
    city_fc = table(["Scope"] + fc["forecastWeeks"] + ["4-week total", "Backtest MAPE"], [
        [k if k != "all" else "All cities"] + [f"{v:,.0f} ({lo:,.0f}–{hi:,.0f})" for v, lo, hi in zip(d["forecast"], d["lower"], d["upper"])]
        + [f"{sum(d['forecast']):,.0f}", f"{(fc['cityScores'][k] if k != 'all' else next(m for m in fc['comparison'] if m['model'] == fc['chosen']))['weeklyMAPE']:.2f}%"]
        for k, d in fc["delivered"].items()])
    placed = ", ".join(f"{w} {v:,.0f}" for w, v in zip(fc["forecastWeeks"], fc["placed"]["all"]["forecast"]))
    scen = table(["Scope", "Scenario", "Delivered night orders", "Night CM after store cost"], [
        (k if k != "all" else "All cities", n.replace("_", " "), f"{v['orders']:,.0f}", lakh(v["nightCm"]))
        for k, s in fc["scenarios"].items() for n, v in s.items()])
    return f"""# Results and findings

Generated from the computed results by `python -m backend.build`. Unit economics detail: `phase3_report.md`. The 12 answers: `business_questions.md`. Recommendation: `cfo_memo.md`.

## Headline
- Night contribution margin, 28 Sep–22 Nov: {inr(float(seg['night']['contribution_margin']))} ({inr(float(seg['night']['cm_per_order']), 2)} per order); day {inr(float(seg['day']['cm_per_order']), 2)} per order.
- Free delivery: night orders per user {r['night_orders']['liftPct']:+.1f}%, night CM per user {inr(r['night_cm']['diff'], 2)}.

## Experiment

Sample ratio: {exp['srm']['control']:,} control, {exp['srm']['freeDelivery']:,} free; chi-square p = {exp['srm']['pValue']:.3f}.

### Balance on pre-assignment covariates
{bal}

### Effects (intention to treat, all 42,000 users)
Primary and decision metrics are unadjusted; the rest are Holm-adjusted. Intervals are unadjusted, so a CI can exclude zero while the adjusted p exceeds 0.05 (all-day CM). AOV and "among night customers" rows are conditional and not causal.

{effects}

**Statistical and practical significance.** The order lift is statistically clear but far below the {exp['policy']['breakEvenLiftPct']:.0f}% needed to pay for the waived fee. Night conversion shows no detectable change, so the lift comes from existing night users ordering more.

**CUPED.** Pre-launch delivered orders are a valid covariate, but the correlation with night outcomes is near zero:

{table(['Metric', 'Correlation', 'Variance reduction', 'Adjusted difference (95% CI)'], [(x['metric'], f"{x['correlation']:.3f}", f"{x['varianceReductionPct']:.2f}%", f"{x['adjustedDiff']:.4f} ({x['adjustedCiLow']:.4f} to {x['adjustedCiHigh']:.4f})") for x in exp['cuped']])}

### Week by week and novelty
{week}

{content.novelty_text(exp)}

### Night economics under each pricing policy
{content.economics_text(exp)}

{policy}

These policy figures scale each arm to all assigned users. They assume no spillover between arms and unchanged behaviour at full rollout. City rows are exploratory.

## Customers
{c['uniqueNightCustomers']:,} night customers; {c['nightRepeatRate']:.2f}% placed two or more night orders; {c['ordersPerNightCustomer']:.2f} night orders each; {c['daytimeOrderingShare']:.1f}% also ordered by day.

{segments}

{c['contribution']['negativeAfterStorePct']:.1f}% of night customers have negative night contribution after store cost ({c['contribution']['negativeBeforeStorePct']:.1f}% before it). The top tenth give {c['contribution']['topDecileSharePct']:.1f}% of night contribution before store cost.

### Night-to-day behaviour
{change}

Day ordering barely moved for adopters or non-adopters. This is descriptive (adopters choose themselves); the randomised comparison of day orders above also shows no detectable change.

### Retention by first night-order week
{cohorts}

No acquisition cohorts exist (everyone signed up before the data) and nothing beyond 8 weeks is known.

## Forecast (23 November–20 December 2026)

Target: delivered night orders. Rolling-origin backtests with origins after 4, 5, 6 and 7 weeks, {fc['comparison'][0]['evaluations']} week-ahead evaluations.

{models}

The selected model was chosen on the same backtests that score it, so its error is optimistic, and its margin over the seasonal-naive baseline rests on few origins. Coverage of 100% on so few points suggests wide intervals rather than proven calibration.

{city_fc}

Placed orders (supporting context, including cancellations): {placed}.

### Pricing scenarios
Volume is rescaled using arm rates from weeks 13–16. Unit margin is each arm's observed average. These are assumptions, not fitted forecasts.

{scen}
"""


def data_dictionary(db_path=config.DB_PATH):
    meaning = {
        "raw.orders": "Source orders as text, plus raw_row_number", "clean.orders": "One row per real order (delivered or cancelled)",
        "clean.refunds": "One row per refunded order, with the original order's segment", "mart.orders": "Orders with refund, arm and unit cost inputs",
        "mart.store_night": "Every eligible store-night", "mart.experiment_user": "Every assigned user",
        "audit.rejects": "Removed raw rows with reason", "audit.cleaning_log": "Impact of each rule",
        "audit.validation": "Build-time checks", "audit.manifest": "Source file hashes"}
    notes = {
        "created_at_ist": "Order time in IST", "is_night": "00:00 to before 04:00 IST", "post_launch": "On or after 28 Sep 2026",
        "week_number": "Week 1 starts 3 Aug; launch is week 9", "gmv": "Rupees, before discount", "discount": "Rupees",
        "delivery_fee": "Rupees charged", "refund_amount": "Positive rupees refunded", "rider_cost": "By IST hour; 0 unless delivered",
        "packaging_cost": "7 if delivered, else 0", "store_cost": "2,300 per store-night", "unallocated_cost": "Store cost of a night with no delivered order",
        "experiment_group": "free_delivery or control", "city": "Canonical city", "city_raw": "City as supplied",
        "source_system": "app (IST) or legacy_pos (UTC)", "status": "DELIVERED, CANCELLED or REFUNDED", "order_id": "Order key; refunds add -R",
        "promised_minutes": "Delivery promise", "delivered_minutes": "Actual; blank unless delivered", "night_enabled": "Store open at night",
        "raw_copies": "Raw rows with this order_id", "source_systems_seen": "Sources among the copies"}
    con = duckdb.connect(str(db_path), read_only=True)
    out = ["# Data dictionary", "", "DuckDB warehouse `data/warehouse.duckdb`. Raw source files are described in `dataset_audit.md`."]
    for schema, name in con.execute("select table_schema, table_name from information_schema.tables order by 1, 2").fetchall():
        full = f"{schema}.{name}"
        cols = con.execute(f"describe {full}").fetchall()
        out += ["", f"## `{full}`", "", meaning.get(full, "Typed or source copy of the matching input file") + ".", "",
                table(["Column", "Type", "Meaning"], [(c[0], c[1], notes.get(c[0], "")) for c in cols])]
    con.close()
    return "\n".join(out) + "\n"


def write(artifacts, results):
    memo = content.memo(artifacts, results)
    (OUT / "results_and_findings.md").write_text(findings(artifacts, results), encoding="utf-8")
    (OUT / "cfo_memo.md").write_text(memo_markdown(memo), encoding="utf-8")
    memo_pdf(memo, OUT / "cfo_memo.pdf")
    (OUT / "data_dictionary.md").write_text(data_dictionary(), encoding="utf-8")

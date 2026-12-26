"""Data quality, business questions, experiment, customers and forecast responses."""
import pandas as pd

from backend.analytics import customers, report
from backend.analytics.run import SQL, run_queries

from . import content
from .dashboard import rows


def data_quality(cur):
    log = {r["rule_id"]: r for r in rows(cur, "select * from audit.cleaning_log")}
    raw = rows(cur, "select count(*) n from raw.orders")[0]["n"]
    clean = rows(cur, "select count(*) n from clean.orders")[0]["n"]
    promo = rows(cur, "select count(*) n from raw.orders where promo_code = ''")[0]["n"]
    minutes = rows(cur, "select count(*) n from raw.orders where delivered_minutes = ''")[0]["n"]
    issues = []
    for rule, category, method in [
            ("R04", "duplicates", "Keep one row"), ("R05", "duplicates", "Keep the app copy"),
            ("R06", "test", "Remove after deduplication"), ("R02", "timestamp", "UTC to IST (+05:30)"),
            ("R03", "city", "Map to four cities"), ("R07", "refund", "Move to a refunds table linked by id"),
            ("F01", "refund", "Keep and flag")]:
        r = log[rule]
        before = r["order_rows_after"] + r["rows_removed"] if rule != "R07" else r["order_rows_after"] + r["rows_affected"]
        issues.append(dict(id=rule, issue=r["rule"], category=category, rowsAffected=r["rows_affected"],
                           method=method, before=before, after=r["order_rows_after"]))
    for key, label, n in [("M1", "Blank promo_code (means no promo)", promo),
                          ("M2", "Blank delivered_minutes (cancelled and refund rows)", minutes)]:
        issues.append(dict(id=key, issue=label, category="missing", rowsAffected=n, method="Expected blank; kept",
                           before=raw, after=raw))
    variants = rows(cur, """
        with m as (select distinct city_raw, city from clean.orders)
        select r.city as raw, m.city as canonical, count(*) as "rows"
        from raw.orders r join m on m.city_raw = r.city group by 1, 2 order by 2, 3 desc""")
    for v in variants:
        v["raw"] = v["raw"].replace(" ", "␠")
    utc = rows(cur, "select count(*) n from raw.orders where source_system = 'legacy_pos'")[0]["n"]
    checks = rows(cur, "select check_name, passed from audit.validation")
    return dict(rawRows=raw, cleanRows=clean, issues=issues, cityVariants=variants,
                timestampCorrections=[dict(field="created_at (legacy_pos)", sourceTz="UTC", targetTz="IST", rows=utc)],
                validationStatus=[dict(check=c["check_name"], status="pass" if c["passed"] else "fail") for c in checks],
                methodology=["Raw rows are read from the original ZIP and never modified.",
                             "Deduplicate on order_id, then remove test orders.",
                             "Refunds are stored separately and take the original order's date, segment and city.",
                             "Clean rows count orders (delivered and cancelled); refunds and rejects are held separately."])


CHARTS = {"q02": ("city", "net_gmv"), "q04": ("segment", "average_order_value"), "q05": ("segment", "on_time_pct"),
          "q06": ("segment", "cm_per_order"), "q07": ("city", "cm_per_night_order"),
          "q09": ("segment", "refund_rate_pct"), "q12": ("experiment_group", "night_orders_per_assigned_user")}


def business_questions(cur):
    """Fixed definitions: global filters never apply (decision A13)."""
    results = run_queries(cur)
    text = report.question_text(results)
    out = []
    for i in range(1, 13):
        key = f"q{i:02d}"
        frame = results[key]
        chart = None
        if key in CHARTS:
            label, value = CHARTS[key]
            chart = dict(type="bar", data=[dict(label=str(a), value=round(float(b), 4)) for a, b in zip(frame[label], frame[value])])
        cell = lambda v: v if isinstance(v, str) else (round(float(v), 4) if float(v) % 1 else int(v))
        out.append(dict(id=i, answer=text[key][0].replace("`", ""), interpretation=content.INTERPRETATIONS[i], caveats=text[key][1].replace("`", ""),
                        sql=(SQL / "questions" / f"{key}.sql").read_text(), resultColumns=list(frame.columns),
                        resultRows=[[cell(v) for v in row] for row in frame.itertuples(index=False)], chart=chart))
    return out


def experiment(artifacts, city):
    e = artifacts["experiment"][city or "all"]
    p, late = e["policy"], e["latePolicy"]
    results = [{**{k: r[k] for k in ["format", "role", "control", "treatment", "diff", "diffCiLow", "diffCiHigh", "liftPct",
                                     "ciLow", "ciHigh", "significant"]},
                "metric": r["metric"], "pValue": r["pAdjusted"]} for r in e["results"]]
    srm = e["srm"]
    notes = [f"Sample ratio check: {srm['control']:,} control and {srm['freeDelivery']:,} free delivery, chi-square p = {srm['pValue']:.2f}.",
             "Intention to treat: every assigned user counts, including those with no orders.",
             "Primary metric: night orders per user. Decision metric: night contribution per user. Other p-values are Holm-adjusted; "
             "a relative interval and an adjusted p-value can disagree at the margin.",
             "AOV and metrics 'among night customers' condition on behaviour after assignment and are descriptive only.",
             "CUPED (pre-launch orders) is valid but barely changes night metrics (correlation about 0.01, since no one could order at night before launch)."]
    if city:
        notes.append("City results are exploratory subgroups.")
    return dict(scope=e["scope"], arms=e["arms"], results=results, balance=e["balance"],
                weekly=[dict(week=w["week"], control=round(w["controlConversion"], 3), treatment=round(w["treatmentConversion"], 3))
                        for w in e["weekly"]],
                weeklyEffects=[{k: w[k] for k in ["week", "control", "treatment", "diff", "diffCiLow", "diffCiHigh", "liftPct", "pValue"]}
                               for w in e["weekly"]],
                noveltyAssessment=content.novelty_text(e), economics=content.economics_text(e),
                policies=[dict(policy=label, nightCm=p[a]["nightCm"], ciLow=p[a]["ciLow"], ciHigh=p[a]["ciHigh"],
                               lateNightCm=late[a]["nightCm"])
                          for a, label in [("free_delivery", "Everyone free delivery"), ("control", "Everyone pays")]],
                notes=notes)


LIMITATIONS = ["Only 8 post-launch weeks: no long-run retention or lifetime value.",
               "All users signed up before the data starts, so there are no acquisition cohorts.",
               "Cohorts are by week of first night order; later cohorts have shorter follow-up.",
               "Repeaters are self-selected: segment differences are not effects of night delivery.",
               "Week, hour and date filters do not apply to customer histories."]


def customer_page(users, orders, city, group):
    out = customers.summarise(users, orders, city, group)
    if out is None:
        out = dict(uniqueNightCustomers=0, nightRepeatRate=None, ordersPerNightCustomer=None, daytimeOrderingShare=None,
                   repeatSplit=[], frequency=[], daytimeBehaviour=[], cohortRetention=[], cohorts=[], segments=[],
                   dayBehaviourChange=[], contribution=None)
    return {**out, "limitations": LIMITATIONS}


def forecast(artifacts, city):
    f = artifacts["forecast"]
    scope = city or "all"
    d = f["delivered"][scope]
    series = [dict(week=w, actual=v, forecast=None, lower=None, upper=None) for w, v in zip(f["historyWeeks"], d["history"])]
    series += [dict(week=w, actual=None, forecast=v, lower=lo, upper=hi)
               for w, v, lo, hi in zip(f["forecastWeeks"], d["forecast"], d["lower"], d["upper"])]
    s = next(m for m in f["comparison"] if m["model"] == f["chosen"]) if city is None else f["cityScores"][city]
    base = next(m for m in f["comparison"] if m["model"].startswith("Seasonal naive"))
    evaluation = [("Weekly MAE (orders)", s["weeklyMAE"]), ("Weekly RMSE (orders)", s["weeklyRMSE"]),
                  ("Weekly MAPE %", s["weeklyMAPE"]), ("Weekly WAPE %", s["weeklyWAPE"]), ("Daily MAE (orders)", s["dailyMAE"]),
                  ("Daily RMSE (orders)", s["dailyRMSE"]), ("95% interval coverage %", s["coveragePct"]),
                  ("Backtest week-forecasts", s["evaluations"])]
    if city is None:
        evaluation.append(("Baseline weekly MAE (seasonal naive)", base["weeklyMAE"]))
    names = {"current": "Current treatment mix", "all_free": "All free delivery", "all_paid": "All paid delivery"}
    return dict(
        scope=scope, series=series,
        cities=[dict(city=c, history=v["history"][-1], forecast=round(v["forecast"][0], 1))
                for c, v in f["delivered"].items() if c != "all" and (city is None or c == city)],
        methodology=(f"Daily delivered night orders, 28 Sep–22 Nov 2026 (56 days). {f['chosen']} had the lowest weekly error of "
                     f"{len(f['comparison'])} models in rolling-origin backtests and was chosen on those same backtests, so its "
                     "error is optimistic. Forecast covers 23 Nov–20 Dec. Intervals are 95%, from week-to-week variation. City "
                     "forecasts are scaled to add up to the total. No holiday or yearly seasonality can be estimated. Free/paid "
                     "scenarios rescale by experiment rates from weeks 13–16 and are assumptions, not fitted forecasts."),
        evaluation=[dict(metric=k, value=round(float(v), 2)) for k, v in evaluation],
        models=[dict(model=m["model"], weeklyMae=m["weeklyMAE"], weeklyRmse=m["weeklyRMSE"], weeklyMape=m["weeklyMAPE"],
                     coveragePct=m["coveragePct"], selected=m["model"] == f["chosen"]) for m in f["comparison"]],
        scenarios=[dict(scenario=names[k], orders=v["orders"], lower=sum(v["lower"]), upper=sum(v["upper"]),
                        nightCm=v["nightCm"]) for k, v in f["scenarios"][scope].items()],
        placed=[dict(week=w, delivered=a, placed=b) for w, a, b in
                zip(f["forecastWeeks"], d["forecast"], f["placed"][scope]["forecast"])])

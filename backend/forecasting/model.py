"""Four-week night demand forecast from 56 days of history, with rolling-origin backtests."""
import warnings

import numpy as np
import pandas as pd
import statsmodels.api as sm
from scipy import stats
from statsmodels.tsa.holtwinters import ExponentialSmoothing

from backend.pipeline import config

FIRST, LAST = pd.Timestamp(config.LAUNCH), pd.Timestamp(config.DATA_END)
ORIGINS = [28, 35, 42, 49]        # training days; horizons are the whole weeks that remain (max 4)
CITIES = ["Bengaluru", "Gurugram", "Hyderabad", "Mumbai"]
HORIZON = 28


def naive_week(y, h):
    """Baseline: repeat the last observed week."""
    return np.resize(y[-7:], h)


def mean_four_weeks(y, h):
    return np.resize(y[-28:].reshape(-1, 7).mean(axis=0), h)


def flat_mean(y, h):
    return np.full(h, y[-14:].mean())


def damped_trend(y, h):
    fit = ExponentialSmoothing(y, trend="add", damped_trend=True, seasonal="add", seasonal_periods=7,
                               initialization_method="estimated").fit()
    return np.clip(fit.forecast(h), 0, None)


def poisson_trend(y, h):
    """Poisson regression on log(day index) with weekday effects."""
    def design(idx):
        dummies = np.column_stack([(idx % 7 == d).astype(float) for d in range(1, 7)])
        return np.column_stack([np.ones(len(idx)), np.log1p(idx), dummies])
    fit = sm.GLM(y, design(np.arange(len(y))), family=sm.families.Poisson()).fit()
    return fit.predict(design(np.arange(len(y), len(y) + h)))


MODELS = {"Seasonal naive (last week)": naive_week, "Mean of last 4 weeks by weekday": mean_four_weeks,
          "Flat mean of last 2 weeks": flat_mean, "Damped-trend exponential smoothing": damped_trend,
          "Poisson log-trend with weekday": poisson_trend}
BASELINE = "Seasonal naive (last week)"


def daily_series(orders, placed=False):
    """orders: frame with city, order_date_ist, is_night, status. Returns days x cities."""
    o = orders[orders.is_night & (pd.to_datetime(orders.order_date_ist) >= FIRST)]
    if not placed:
        o = o[o.status == "DELIVERED"]
    t = o.groupby([pd.to_datetime(o.order_date_ist), "city"]).size().unstack(fill_value=0)
    return t.reindex(pd.date_range(FIRST, LAST), fill_value=0)[CITIES]


def predict(model, y, h):
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        return np.asarray(MODELS[model](np.asarray(y, float), h), float)


def interval(train, point_weekly):
    """Random-walk weekly uncertainty estimated only from the training window (95%)."""
    weeks = np.asarray(train, float).reshape(-1, 7).sum(axis=1)
    sd = np.std(np.diff(np.log(weeks)), ddof=1) if len(weeks) > 2 else 0.1
    sd = max(sd, 1 / np.sqrt(weeks[-1]))                       # never tighter than counting noise
    half = stats.t.ppf(0.975, max(len(weeks) - 2, 1)) * sd * np.sqrt(np.arange(1, len(point_weekly) + 1))
    return point_weekly * np.exp(-half), point_weekly * np.exp(half)


def backtest(y, model):
    daily, weekly = [], []
    for origin in ORIGINS:
        h = min(HORIZON, len(y) - origin) // 7 * 7
        fc = predict(model, y[:origin], h)
        actual = y[origin:origin + h]
        daily += list(zip(actual, fc))
        wa, wf = actual.reshape(-1, 7).sum(axis=1), fc.reshape(-1, 7).sum(axis=1)
        lo, hi = interval(y[:origin], wf)
        weekly += [dict(origin=origin // 7 + 8, horizon=k + 1, actual=float(wa[k]), forecast=float(wf[k]),
                        covered=bool(lo[k] <= wa[k] <= hi[k])) for k in range(len(wa))]
    return np.array(daily, float), pd.DataFrame(weekly)


def scores(y, model):
    daily, w = backtest(y, model)
    err, derr = w.forecast - w.actual, daily[:, 1] - daily[:, 0]
    return dict(model=model, weeklyMAE=float(err.abs().mean()), weeklyRMSE=float(np.sqrt((err ** 2).mean())),
                weeklyMAPE=float(100 * (err.abs() / w.actual).mean()),
                weeklyWAPE=float(100 * err.abs().sum() / w.actual.sum()), bias=float(err.mean()),
                dailyMAE=float(np.abs(derr).mean()), dailyRMSE=float(np.sqrt((derr ** 2).mean())),
                coveragePct=float(100 * w.covered.mean()), evaluations=int(len(w)),
                byHorizon={int(k): float((g.forecast - g.actual).abs().mean()) for k, g in w.groupby("horizon")})


def week_labels():
    return [f"W{n}" for n in range(9, 17)], [f"W{n}" for n in range(17, 21)]


def forecast(delivered_daily, placed_daily):
    """delivered_daily/placed_daily: days x city frames. Model chosen on total delivered weekly MAE."""
    total = delivered_daily.sum(axis=1).to_numpy(float)
    comparison = [scores(total, m) for m in MODELS]
    chosen = min(comparison, key=lambda s: s["weeklyMAE"])["model"]
    hist_w, future_w = week_labels()

    def run(frame):
        series = {"all": frame.sum(axis=1).to_numpy(float)}
        series |= {c: frame[c].to_numpy(float) for c in CITIES}
        points = {k: predict(chosen, v, HORIZON).reshape(4, 7).sum(axis=1) for k, v in series.items()}
        parts = np.sum([points[c] for c in CITIES], axis=0)
        for c in CITIES:                                      # reconcile cities to the total
            points[c] = points[c] * points["all"] / parts
        out = {}
        for k, v in series.items():
            lo, hi = interval(v, points[k])
            out[k] = dict(history=v.reshape(8, 7).sum(axis=1).tolist(), forecast=points[k].tolist(),
                          lower=lo.tolist(), upper=hi.tolist())
        return out

    city_scores = {c: scores(delivered_daily[c].to_numpy(float), chosen) for c in CITIES}
    return dict(chosen=chosen, comparison=comparison, cityScores=city_scores, historyWeeks=hist_w,
                forecastWeeks=future_w, delivered=run(delivered_daily), placed=run(placed_daily),
                startDate=str((LAST + pd.Timedelta(days=1)).date()),
                endDate=str((LAST + pd.Timedelta(days=28)).date()))


def scenarios(fc, experiment_by_scope, orders):
    """Current mix = the model. All-free / all-paid rescale it by weeks 13-16 experiment rates (assumption)."""
    out = {}
    stores_cost = {"all": 16, **{c: 4 for c in CITIES}}
    night = orders[(orders.segment == "night") & orders.post_launch]
    for scope, d in fc["delivered"].items():
        exp = experiment_by_scope["all"]                      # pooled ratio: city ratios are noisy
        late = [w for w in exp["weekly"] if int(w["week"][1:]) >= 13]      # after the novelty fade
        t, c = (float(np.mean([w[k] for w in late])) for k in ["treatment", "control"])
        share = exp["srm"]["freeDelivery"] / (exp["srm"]["freeDelivery"] + exp["srm"]["control"])
        blended = share * t + (1 - share) * c
        n = night if scope == "all" else night[night.city == scope]
        unit = {"current": float(n.unit_cm.mean()),
                "all_free": float(n[n.experiment_group == "free_delivery"].unit_cm.mean()),
                "all_paid": float(n[n.experiment_group == "control"].unit_cm.mean())}
        ratio = {"current": 1.0, "all_free": t / blended, "all_paid": c / blended}
        cost = 2300.0 * stores_cost[scope] * HORIZON
        out[scope] = {}
        for name, r in ratio.items():
            weeks = [v * r for v in d["forecast"]]
            out[scope][name] = dict(
                weekly=weeks, lower=[v * r for v in d["lower"]], upper=[v * r for v in d["upper"]],
                orders=float(sum(weeks)), unitCmBeforeStore=unit[name], storeCost=cost,
                nightCm=float(sum(weeks) * unit[name] - cost))
    return out

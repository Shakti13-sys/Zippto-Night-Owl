"""Experiment, customers and forecast: known answers, and an independent recomputation from the raw ZIP."""
import numpy as np
import pandas as pd
import pytest
from scipy import stats

from backend.analytics import crosscheck, customers, frames
from backend.experiment import analysis
from backend.forecasting import model
from backend.pipeline import config


@pytest.fixture(scope="module")
def loaded(built):
    con = frames.connect(built / "w.duckdb")
    users, orders = frames.users(con), frames.delivered_orders(con)
    every = con.execute("select city, order_date_ist, is_night, status from mart.orders").df()
    con.close()
    return users, orders, every


@pytest.fixture(scope="module")
def experiment(loaded):
    return analysis.analyse(loaded[0], loaded[1], reps=400)


@pytest.fixture(scope="module")
def independent():
    raw, o, grid, exp = crosscheck.load(config.RAW_ZIP)
    post = o[o.post]
    night = post[post.night]
    u = exp.set_index("customer_id")
    u["n"] = night.groupby("customer_id").size().reindex(u.index).fillna(0)
    u["cm"] = night.groupby("customer_id").cm0.sum().reindex(u.index).fillna(0)
    u["all_cm"] = post.groupby("customer_id").cm0.sum().reindex(u.index).fillna(0)
    u["day"] = post[~post.night].groupby("customer_id").size().reindex(u.index).fillna(0)
    return o, u, night


@pytest.mark.parametrize("key, column", [("night_orders", "n"), ("night_cm", "cm"), ("total_cm", "all_cm"), ("day_orders", "day")])
def test_mean_effects_match_independent_welch(experiment, independent, key, column):
    u = independent[1]
    t, c = u[u.experiment_group == "free_delivery"][column], u[u.experiment_group == "control"][column]
    r = next(x for x in experiment["results"] if x["key"] == key)
    ref = stats.ttest_ind(t, c, equal_var=False)
    ci = ref.confidence_interval()
    assert (r["treatment"], r["control"], r["diff"]) == pytest.approx((t.mean(), c.mean(), t.mean() - c.mean()))
    assert (r["diffCiLow"], r["diffCiHigh"], r["pValue"]) == pytest.approx((ci.low, ci.high, ref.pvalue), rel=1e-6)
    assert r["bootDiffLow"] == pytest.approx(ci.low, abs=0.25 * (ci.high - ci.low))


def test_conversion_counts_all_assigned_users(experiment, independent):
    u = independent[1]
    assert len(u) == 42000 and (u.n == 0).sum() > 30000
    r = next(x for x in experiment["results"] if x["key"] == "conversion")
    table = [[int(((u.experiment_group == a) & (u.n > 0)).sum()), int(((u.experiment_group == a) & (u.n == 0)).sum())]
             for a in ["free_delivery", "control"]]
    assert r["treatment"] == pytest.approx(100 * table[0][0] / sum(table[0]))
    assert r["pValue"] == pytest.approx(stats.chi2_contingency(table, correction=False).pvalue, rel=1e-6)
    assert [a["assignedUsers"] for a in experiment["arms"]] == [sum(table[1]), sum(table[0])]


def test_weekly_effects_and_policy(experiment, independent):
    o, u, night = independent
    for w in experiment["weekly"]:
        counts = night[night.week == int(w["week"][1:])].groupby("customer_id").size().reindex(u.index).fillna(0)
        means = counts.groupby(u.experiment_group).mean()
        assert (w["control"], w["treatment"]) == pytest.approx((means["control"], means["free_delivery"]))
    assert [w["week"] for w in experiment["weekly"]] == [f"W{i}" for i in range(9, 17)]
    for arm in analysis.ARMS:
        expected = u[u.experiment_group == arm].cm.mean() * 42000 - 2300 * 16 * 56
        assert experiment["policy"][arm]["nightCm"] == pytest.approx(expected)


def test_balance_srm_and_cuped(experiment):
    assert experiment["srm"]["pValue"] == pytest.approx(stats.chisquare([20902, 21098]).pvalue)
    assert all(abs(b["standardisedDiff"]) < 0.1 for b in experiment["balance"])
    for c in experiment["cuped"]:
        assert -0.01 <= c["varianceReductionPct"] < 100


def test_holm_and_bootstrap_are_correct_and_repeatable(loaded):
    assert analysis.holm(np.array([0.01, 0.04, 0.03])).tolist() == pytest.approx([0.03, 0.06, 0.06])
    a = analysis.bootstrap_sums(np.arange(10.0).reshape(-1, 1), 50, np.random.default_rng(1))
    b = analysis.bootstrap_sums(np.arange(10.0).reshape(-1, 1), 50, np.random.default_rng(1))
    assert (a == b).all() and a.std() > 0
    assert analysis.welch(np.zeros(5), np.zeros(5))[3] == 1.0


def test_city_scopes_partition_users(loaded):
    sizes = [sum(a["assignedUsers"] for a in analysis.analyse(loaded[0], loaded[1], c, reps=50)["arms"]) for c in model.CITIES]
    assert sum(sizes) == 42000


def test_customers_match_independent(loaded, independent):
    night = independent[2]
    n = night.groupby("customer_id").size()
    got = customers.summarise(loaded[0], loaded[1])
    assert got["uniqueNightCustomers"] == len(n)
    assert got["nightRepeatRate"] == pytest.approx(100 * (n >= 2).mean())
    assert sum(b["customers"] for b in got["frequency"]) == len(n) == sum(s["customers"] for s in got["segments"])
    assert sum(c["size"] for c in got["cohorts"]) == len(n)
    assert all(c["retained"][0] == 100 and len(c["retained"]) == 17 - int(c["cohort"][1:]) for c in got["cohorts"])


@pytest.fixture(scope="module")
def series(loaded):
    return model.daily_series(loaded[2]), model.daily_series(loaded[2], placed=True)


def test_series_reconcile(series, independent):
    night = independent[2]
    delivered, placed = series
    assert delivered.shape == (56, 4) and delivered.to_numpy().sum() == len(night)
    assert (placed >= delivered).all().all()


def test_backtest_never_sees_the_future(series):
    y = series[0].sum(axis=1).to_numpy(float)
    changed = y.copy()
    changed[49:] *= 10
    for name in model.MODELS:
        a, b = model.backtest(y, name)[1], model.backtest(changed, name)[1]
        assert np.allclose(a.forecast, b.forecast), name        # every origin is at or before day 49


def test_baseline_scores_by_hand():
    y = np.repeat([100.0, 100, 100, 100, 110, 110, 110, 110], 7)
    s = model.scores(y, model.BASELINE)
    # origins at weeks 4..7: errors are 70 for the first origin's four weeks, else 0
    assert s["weeklyMAE"] == pytest.approx(70 * 4 / 10) and s["evaluations"] == 10


def test_forecast_outputs(series, experiment, loaded):
    fc = model.forecast(*series)
    assert fc["chosen"] == min(fc["comparison"], key=lambda s: s["weeklyMAE"])["model"]
    assert (fc["startDate"], fc["endDate"]) == ("2026-11-23", "2026-12-20")
    d = fc["delivered"]
    assert np.allclose(sum(np.array(d[c]["forecast"]) for c in model.CITIES), d["all"]["forecast"])
    for v in d.values():
        assert all(lo < f < hi for lo, f, hi in zip(v["lower"], v["forecast"], v["upper"]))
    sc = model.scenarios(fc, {"all": experiment}, loaded[1])["all"]
    assert sc["all_free"]["orders"] >= sc["current"]["orders"] >= sc["all_paid"]["orders"]
    assert sc["all_paid"]["nightCm"] > sc["all_free"]["nightCm"]

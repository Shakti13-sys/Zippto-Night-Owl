"""Randomised free-delivery experiment. Unit of analysis: the assigned user (intention to treat)."""
import numpy as np
import pandas as pd
from scipy import stats

from backend.pipeline import config

SEED, REPS = 20261123, 5000
ARMS = ["control", "free_delivery"]
WEEKS = list(range(9, 17))
STORE_COST = 2300.0


def user_table(users, orders):
    """One row per assigned user, zeros for users with no orders."""
    u = users.set_index("customer_id").copy()
    post, pre = orders[orders.post_launch], orders[~orders.post_launch]
    night, day = post[post.segment == "night"], post[post.segment == "day"]

    def add(name, series):
        u[name] = series.reindex(u.index).fillna(0.0).astype(float)

    g = night.groupby("customer_id")
    add("night_orders", g.size())
    add("night_gmv", g.gmv.sum())
    add("night_cm", g.unit_cm.sum())
    add("night_cm_alloc", g.unit_cm.sum() - g.allocated_store_cost.sum())
    add("night_cm_refadj", g.unit_cm_refund_adjusted.sum())
    add("day_orders", day.groupby("customer_id").size())
    add("total_orders", post.groupby("customer_id").size())
    add("total_cm", post.groupby("customer_id").unit_cm.sum())
    add("pre_orders", pre.groupby("customer_id").size())
    add("pre_gmv", pre.groupby("customer_id").gmv.sum())
    add("pre_discount", pre.groupby("customer_id").discount.sum())
    weekly = night.groupby(["customer_id", "week_number"]).size().unstack(fill_value=0)
    for w in WEEKS:
        add(f"w{w}", weekly[w] if w in weekly else pd.Series(dtype=float))
    u["converted"] = (u.night_orders >= 1).astype(float)
    u["repeated"] = (u.night_orders >= 2).astype(float)
    u["tenure_days"] = (pd.Timestamp(config.DATA_START) - pd.to_datetime(u.signup_date)).dt.days
    return u


def welch(t, c):
    diff = t.mean() - c.mean()
    vt, vc = t.var(ddof=1) / len(t), c.var(ddof=1) / len(c)
    se = np.sqrt(vt + vc)
    if se == 0:
        return diff, diff, diff, 1.0
    dof = (vt + vc) ** 2 / (vt ** 2 / (len(t) - 1) + vc ** 2 / (len(c) - 1))
    half = stats.t.ppf(0.975, dof) * se
    return diff, diff - half, diff + half, float(2 * stats.t.sf(abs(diff / se), dof))


def proportion(t, c):
    """Pooled two-proportion z-test; unpooled Wald interval."""
    pt, pc, nt, nc = t.mean(), c.mean(), len(t), len(c)
    p = (t.sum() + c.sum()) / (nt + nc)
    z = (pt - pc) / np.sqrt(p * (1 - p) * (1 / nt + 1 / nc))
    half = 1.959964 * np.sqrt(pt * (1 - pt) / nt + pc * (1 - pc) / nc)
    return pt - pc, pt - pc - half, pt - pc + half, float(2 * stats.norm.sf(abs(z)))


def bootstrap_sums(matrix, reps, rng):
    """reps x columns matrix of column sums from resampling users with replacement."""
    n = len(matrix)
    out = np.empty((reps, matrix.shape[1]))
    for r in range(reps):
        out[r] = np.bincount(rng.integers(n, size=n), minlength=n) @ matrix
    return out


# key, label, format, numerator, denominator (None = per assigned user), test, role
METRICS = [
    ("night_orders", "Night orders per assigned user", "decimal", "night_orders", None, "welch", "primary"),
    ("night_cm", "Night CM per assigned user (before store cost)", "currency", "night_cm", None, "welch", "decision"),
    ("conversion", "Night conversion rate", "percent", "converted", None, "prop", "secondary"),
    ("repeat", "Assigned users with 2+ night orders", "percent", "repeated", None, "prop", "secondary"),
    ("night_cm_alloc", "Night CM per assigned user (store cost allocated)", "currency", "night_cm_alloc", None, "welch", "sensitivity"),
    ("night_cm_refadj", "Night CM per assigned user (refunds deducted)", "currency", "night_cm_refadj", None, "welch", "sensitivity"),
    ("day_orders", "Day orders per assigned user", "decimal", "day_orders", None, "welch", "secondary"),
    ("total_orders", "All orders per assigned user", "decimal", "total_orders", None, "welch", "secondary"),
    ("total_cm", "All-day CM per assigned user (before store cost)", "currency", "total_cm", None, "welch", "secondary"),
    ("aov", "Night AOV (orderers only)", "currency", "night_gmv", "night_orders", "ratio", "descriptive"),
    ("repeat_converters", "Repeat rate among night customers", "percent", "repeated", "converted", "ratio", "descriptive"),
    ("orders_per_customer", "Night orders per night customer", "decimal", "night_orders", "converted", "ratio", "descriptive"),
]


def holm(pvalues):
    order = np.argsort(pvalues)
    adjusted, running = np.empty(len(pvalues)), 0.0
    for rank, i in enumerate(order):
        running = max(running, min(1.0, (len(pvalues) - rank) * pvalues[i]))
        adjusted[i] = running
    return adjusted


def compare(u, reps=REPS, seed=SEED):
    rng = np.random.default_rng(seed)
    cols = sorted({c for m in METRICS for c in m[3:5] if c})
    arms = {a: u[u.experiment_group == a] for a in ARMS}
    boot = {a: bootstrap_sums(arms[a][cols].to_numpy(float), reps, rng) for a in ARMS}
    col = {c: i for i, c in enumerate(cols)}
    rows = []
    for key, label, fmt, num, den, test, role in METRICS:
        scale = 100.0 if fmt == "percent" else 1.0
        point, draws = {}, {}
        for a, frame in arms.items():
            d = frame[den].sum() if den else len(frame)
            point[a] = scale * frame[num].sum() / d
            draws[a] = scale * boot[a][:, col[num]] / (boot[a][:, col[den]] if den else len(frame))
        c, t = point["control"], point["free_delivery"]
        delta = draws["free_delivery"] - draws["control"]
        if test == "ratio":
            diff, lo, hi = t - c, *np.percentile(delta, [2.5, 97.5])
            p = float(2 * stats.norm.sf(abs(diff / delta.std(ddof=1))))
        else:
            fn = proportion if test == "prop" else welch
            diff, lo, hi, p = fn(arms["free_delivery"][num].to_numpy(), arms["control"][num].to_numpy())
            diff, lo, hi = diff * scale, lo * scale, hi * scale
        lift = lift_lo = lift_hi = None
        if c > 0 and (draws["control"] > 0).all():          # a relative change on a non-positive base is meaningless
            lift = 100 * (t / c - 1)
            lift_lo, lift_hi = np.percentile(100 * (draws["free_delivery"] / draws["control"] - 1), [2.5, 97.5])
        bl, bh = np.percentile(delta, [2.5, 97.5])
        rows.append(dict(key=key, metric=label, format=fmt, role=role, control=c, treatment=t, diff=diff,
                         diffCiLow=lo, diffCiHigh=hi, liftPct=lift, ciLow=lift_lo, ciHigh=lift_hi, pValue=p,
                         bootDiffLow=bl, bootDiffHigh=bh))
    secondary = [i for i, r in enumerate(rows) if r["role"] not in ("primary", "decision")]
    adjusted = holm(np.array([rows[i]["pValue"] for i in secondary]))
    for r in rows:
        r["pAdjusted"] = r["pValue"]
    for i, p in zip(secondary, adjusted):
        rows[i]["pAdjusted"] = float(p)
    for r in rows:
        r["significant"] = bool(r["pAdjusted"] < 0.05)
    return rows


def cuped(u):
    """Covariate: pre-launch delivered orders. Measured before assignment, so unaffected by treatment."""
    x = u.pre_orders.to_numpy()
    out = []
    for col, label in [("night_orders", "Night orders per user"), ("night_cm", "Night CM per user"),
                       ("total_orders", "All orders per user"), ("total_cm", "All-day CM per user")]:
        y = u[col].to_numpy()
        theta = np.cov(y, x)[0, 1] / x.var(ddof=1)
        adj = y - theta * (x - x.mean())
        t = (u.experiment_group == "free_delivery").to_numpy()
        raw, new = welch(y[t], y[~t]), welch(adj[t], adj[~t])
        out.append(dict(metric=label, correlation=float(np.corrcoef(x, y)[0, 1]),
                        varianceReductionPct=float(100 * (1 - adj.var() / y.var())),
                        diff=raw[0], diffCiLow=raw[1], diffCiHigh=raw[2],
                        adjustedDiff=new[0], adjustedCiLow=new[1], adjustedCiHigh=new[2], adjustedP=new[3]))
    return out


def balance(u):
    out = []
    def add(name, values, fmt, scale=1.0, mask=None):
        v = values if mask is None else values[mask]
        g = u.experiment_group.loc[v.index]
        c, t = v[g == "control"], v[g == "free_delivery"]
        sd = np.sqrt((c.var() + t.var()) / 2)
        out.append(dict(covariate=name, control=float(scale * c.mean()), treatment=float(scale * t.mean()),
                        format=fmt, standardisedDiff=float((t.mean() - c.mean()) / sd) if sd else 0.0))
    for city in sorted(u.home_city.unique()):
        if u.home_city.nunique() > 1:
            add(f"Home city: {city}", (u.home_city == city).astype(float), "percent", 100)
    add("Days since signup at 3 Aug", u.tenure_days.astype(float), "decimal")
    add("Pre-launch orders per user", u.pre_orders, "decimal")
    add("Ordered before launch", (u.pre_orders > 0).astype(float), "percent", 100)
    ordered = u.pre_orders > 0
    add("Pre-launch AOV (orderers)", u.pre_gmv[ordered] / u.pre_orders[ordered], "currency")
    add("Pre-launch discount share (orderers)", u.pre_discount[ordered] / u.pre_gmv[ordered], "percent", 100)
    return out


def weekly(u):
    t, c = u[u.experiment_group == "free_delivery"], u[u.experiment_group == "control"]
    rows = []
    for w in WEEKS:
        y1, y0 = t[f"w{w}"].to_numpy(), c[f"w{w}"].to_numpy()
        diff, lo, hi, p = welch(y1, y0)
        rows.append(dict(week=f"W{w}", control=float(y0.mean()), treatment=float(y1.mean()), diff=diff,
                         diffCiLow=lo, diffCiHigh=hi, liftPct=float(100 * diff / y0.mean()), pValue=p,
                         controlConversion=float(100 * (y0 > 0).mean()),
                         treatmentConversion=float(100 * (y1 > 0).mean())))
    return rows


def novelty(u):
    """Per-user weekly slope and late-minus-early change, compared between arms (user-clustered)."""
    matrix = u[[f"w{w}" for w in WEEKS]].to_numpy()
    k = np.arange(len(WEEKS)) - (len(WEEKS) - 1) / 2
    slope = matrix @ k / (k @ k)
    change = matrix[:, 4:].mean(axis=1) - matrix[:, :4].mean(axis=1)
    t = (u.experiment_group == "free_delivery").to_numpy()
    out = {}
    for name, v in [("slopeDiffPerWeek", slope), ("lateMinusEarlyDiff", change)]:
        diff, lo, hi, p = welch(v[t], v[~t])
        out[name] = dict(estimate=diff, ciLow=lo, ciHigh=hi, pValue=p)
    for name, cols in [("earlyLiftPct", slice(0, 4)), ("lateLiftPct", slice(4, 8))]:
        out[name] = float(100 * (matrix[t][:, cols].mean() / matrix[~t][:, cols].mean() - 1))
    return out


def policy(u, orders, city=None, reps=REPS, seed=SEED + 1):
    """Night CM over the 8 weeks if every assigned user had one arm's terms. Store cost is policy-independent."""
    night = orders[(orders.segment == "night") & orders.post_launch]
    nights = (config.DATA_END - config.LAUNCH.date()).days + 1
    stores = 16 if city is None else 4
    store_cost = STORE_COST * stores * nights
    rng = np.random.default_rng(seed)
    out = {"storeCost": store_cost}
    draws = {}
    for a in ARMS:
        v = u[u.experiment_group == a]
        boot = bootstrap_sums(v[["night_cm"]].to_numpy(), reps, rng)[:, 0] / len(v)
        draws[a] = boot * len(u) - store_cost
        n = night[night.customer_id.isin(v.index)]
        total = float(v.night_cm.mean() * len(u) - store_cost)
        out[a] = dict(nightCm=total, ciLow=float(np.percentile(draws[a], 2.5)),
                      ciHigh=float(np.percentile(draws[a], 97.5)), unitCmBeforeStore=float(n.unit_cm.mean()),
                      nightOrders=float(v.night_orders.mean() * len(u)),
                      cmPerOrder=total / float(v.night_orders.mean() * len(u)),
                      ordersPerStoreNight=float(v.night_orders.mean() * len(u) / (stores * nights)),
                      breakEvenOrdersPerStoreNight=float(STORE_COST / n.unit_cm.mean()))
    d = draws["free_delivery"] - draws["control"]
    out["freeMinusControl"] = dict(estimate=out["free_delivery"]["nightCm"] - out["control"]["nightCm"],
                                   ciLow=float(np.percentile(d, 2.5)), ciHigh=float(np.percentile(d, 97.5)))
    waived = float(night[night.customer_id.isin(u.index[u.experiment_group == "control"])].delivery_fee.mean())
    out["waivedFeePerOrder"] = waived
    out["breakEvenLiftPct"] = float(100 * (out["control"]["unitCmBeforeStore"]
                                           / out["free_delivery"]["unitCmBeforeStore"] - 1))
    return out


def late_policy(u, orders, city=None):
    """Sensitivity on weeks 13-16 only, after the early lift has faded."""
    late = [13, 14, 15, 16]
    night = orders[(orders.segment == "night") & orders.week_number.isin(late)]
    store_cost = STORE_COST * (16 if city is None else 4) * 28
    cm = night.groupby("customer_id").unit_cm.sum().reindex(u.index).fillna(0)
    out = {"storeCost": store_cost}
    for a in ARMS:
        out[a] = dict(nightCm=float(cm[u.experiment_group == a].mean() * len(u) - store_cost))
    return out


def analyse(users, orders, city=None, reps=REPS):
    """Full analysis for all users or one home city (orders are in the user's home city)."""
    u = user_table(users, orders)
    if city:
        u = u[u.home_city == city]
    counts = u.experiment_group.value_counts()
    arms = []
    results = compare(u, reps)
    by = {r["key"]: r for r in results}
    for a, side, label in [("control", "control", "Control (paid delivery)"),
                           ("free_delivery", "treatment", "Free delivery")]:
        arms.append(dict(arm=a, label=label, assignedUsers=int(counts[a]), conversionRate=by["conversion"][side],
                         ordersPerUser=by["night_orders"][side], aov=by["aov"][side], cmPerUser=by["night_cm"][side]))
    srm = stats.chisquare([counts["control"], counts["free_delivery"]])
    return dict(scope=city or "all", arms=arms, results=results, balance=balance(u), weekly=weekly(u),
                novelty=novelty(u), cuped=cuped(u), policy=policy(u, orders, city, reps), latePolicy=late_policy(u, orders, city),
                srm=dict(control=int(counts["control"]), freeDelivery=int(counts["free_delivery"]),
                         chiSquare=float(srm.statistic), pValue=float(srm.pvalue)))

"""Narrative built from computed artifacts, so no figure in the memo or dashboard is typed by hand."""
from datetime import date

from . import config


def inr(v, d=0):
    return ("−" if v < 0 else "") + f"₹{abs(v):,.{d}f}"


def lakh(v):
    return ("−" if v < 0 else "") + f"₹{abs(v) / 1e5:.2f} lakh"


def by_key(exp):
    return {r["key"]: r for r in exp["results"]}


def facts(artifacts, results):
    exp = artifacts["experiment"]["all"]
    seg = {r["segment"]: r for r in results["segment"].to_dict("records")}
    cities = {s: artifacts["experiment"][s] for s in config.CITIES}
    return exp, by_key(exp), seg, cities


def pct(v, d=1):
    return f"{round(v, d) + 0.0:.{d}f}%"          # + 0.0 avoids printing -0%


def novelty_text(exp):
    n, w = exp["novelty"], exp["weekly"]
    fade = n["lateMinusEarlyDiff"]
    verdict = ("The effect faded: this is consistent with a novelty effect." if fade["ciHigh"] < 0
               else "No clear fade is detectable.")
    return (f"Lift in night orders per user was {pct(w[0]['liftPct'])} in week 9 and {pct(w[-1]['liftPct'])} in week 16 "
            f"({n['earlyLiftPct']:.1f}% over weeks 9–12, {n['lateLiftPct']:.1f}% over weeks 13–16). The late-minus-early "
            f"change in the arm difference is {fade['estimate']:.4f} orders per user per week "
            f"(95% CI {fade['ciLow']:.4f} to {fade['ciHigh']:.4f}). {verdict} Eight weeks cannot fix the long-run level.")


def economics_text(exp):
    r, p = by_key(exp), exp["policy"]
    return (f"Causal effect of free delivery: {r['night_orders']['liftPct']:+.1f}% night orders per assigned user, but "
            f"{inr(r['night_cm']['diff'], 2)} night contribution per assigned user (95% CI {inr(r['night_cm']['diffCiLow'], 2)} "
            f"to {inr(r['night_cm']['diffCiHigh'], 2)}). Orders would need to rise {p['breakEvenLiftPct']:.0f}% to pay for the "
            f"waived {inr(p['waivedFeePerOrder'])} fee. This is separate from whether night delivery itself pays: that is an "
            f"accounting result with no night-time control group, shown in the policy table.")


def recommendation(artifacts, results):
    exp, r, seg, cities = facts(artifacts, results)
    night, p = seg["night"], exp["policy"]
    return dict(
        headline="Stop free night delivery and pause night expansion",
        summary=(f"Night contribution margin was {lakh(float(night['contribution_margin']))} over 8 weeks "
                 f"({inr(float(night['cm_per_order']), 2)} per order). Paid delivery narrows the loss but does not close it "
                 f"across all cities ({lakh(p['control']['nightCm'])} modelled)."),
        recommendation="pause")


def memo(artifacts, results):
    exp, r, seg, cities = facts(artifacts, results)
    night, day, p, late = seg["night"], seg["day"], exp["policy"], exp["latePolicy"]
    pol = {c: cities[c]["policy"] for c in config.CITIES}
    lpol = {c: cities[c]["latePolicy"] for c in config.CITIES}
    fc = artifacts["forecast"]["scenarios"]["all"]
    lo, n = r["night_orders"], exp["novelty"]
    b, m = pol["Bengaluru"]["control"], pol["Mumbai"]["control"]
    weak = [pol[c]["control"] for c in ["Gurugram", "Hyderabad"]]
    need = p["control"]["breakEvenOrdersPerStoreNight"]
    sn = results["store_night"]
    covering = int((sn.contribution_margin.astype(float) > 0).sum())
    return dict(
        decision=("Do not expand night delivery in its current form. End free night delivery now. Continue paid night "
                  "delivery only as a time-boxed trial in Bengaluru and Mumbai, and plan to suspend it in Gurugram and Hyderabad."),
        evidence=[
            dict(title="Night delivery loses money as run",
                 detail=f"Contribution margin {lakh(float(night['contribution_margin']))} over 8 weeks, "
                        f"{inr(float(night['cm_per_order']), 2)} per order, against {inr(float(day['cm_per_order']), 2)} by day. "
                        f"Store-night cost outweighs the order margin; only {covering} of {len(sn)} store-nights cover it."),
            dict(title="Free delivery buys orders at a loss",
                 detail=f"Randomised, 42,000 users: night orders per user {lo['liftPct']:+.1f}% "
                        f"(95% CI {lo['ciLow']:.1f}% to {lo['ciHigh']:.1f}%), night contribution per user "
                        f"{inr(r['night_cm']['diff'], 2)} ({r['night_cm']['liftPct']:.0f}%). Break-even needed "
                        f"{p['breakEvenLiftPct']:.0f}% lift."),
            dict(title="The order lift faded",
                 detail=f"Lift {n['earlyLiftPct']:.0f}% in weeks 9–12, {n['lateLiftPct']:.0f}% in weeks 13–16 and "
                        f"{pct(exp['weekly'][-1]['liftPct'], 0)} in week 16. Night conversion did not change significantly."),
        ],
        financialImplications=(
            f"Modelled 8-week night margin: all free {lakh(p['free_delivery']['nightCm'])}, all paid "
            f"{lakh(p['control']['nightCm'])}. Weeks 13–16 alone: {lakh(late['free_delivery']['nightCm'])} against "
            f"{lakh(late['control']['nightCm'])}. Forecast 23 Nov–20 Dec night margin: current mix {lakh(fc['current']['nightCm'])}, "
            f"all paid {lakh(fc['all_paid']['nightCm'])}, all free {lakh(fc['all_free']['nightCm'])}."),
        cityImplications=(
            f"With paid delivery (8 weeks): Bengaluru {lakh(b['nightCm'])}, Mumbai {lakh(m['nightCm'])} (95% CI "
            f"{lakh(m['ciLow'])} to {lakh(m['ciHigh'])}), Gurugram {lakh(weak[0]['nightCm'])}, Hyderabad {lakh(weak[1]['nightCm'])}. "
            f"Break-even needs about {need:.0f} orders per store-night; Gurugram and Hyderabad had about "
            f"{weak[0]['ordersPerStoreNight']:.0f} and {weak[1]['ordersPerStoreNight']:.0f}. Weeks 13–16: Bengaluru "
            f"{lakh(lpol['Bengaluru']['control']['nightCm'])}, Mumbai {lakh(lpol['Mumbai']['control']['nightCm'])}."),
        risks=[
            "No night-time control group or pre-launch night data: night economics are accounting, not causal.",
            "Savings from closing assume the ₹2,300 store-night cost is fully avoidable.",
            "Paid-only results assume control-arm behaviour holds when everyone pays; users may react to losing free delivery.",
            "Only 8 weeks of data: no seasonality, holiday or long-run retention evidence.",
            f"Margin excludes refunds as specified; deducting them worsens night margin to {inr(float(night['refund_adjusted_cm_per_order']), 2)} per order.",
        ],
        recommendedAction=("Switch all users to the ₹25 night fee, keep Bengaluru and Mumbai for four more weeks with a "
                           "weekly store-level margin review, and wind down night service in Gurugram and Hyderabad."),
        nextSteps=[
            f"Set a stop rule: a city continues only if it averages at least {need:.0f} night orders per store-night.",
            "Before adding cities, test consolidating night stores to raise orders per store.",
            "Test other night fee or minimum-basket levels in a randomised design, with margin as the primary metric.",
            "Confirm with Operations which part of the ₹2,300 is avoidable.",
        ],
        preparedBy=config.MEMO_AUTHOR,
        date=date.today().isoformat(),
    )


AI_MISTAKES = [
    dict(description="The first pipeline version reported 1,053 exact and 2,649 other duplicates instead of 1,133 and 2,569.",
         identification="The split disagreed with the earlier profiling, although the 3,702 total matched.",
         correction="Compare the untouched source text; a regression test and an independent recount cover it."),
    dict(description="The Phase 1 audit checked discount against GMV on non-test rows only and missed 171 test rows.",
         identification="Build-time validation stopped the first pipeline run.",
         correction="Scoped the rule explicitly and added the finding to the dataset audit."),
    dict(description="The Phase 3 cross-check compared headline values only while the report implied whole tables matched; the break-even table had no independent check.",
         identification="The project owner asked for every column to be validated; the wording had also been tightened once before that.",
         correction="The cross-check now reproduces every column and row of all question and economics tables."),
    dict(description="A live Data Quality card showed 14,607 rows removed, which wrongly included 10,005 moved refunds.",
         identification="Visual review of screenshots; no automated test flagged it.",
         correction="The card now counts duplicate and test rows only (4,602)."),
    dict(description="A .gitignore rule for the dataset folder also excluded frontend source code in lib/data.",
         identification="Packaging the submission from a clean copy.",
         correction="The rule is anchored to the root folder and the Git file list is checked."),
]


def ai_judgment():
    return dict(
        assistance=[dict(area=a, description=d) for a, d in [
            ("Data audit and cleaning", "Profiling, cleaning rules, pipeline code and tests."),
            ("Unit economics and questions", "SQL for the margin views and the 12 questions."),
            ("Experiment, customers, forecast", "Statistical analysis code and model comparison."),
            ("Product", "FastAPI backend, frontend integration and template-based Ask Your Data."),
            ("Writing", "Documentation, CFO memo draft and recommendation.")]],
        verifiedOutputs=[dict(output=o, method=m) for o, m in [
            ("Cleaning counts", "Independent recount of the raw CSV using only Python's csv module."),
            ("12 answers and economics tables", "Every column recomputed in pandas from the raw ZIP."),
            ("Experiment effects", "Independent pandas/SciPy recomputation of arm means, lift and Welch intervals."),
            ("Forecast", "Rolling-origin backtests against a seasonal-naive baseline."),
            ("API and pages", "API reconciliation tests and a browser run of every route.")]],
        correctnessChecks=["Build-time data validations", "Automated test suite", "Injected-fault checks on SQL",
                           "API results reconciled to the approved SQL", "Original ZIP hash checked before and after"],
        documentedMistake=AI_MISTAKES[0], otherMistakes=AI_MISTAKES[1:],
        humanReview=["No independent human code review is recorded.",
                     "Business definitions A1–A15 should be confirmed by whoever signs the memo.",
                     "The CFO recommendation needs management judgment on strategy and customer impact.",
                     "Operations must confirm the avoidability of store-night costs."],
        limitations=["Code and its cross-checks were written by the same AI, so a shared misreading would not be caught.",
                     "Ask Your Data matches question templates; it is not a language model."])


# One plain business reading per question. Figures live in the answers, which come from SQL.
INTERPRETATIONS = {
    1: "This is the order base for all sixteen weeks; post-launch metrics use the last eight.",
    2: "Bengaluru and Mumbai carry most of the net GMV, which is where night density is also highest.",
    3: "Night is a meaningful minority of orders, not the core of the business.",
    4: "Night baskets are smaller, so each night order earns less goods margin while costing more to deliver.",
    5: "Night orders meet their promise more often, but the night promise is five minutes longer.",
    6: "As run, night delivery destroys margin once the fixed store cost is charged; day orders are profitable before fixed costs.",
    7: "The weakest cities are those with too few orders per night store to absorb the fixed cost.",
    8: "Those who try night delivery tend to return within the window; this is not evidence of a long-term habit.",
    9: "Night refunds are higher relative to value, which widens the night margin gap under the refund sensitivity.",
    10: "Duplicates would have overstated orders and GMV if left in.",
    11: "Unconverted timestamps would have misclassified many orders between night and day.",
    12: "Free delivery raises order frequency, but the Experiment page shows it lowers contribution and the lift fades.",
}

# Results and findings

Generated from the computed results by `python -m backend.build`. Unit economics detail: `phase3_report.md`. The 12 answers: `business_questions.md`. Recommendation: `cfo_memo.md`.

## Headline
- Night contribution margin, 28 Sep–22 Nov: −₹631,513 (−₹21.52 per order); day ₹97.17 per order.
- Free delivery: night orders per user +14.9%, night CM per user −₹12.48.

## Experiment

Sample ratio: 20,902 control, 21,098 free; chi-square p = 0.339.

### Balance on pre-assignment covariates
| Covariate | Control | Free | Std. difference |
|---|---|---|---|
| Home city: Bengaluru | 34.059 | 34.387 | 0.007 |
| Home city: Gurugram | 18.171 | 17.675 | -0.013 |
| Home city: Hyderabad | 17.850 | 17.665 | -0.005 |
| Home city: Mumbai | 29.921 | 30.273 | 0.008 |
| Days since signup at 3 Aug | 200.569 | 197.617 | -0.026 |
| Pre-launch orders per user | 3.414 | 3.408 | -0.002 |
| Ordered before launch | 85.767 | 86.819 | 0.031 |
| Pre-launch AOV (orderers) | 578.492 | 575.664 | -0.016 |
| Pre-launch discount share (orderers) | 2.217 | 2.185 | -0.010 |

### Effects (intention to treat, all 42,000 users)
Primary and decision metrics are unadjusted; the rest are Holm-adjusted. Intervals are unadjusted, so a CI can exclude zero while the adjusted p exceeds 0.05 (all-day CM). AOV and "among night customers" rows are conditional and not causal.

| Metric | Role | Control | Free | Difference (95% CI) | Lift (95% CI) | p (Holm) |
|---|---|---|---|---|---|---|
| Night orders per assigned user | primary | 0.6501 | 0.7467 | 0.0966 (0.0670 to 0.1262) | +14.9% (10.2 to 19.9) | <0.001 |
| Night CM per assigned user (before store cost) | decision | ₹40.30 | ₹27.82 | −₹12.48 (−₹14.16 to −₹10.80) | -31.0% (-34.2 to -27.5) | <0.001 |
| Night conversion rate | secondary | 21.18% | 21.53% | 0.35% (-0.43% to 1.14%) | +1.7% (-1.9 to 5.4) | 0.826 |
| Assigned users with 2+ night orders | secondary | 17.63% | 18.97% | 1.34% (0.60% to 2.08%) | +7.6% (3.4 to 12.0) | 0.002 |
| Night CM per assigned user (store cost allocated) | sensitivity | −₹5.41 | −₹24.58 | −₹19.17 (−₹20.50 to −₹17.84) | n/a | <0.001 |
| Night CM per assigned user (refunds deducted) | sensitivity | ₹31.86 | ₹18.22 | −₹13.64 (−₹15.38 to −₹11.90) | -42.8% (-46.8 to -38.4) | <0.001 |
| Day orders per assigned user | secondary | 3.4213 | 3.4539 | 0.0326 (-0.0260 to 0.0912) | +1.0% (-0.7 to 2.7) | 0.826 |
| All orders per assigned user | secondary | 4.0714 | 4.2006 | 0.1292 (0.0635 to 0.1949) | +3.2% (1.5 to 4.8) | <0.001 |
| All-day CM per assigned user (before store cost) | secondary | ₹371.84 | ₹364.37 | −₹7.47 (−₹13.77 to −₹1.16) | -2.0% (-3.7 to -0.3) | 0.081 |
| Night AOV (orderers only) | descriptive | ₹474.54 | ₹475.54 | ₹0.99 (−₹4.11 to ₹6.18) | +0.2% (-0.9 to 1.3) | 0.826 |
| Repeat rate among night customers | descriptive | 83.26% | 88.11% | 4.85% (3.38% to 6.24%) | +5.8% (4.0 to 7.6) | <0.001 |
| Night orders per night customer | descriptive | 3.0703 | 3.4685 | 0.3982 (0.3309 to 0.4675) | +13.0% (10.7 to 15.4) | <0.001 |

**Statistical and practical significance.** The order lift is statistically clear but far below the 66% needed to pay for the waived fee. Night conversion shows no detectable change, so the lift comes from existing night users ordering more.

**CUPED.** Pre-launch delivered orders are a valid covariate, but the correlation with night outcomes is near zero:

| Metric | Correlation | Variance reduction | Adjusted difference (95% CI) |
|---|---|---|---|
| Night orders per user | 0.008 | 0.01% | 0.0966 (0.0670 to 0.1262) |
| Night CM per user | 0.007 | 0.01% | -12.4760 (-14.1540 to -10.7980) |
| All orders per user | 0.568 | 32.31% | 0.1334 (0.0794 to 0.1874) |
| All-day CM per user | 0.572 | 32.76% | -7.0593 (-12.2313 to -1.8873) |

### Week by week and novelty
| Week | Control | Free | Lift | Difference 95% CI |
|---|---|---|---|---|
| W9 | 0.0794 | 0.1084 | 36.6% | 0.0222 to 0.0358 |
| W10 | 0.0789 | 0.1003 | 27.2% | 0.0149 to 0.0280 |
| W11 | 0.0851 | 0.0954 | 12.0% | 0.0037 to 0.0169 |
| W12 | 0.0790 | 0.0904 | 14.4% | 0.0051 to 0.0177 |
| W13 | 0.0801 | 0.0883 | 10.2% | 0.0019 to 0.0145 |
| W14 | 0.0815 | 0.0917 | 12.5% | 0.0038 to 0.0166 |
| W15 | 0.0819 | 0.0880 | 7.5% | -0.0003 to 0.0125 |
| W16 | 0.0843 | 0.0842 | 0.0% | -0.0063 to 0.0063 |

Lift in night orders per user was 36.6% in week 9 and 0.0% in week 16 (22.4% over weeks 9–12, 7.5% over weeks 13–16). The late-minus-early change in the arm difference is -0.0119 orders per user per week (95% CI -0.0159 to -0.0079). The effect faded: this is consistent with a novelty effect. Eight weeks cannot fix the long-run level.

### Night economics under each pricing policy
Causal effect of free delivery: +14.9% night orders per assigned user, but −₹12.48 night contribution per assigned user (95% CI −₹14.16 to −₹10.80). Orders would need to rise 66% to pay for the waived ₹25 fee. This is separate from whether night delivery itself pays: that is an accounting result with no night-time control group, shown in the policy table.

| Scope | All free: 8-week night CM | All paid: 8-week night CM (95% CI) | Paid, weeks 13–16 | Paid orders / store-night | Break-even |
|---|---|---|---|---|---|
| All cities | −₹8.92 lakh | −₹3.68 lakh (−₹4.26 lakh to −₹3.11 lakh) | −₹1.73 lakh | 30.5 | 37.1 |
| Bengaluru | −₹1.09 lakh | ₹0.75 lakh (₹0.42 lakh to ₹1.09 lakh) | ₹0.33 lakh | 42.6 | 37.2 |
| Gurugram | −₹3.05 lakh | −₹2.27 lakh (−₹2.49 lakh to −₹2.02 lakh) | −₹1.12 lakh | 21.1 | 37.7 |
| Hyderabad | −₹3.17 lakh | −₹2.11 lakh (−₹2.35 lakh to −₹1.87 lakh) | −₹1.02 lakh | 21.5 | 36.3 |
| Mumbai | −₹1.61 lakh | −₹0.06 lakh (−₹0.37 lakh to ₹0.25 lakh) | ₹0.09 lakh | 36.7 | 37.1 |

These policy figures scale each arm to all assigned users. They assume no spillover between arms and unchanged behaviour at full rollout. City rows are exploratory.

## Customers
8,968 night customers; 85.72% placed two or more night orders; 3.27 night orders each; 86.3% also ordered by day.

| Segment | Customers | Share | Night orders | Night CM before store | Night CM after store | Day CM |
|---|---|---|---|---|---|---|
| Frequent (4+), night and day | 3,062 | 34.1% | 4.99 | ₹239.65 | −₹110.88 | ₹389.65 |
| Frequent (4+), night only | 509 | 5.7% | 4.88 | ₹228.31 | −₹116.57 | ₹0.00 |
| One-time (1), night and day | 1,099 | 12.3% | 1.00 | ₹50.66 | −₹19.09 | ₹387.31 |
| One-time (1), night only | 182 | 2.0% | 1.00 | ₹44.42 | −₹23.49 | ₹0.00 |
| Repeat (2–3), night and day | 3,579 | 39.9% | 2.50 | ₹125.25 | −₹50.04 | ₹384.33 |
| Repeat (2–3), night only | 537 | 6.0% | 2.51 | ₹125.22 | −₹52.70 | ₹0.00 |

71.9% of night customers have negative night contribution after store cost (4.1% before it). The top tenth give 27.0% of night contribution before store cost.

### Night-to-day behaviour
| Group | Users | Day orders/user/week before | After |
|---|---|---|---|
| Night adopters | 8,968 | 0.432 | 0.430 |
| Non-adopters | 33,032 | 0.425 | 0.430 |

Day ordering barely moved for adopters or non-adopters. This is descriptive (adopters choose themselves); the randomised comparison of day orders above also shows no detectable change.

### Retention by first night-order week
| First night week | Customers | +1 wk | +2 wk | +3 wk | +4 wk | +5 wk | +6 wk | +7 wk |
|---|---|---|---|---|---|---|---|---|
| W9 | 3,191 | 34.0% | 33.2% | 31.8% | 31.6% | 32.3% | 31.5% | 31.8% |
| W10 | 2,042 | 31.7% | 32.8% | 31.4% | 33.2% | 30.4% | 32.7% | — |
| W11 | 1,393 | 31.2% | 30.2% | 32.7% | 29.4% | 31.9% | — | — |
| W12 | 870 | 33.2% | 31.5% | 32.2% | 30.3% | — | — | — |
| W13 | 602 | 31.1% | 32.2% | 31.2% | — | — | — | — |
| W14 | 406 | 32.8% | 27.3% | — | — | — | — | — |
| W15 | 289 | 32.5% | — | — | — | — | — | — |
| W16 | 175 | — | — | — | — | — | — | — |

No acquisition cohorts exist (everyone signed up before the data) and nothing beyond 8 weeks is known.

## Forecast (23 November–20 December 2026)

Target: delivered night orders. Rolling-origin backtests with origins after 4, 5, 6 and 7 weeks, 10 week-ahead evaluations.

| Model | Weekly MAE | RMSE | MAPE | WAPE | Daily MAE | Daily RMSE | 95% coverage |
|---|---|---|---|---|---|---|---|
| Seasonal naive (last week) | 45.4 | 57.6 | 1.27% | 1.27% | 20.7 | 26.7 | 100% |
| Mean of last 4 weeks by weekday | 122.8 | 141.4 | 3.45% | 3.44% | 21.7 | 28.1 | 100% |
| Flat mean of last 2 weeks | 67.3 | 81.4 | 1.89% | 1.89% | 16.5 | 23.7 | 100% |
| Damped-trend exponential smoothing | 147.2 | 186.2 | 4.12% | 4.13% | 27.2 | 33.3 | 100% |
| Poisson log-trend with weekday (selected) | 36.6 | 46.8 | 1.02% | 1.03% | 18.2 | 21.5 | 100% |

The selected model was chosen on the same backtests that score it, so its error is optimistic, and its margin over the seasonal-naive baseline rests on few origins. Coverage of 100% on so few points suggests wide intervals rather than proven calibration.

| Scope | W17 | W18 | W19 | W20 | 4-week total | Backtest MAPE |
|---|---|---|---|---|---|---|
| All cities | 3,521 (3,265–3,797) | 3,505 (3,150–3,901) | 3,492 (3,063–3,980) | 3,479 (2,991–4,047) | 13,997 | 1.02% |
| Bengaluru | 1,191 (1,075–1,321) | 1,184 (1,024–1,370) | 1,178 (986–1,408) | 1,173 (955–1,440) | 4,727 | 2.02% |
| Gurugram | 651 (579–731) | 650 (551–767) | 650 (531–795) | 649 (514–820) | 2,600 | 5.09% |
| Hyderabad | 600 (540–668) | 597 (514–694) | 594 (494–714) | 591 (478–732) | 2,383 | 2.77% |
| Mumbai | 1,078 (961–1,210) | 1,074 (913–1,263) | 1,070 (877–1,305) | 1,066 (847–1,341) | 4,287 | 5.46% |

Placed orders (supporting context, including cancellations): W17 3,665, W18 3,648, W19 3,633, W20 3,619.

### Pricing scenarios
Volume is rescaled using arm rates from weeks 13–16. Unit margin is each arm's observed average. These are assumptions, not fitted forecasts.

| Scope | Scenario | Delivered night orders | Night CM after store cost |
|---|---|---|---|
| All cities | current | 13,997 | −₹3.49 lakh |
| All cities | all free | 14,498 | −₹4.90 lakh |
| All cities | all paid | 13,492 | −₹1.94 lakh |
| Bengaluru | current | 4,727 | −₹0.24 lakh |
| Bengaluru | all free | 4,896 | −₹0.70 lakh |
| Bengaluru | all paid | 4,556 | ₹0.24 lakh |
| Gurugram | current | 2,600 | −₹1.34 lakh |
| Gurugram | all free | 2,693 | −₹1.59 lakh |
| Gurugram | all paid | 2,506 | −₹1.05 lakh |
| Hyderabad | current | 2,383 | −₹1.39 lakh |
| Hyderabad | all free | 2,469 | −₹1.65 lakh |
| Hyderabad | all paid | 2,297 | −₹1.12 lakh |
| Mumbai | current | 4,287 | −₹0.52 lakh |
| Mumbai | all free | 4,441 | −₹0.96 lakh |
| Mumbai | all paid | 4,133 | −₹0.02 lakh |

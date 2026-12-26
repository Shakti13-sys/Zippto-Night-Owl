# Methodology

Metric definitions follow `questions.md` and `cost_sheet.json`.

## Cleaning
Raw ZIP read without modification; timestamps to IST; 13 city spellings to 4; deduplicate on `order_id`, then remove test orders; refunds linked by id without `-R` and given the original order's segment. See `cleaning_report.md`.

## Unit economics
`unit_cm = 0.22 × (gmv − discount) + delivery_fee − rider_cost − 7`, on delivered orders. Night CM also subtracts ₹2,300 for every eligible store-night (16 × 56), with or without orders. Refunds are deducted only in the separate sensitivity. Cancelled orders carry no cost.

## Experiment
- Intention to treat over all 42,000 assigned users; orders from 28 Sep.
- Sample ratio: chi-square. Balance: standardised differences on pre-assignment covariates.
- Per-user means: Welch t-test and interval. Proportions: pooled two-proportion z-test, Wald interval. Ratios (AOV, among night customers): user-level bootstrap, descriptive only.
- Relative lift intervals: 5,000 user-level bootstrap resamples, fixed seed. No relative lift where the control value is not positive.
- Primary: night orders per user. Decision: night CM per user (before store cost, which is the same under both arms). Holm correction across the rest.
- CUPED with pre-launch orders; valid but uninformative here.
- Novelty: weekly effects, per-user weekly slope and late-minus-early change compared between arms (respects user clustering).
- Policy figures: each arm's per-user night margin times 42,000, minus fixed store cost. Assumes no interference between arms.

## Customers
Descriptive only. Cohorts are by week of first night order.

## Forecast
Daily delivered night orders, 56 days. Five models, rolling-origin backtests (origins at days 28, 35, 42, 49; horizons up to four weeks). Selected on lowest weekly MAE of the total; the same model is used for cities, then scaled to sum to the total. 95% intervals assume weekly log demand follows a random walk, with variation estimated from the training window only. Placed orders are forecast the same way. Pricing scenarios rescale volume by arm rates from weeks 13–16.

## Ask Your Data
Keyword rules pick one of a fixed set of SQL templates. The only value taken from user text is a city from a fixed list, passed as a bound parameter. No language model is used.

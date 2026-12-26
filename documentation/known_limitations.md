# Known limitations

**Data and inference**
- No night-time control group or pre-launch night data, so whether night delivery pays is an accounting result.
- Eight post-launch weeks: no seasonality, holiday effects or long-run retention. The forecast period (23 Nov–20 Dec 2026) has no actuals in the dataset to score it against.
- The experiment tests the fee waiver, not the launch. Arms may share riders and stores (interference).
- The order lift faded to about zero by week 16, so 8-week averages overstate the current effect.
- Whether the ₹2,300 store-night cost is fully avoidable is unknown. No support, wastage or payment costs are supplied.

**Forecast**
- The model was selected on the backtests that score it; only 10 week-ahead evaluations. Intervals are likely conservative and unverified.
- Scenarios rest on experiment rates and are assumptions.

**Product**
- Ask Your Data matches fixed templates; unfamiliar phrasing returns a list of supported questions.
- Memo and recommendation text are rule-written around computed figures. If the data changed materially, the wording of the decision would need human rewriting.
- No authentication, rate limiting or deployment configuration. Run it locally or behind your own access control.
- Tested on Linux with Chromium only.

**Process**
- No independent human code review. Code and checks were written by the same AI.
- Bonus criteria were not supplied.

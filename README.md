# ZIPPTO NIGHT OWL
### Night Delivery Intelligence & Experiment Analytics

**A decision-support project that evaluates the profitability of Zippto's midnight-to-4 AM delivery pilot.**

[![Live Dashboard](https://img.shields.io/badge/Live%20Dashboard-Open-brightgreen)](https://zippto-night-owl-wb3qwq2w7cmfw4dofci2hp.streamlit.app/)

## 1. Project Overview

Zippto, a 10-minute grocery delivery platform, introduced night delivery in four Indian cities. The project asks whether it is financially sustainable, whether free delivery improves ordering, and which cities should continue.

| Parameter | Details |
|---|---|
| Cities | Bengaluru, Mumbai, Gurugram, Hyderabad |
| Night window | 12 AM to before 4 AM IST |
| Dataset | 340,249 raw rows; 316,981 delivered orders after cleaning |
| Observation period | 16 weeks |
| Pilot evaluation | 8 weeks |
| Experiment | Free delivery vs control |

## 2. Key Findings

| Metric | Finding |
|---|---:|
| Night contribution margin | −₹6.32 lakh |
| Night contribution per order | −₹21.52 |
| Day contribution per order | +₹97.17 |
| Store-nights covering fixed cost | 141 of 896 |
| Free delivery lift, night orders per assigned user | +14.9% |
| Free delivery effect, night margin per assigned user | −₹12.48 |
| Break-even volume with paid delivery (estimate) | about 37 orders per store-night |

### Recommendation
- End free night delivery.
- Continue paid night delivery as a time-bound trial in Bengaluru and Mumbai.
- Plan to phase out Gurugram and Hyderabad, subject to store-level validation and fixed-cost avoidability.
- Monitor margin, order density and refunds before considering expansion.

## 3. The 12 Business Questions

1. Delivered orders after cleaning
2. Net GMV by city since launch
3. Night share of orders
4. Average order value, night and day
5. On-time delivery, night and day
6. Contribution margin per order, night and day
7. City with the most negative night margin
8. Night repeat rate
9. Refunds as a share of GMV
10. Duplicate rows removed
11. Raw rows stamped in UTC
12. Free-delivery lift in night orders per assigned user

Each has its SQL in [`backend/sql/questions/`](backend/sql/questions/) and its result on the dashboard.

## 4. Methodology
- **Data quality:** deduplication, city standardisation, UTC to IST conversion, refund linking and test-order removal.
- **Unit economics:** `0.22 × (GMV − discount) + delivery fee − rider cost − packaging`, less ₹2,300 per store-night for night delivery, including store-nights without orders.
- **Experiment:** intention-to-treat with confidence intervals, significance tests and weekly effects.
- **Forecasting:** models compared by rolling backtests, with pricing scenarios.

## 5. Technology Stack
Python, Pandas, NumPy, DuckDB, SciPy, Statsmodels, FastAPI, Streamlit, Plotly, Pytest.

## 6. Architecture

```text
Raw data -> Cleaning pipeline -> DuckDB -> Unit economics, experiment, forecasting
                                   |
                                   +-> aggregated dashboard.json -> Streamlit dashboard
                                   +-> FastAPI backend (optional API)
```
The live dashboard reads the aggregated file and does not need the API or the raw data.

## 7. Repository Structure

```text
backend/          pipeline, analytics, experiment, forecasting, app (API), sql, tests
streamlit_app/    app.py, theme.py, cinema.py, assets, data
documentation/    CFO memo, findings, method, limitations
report/           project report
requirements.txt
```

## 8. Documentation

| Document | Access |
|---|---|
| Project report (includes the CFO memo) | [View report](report/Zippto_Night_Owl_Report.pdf) |
| SQL queries | [SQL source](backend/sql/) |
| AI usage log | [View log](documentation/ai_usage_log.md) |

## 9. Run Locally

Requires Python 3.12 and Git.

```bash
git clone https://github.com/Shakti13-sys/Zippto-Night-Owl.git
cd Zippto-Night-Owl
python -m venv .venv
.venv\Scripts\activate          # macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
python -m streamlit run streamlit_app/app.py
```

To rebuild from raw data or run the API and tests, place the dataset ZIP (not included) at `data/raw/zippto_night_owl_v1_1.zip`:

```bash
python -m backend.build
uvicorn backend.app.main:app --reload
python -m pytest -q
```

## 10. AI Judgment

An AI assistant produced much of this project, including analysis code, SQL, the dashboard and documentation drafts.

**How outputs were checked:** independent Pandas calculations, recounts of the cleaning results, regression tests and review of dashboard figures.

**One instance where AI was wrong:** the first duplicate classification split exact and other duplicates incorrectly, although the total matched. An independent comparison exposed it; the logic was fixed and a regression test added.

## 11. Limitations
- Eight weeks of night data.
- The night launch was not randomised, so night vs day comparisons are descriptive.
- Savings from closing depend on how much of the fixed cost is avoidable.
- Forecasts and pricing scenarios rest on short history and assumptions.

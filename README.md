# 🌙 ZIPTTO NIGHT OWL
### Night Delivery Intelligence & Experiment Analytics

**Intelligence Beyond Business Hours.**

Does delivering between midnight and 4 AM create profitable growth, or simply more orders at a higher operating cost?

ZIPTTO NIGHT OWL is an end-to-end analytics and decision-support platform that evaluates the financial sustainability of quick-commerce night delivery across four Indian cities.

<p align="center">
  <a href="https://zippto-night-owl-wb3qwq2w7cmfw4dofci2hp.streamlit.app/">
    <img src="https://img.shields.io/badge/Live_Dashboard-Explore-00C853?style=for-the-badge&logo=streamlit&logoColor=white" alt="Live Dashboard"/>
  </a>
  <a href="https://github.com/Shakti13-sys/Zipto-Night-Owl">
    <img src="https://img.shields.io/badge/GitHub-Repository-181717?style=for-the-badge&logo=github" alt="GitHub Repository"/>
  </a>
</p>

<p align="center">
  <b>DuckDB</b> · <b>SQL</b> · <b>Python</b> · <b>FastAPI</b> · <b>Streamlit</b> · <b>Statistical Analysis</b>
</p>

---

## Contents

- [01. The Business Problem](#-01-the-business-problem)
- [02. Project at a Glance](#-02-project-at-a-glance)
- [03. Executive Findings](#-03-executive-findings)
- [04. Business Recommendation](#-04-business-recommendation)
- [05. Platform Capabilities](#-05-platform-capabilities)
- [06. Data Engineering and Cleaning](#-06-data-engineering-and-cleaning)
- [07. Unit Economics](#-07-unit-economics-and-contribution-margin)
- [08. Experiment Analysis](#-08-randomised-free-delivery-experiment)
- [09. Customer Intelligence](#-09-customer-intelligence)
- [10. Twelve Business Questions](#-10-twelve-business-questions)
- [11. Demand Forecasting](#-11-demand-forecasting)
- [12. Technology Stack](#-12-technology-stack)
- [13. System Architecture](#-13-system-architecture)
- [14. Repository Structure](#-14-repository-structure)
- [15. Run Locally](#-15-run-locally)
- [16. API Documentation](#-16-api-documentation)
- [17. Documentation and Reports](#-17-documentation-and-reports)
- [18. AI Usage and Judgment](#-18-ai-usage-and-judgment)
- [19. Limitations](#-19-limitations)
- [20. Future Scope](#-20-future-scope)

---

## 🌃 01. The Business Problem

Quick-commerce businesses increasingly compete on delivery availability and speed. Extending operations into late-night hours creates another opportunity to serve customers, but it also introduces additional operational costs.

The central question is:

> **Can midnight-to-4 AM deliveries generate sustainable contribution margin, or does night-time demand fail to justify the cost of operating overnight?**

ZIPTTO NIGHT OWL investigates this question through operational data, unit economics, a randomised delivery-pricing experiment, customer behaviour and demand forecasting.

### Analysis Scope

| Dimension | Coverage |
|---|---|
| Cities | Bengaluru, Hyderabad, Mumbai, Gurugram |
| Overall operational dataset | 16 weeks |
| Night-delivery pilot evaluation | 8 weeks |
| Pilot period | 28 September – 22 November 2026 |
| Pilot weeks | W9–W16 |
| Night operating window | 00:00–04:00 IST |
| Night-enabled stores | 16 |
| Total pilot store-nights | 896 |

**Important distinction:** The project analyses 16 weeks of operational data. The focused post-launch night-delivery evaluation covers only the eight-week pilot period. These periods should not be treated as interchangeable.

---

## 📊 02. Project at a Glance

| Component | Implementation |
|---|---|
| Data ingestion | Python |
| Data warehouse | DuckDB |
| Analytical queries | SQL |
| Data processing | Pandas, NumPy |
| Statistical analysis | SciPy, Statsmodels |
| Experiment evaluation | Intention-to-treat analysis |
| Forecasting | Poisson log-trend with weekday |
| Backend | FastAPI |
| Interactive dashboard | Streamlit |
| Visualisations | Plotly |
| Testing | Pytest |
| Report generation | ReportLab, pypdf |

### Deliverables

- Interactive analytics dashboard.
- Auditable DuckDB analytical warehouse.
- SQL-backed business question analysis.
- Unit economics and break-even calculations.
- Randomised free-delivery experiment evaluation.
- Customer behaviour and retention analysis.
- Four-week demand forecast.
- FastAPI analytical endpoints.
- CFO Executive Memo.
- Consolidated project report.
- AI usage and validation documentation.

---

## 🔎 03. Executive Findings

The following findings are based on the consolidated project report and accompanying analytical documentation.

### Night vs Day

| Metric | Night | Day |
|---|---:|---:|
| Delivered orders | 29,343 | 144,383 |
| Average order value | ₹475.08 | ₹575.30 |
| Contribution margin/order | **−₹21.52** | **₹97.17** |
| Total contribution margin | −₹6.32 lakh | ₹140.30 lakh |
| On-time delivery | 80.31% | 66.58% |
| Refunds as share of GMV | 2.72% | 1.81% |

<details>
<summary><b>Important metric interpretation</b></summary>

Night delivery has a 15-minute delivery promise, whereas day delivery has a 10-minute promise. The on-time percentages are not directly like-for-like comparable.

The primary contribution-margin calculation excludes refunds. The refund-adjusted sensitivity is:

- Night: −₹34.44 per order.
- Day: ₹86.76 per order.

Day contribution does not include a fixed daytime store cost because none is supplied in the dataset. The comparison therefore has different fixed-cost treatment.

</details>

### Randomised Experiment

| Metric | Result |
|---|---:|
| Control users | 20,902 |
| Free-delivery users | 21,098 |
| Control night orders/user | 0.6501 |
| Free-delivery night orders/user | 0.7467 |
| Night-order lift | +14.85% |
| CM/user before store cost: control | ₹40.30 |
| CM/user before store cost: free delivery | ₹27.82 |
| Estimated break-even lift | 66% |

**Finding:** Free delivery increased night-order frequency, but reduced contribution margin per assigned user by ₹12.48 before store costs.

The weekly lift weakened from 36.6% in W9 to approximately zero in W16.

More orders did not automatically translate into more profitability.

### Customer Behaviour

| Metric | Result |
|---|---:|
| Night customers | 8,968 |
| Night repeat rate | 85.72% |
| Night orders per night customer | 3.27 |
| Night customers also ordering by day | 86.3% |

These are descriptive findings. Repeaters are self-selected, and only eight weeks of post-launch data are available. This is not causal retention evidence.

### Demand Forecast

| Metric | Result |
|---|---:|
| Selected model | Poisson log-trend with weekday |
| Forecast period | W17–W20 |
| Forecast delivered night orders | 13,997 |
| Backtested weekly MAE | 36.6 orders |
| Backtested MAPE | 1.02% |
| Week-ahead evaluations | 10 |

The model is intended for short-term planning, not guaranteed demand prediction.

---

## 💼 04. Business Recommendation

The updated CFO memo recommends:

1. End free night delivery.
2. Do not expand night operations in their current form.
3. Continue paid night delivery only as a time-boxed trial in Bengaluru and Mumbai.
4. Plan to suspend night service in Gurugram and Hyderabad.
5. Monitor weekly store-level contribution and apply an approximate stop threshold of 37 night orders per store-night.
6. Validate store-night cost avoidability before implementing closure scenarios.

### Modelled Paid-Only Scenario

| City | Estimated eight-week night margin |
|---|---:|
| Bengaluru | +₹0.75 lakh |
| Mumbai | −₹0.06 lakh |
| Gurugram | −₹2.27 lakh |
| Hyderabad | −₹2.11 lakh |

These are exploratory modelled estimates, not observed future outcomes.

The scenarios assume control-arm customer behaviour persists when everyone pays and that the ₹2,300 store-night cost is avoidable when operations are stopped. Both assumptions require operational validation.

---

## ✨ 05. Platform Capabilities

### 01 — Overview Dashboard

A consolidated view of night-delivery performance and business health.

- Overall operating metrics.
- City-level performance.
- Night-delivery indicators.
- Key financial findings.

### 02 — Night vs Day

Compares the two operating shifts across four cities.

- Contribution margin per order.
- Average order value.
- On-time percentage.
- Refund percentage.
- Weekly and city filters.
- Detailed comparison tables.

### 03 — Unit Economics

Evaluates whether night orders cover their variable and allocated fixed costs.

- Contribution before store-night costs.
- Contribution after store-night costs.
- Store-night cost allocation.
- Break-even order volume.
- City-wise and store-level comparisons.
- Refund-adjusted sensitivity.

### 04 — Experiment Analytics

Evaluates the impact of free delivery on night-order frequency and contribution.

- Control and treatment groups.
- Intention-to-treat analysis.
- Sample-ratio checks.
- Covariate balance checks.
- Confidence intervals and p-values.
- Weekly treatment lift.
- Break-even analysis.
- Modelled delivery-policy scenarios.

### 05 — Customer Intelligence

Studies night-customer behaviour.

- Repeat purchase behaviour.
- Orders per night customer.
- Day/night customer overlap.
- First-night-order retention heatmap.
- Customer contribution segments.
- Weekly customer analysis.

### 06 — Demand Forecast

Estimates short-term night-delivery demand.

- Five candidate forecasting approaches.
- Rolling-origin backtesting.
- Selected-model evaluation.
- Weekly and daily forecasts.
- Forecast intervals.
- City forecasts.
- Pricing-policy scenarios.

### 07 — Twelve Business Questions

Twelve SQL-backed business questions with computed answers and interpretation caveats.

### 08 — Data Quality

Auditable data cleaning, reconciliation and validation outputs.

### 09 — CFO Executive Memo

A consolidated business recommendation supported by financial analysis and operational assumptions.

---

## 🧹 06. Data Engineering and Cleaning

The project begins with 340,249 raw operational records.

### Cleaning Summary

| Processing stage | Result |
|---|---:|
| Raw records | 340,249 |
| Duplicate rows removed | 3,702 |
| Test orders removed | 10,005 |
| Clean delivered orders | 316,981 |

### Data Processing Workflow

1. Read the original source ZIP without modifying it.
2. Verify its SHA-256 hash before and after the build.
3. Convert legacy POS timestamps from UTC to IST.
4. Normalise 13 city spellings into four canonical cities.
5. Deduplicate using `order_id`.
6. Remove test orders.
7. Separate refund records from delivered orders.
8. Attribute refunds to their original orders.
9. Construct analytical tables and validation outputs in DuckDB.

### Data Quality Controls

- Independent CSV recounts.
- Synthetic edge-case testing.
- Injected-fault checks.
- Regression tests.
- Independent analytical recomputation.
- Build-time validation.

The raw dataset is not included in the GitHub repository.

---

## 💰 07. Unit Economics and Contribution Margin

A central objective is distinguishing revenue generation from actual contribution.

### Per-Order Contribution Formula

```text
unit_cm = 0.22 × (gmv - discount)
          + delivery_fee
          - rider_cost
          - packaging_cost
```

The calculation is performed on delivered orders.

### Night Store Cost Allocation

Night contribution additionally subtracts ₹2,300 for every eligible night-enabled store-night, including store-nights with zero orders.

| Parameter | Value |
|---|---:|
| Night-enabled stores | 16 |
| Pilot nights | 56 |
| Total store-nights | 896 |
| Cost per store-night | ₹2,300 |
| Total allocated store-night cost | ₹20,60,800 |
| Allocated cost per night order | ₹70.23 |

### Contribution Breakdown

| Component | Per night order |
|---|---:|
| Contribution before store-night cost | +₹48.71 |
| Allocated store-night cost | −₹70.23 |
| Final contribution margin | **−₹21.52** |

Refunds are excluded from the primary calculation and evaluated separately.

This distinction is important: a positive contribution before allocated fixed costs does not mean the complete night operation is profitable.

---

## 🧪 08. Randomised Free-Delivery Experiment

The project evaluates whether waiving delivery fees changes night-order behaviour and contribution.

### Experimental Design

| Group | Assigned users |
|---|---:|
| Control | 20,902 |
| Free delivery | 21,098 |
| Total | 42,000 |

The primary analysis follows intention-to-treat principles, including assigned users who placed no orders.

### Key Results

| Metric | Control | Free delivery |
|---|---:|---:|
| Night orders per assigned user | 0.6501 | 0.7467 |
| Contribution per assigned user before store cost | ₹40.30 | ₹27.82 |

- Estimated order lift: 14.85%.
- 95% confidence interval: 10.2%–19.9%.
- Contribution difference: −₹12.48 per assigned user.
- Estimated break-even lift: 66%.

### Statistical Methods

- Sample-ratio chi-square test.
- Standardised differences for covariate balance.
- Welch t-tests.
- Two-proportion z-tests.
- User-level bootstrap intervals.
- 5,000 bootstrap resamples for relative lift intervals.
- Holm correction across secondary comparisons.
- CUPED using pre-launch orders.
- Weekly treatment-effect analysis.

### Novelty Effect

The weekly experiment analysis shows that the initial order lift weakened considerably.

| Period | Average lift |
|---|---:|
| W9–W12 | 22.4% |
| W13–W16 | 7.5% |

By W16, the observed lift was approximately zero.

**Interpretation:** The free-delivery offer increased order frequency during the experiment, but the lift was not sufficient to offset the contribution impact.

The experiment evaluates the delivery-fee waiver, not the causal impact of launching night operations.

---

## 👥 09. Customer Intelligence

Customer analytics examine how night customers interact with the platform.

### Customer Metrics

| Metric | Result |
|---|---:|
| Night customers | 8,968 |
| Repeat rate (2+ night orders) | 85.72% |
| Average night orders per customer | 3.27 |
| Customers also ordering by day | 86.3% |

### Analytical Views

- Night-order frequency distribution.
- Customer repeat segments.
- First-night-order cohort retention heatmap.
- Retention table.
- Contribution by customer segment.
- Day orders per user per week.

**Interpretation caveat:** These findings are descriptive. Repeat customers are self-selected, and the dataset has only eight post-launch weeks with no acquisition cohorts. They should not be interpreted as proof that night delivery caused retention or long-term customer loyalty.

---

## 📋 10. Twelve Business Questions

The project includes 12 SQL-backed questions designed to answer practical business concerns.

| # | Business question | Verified result |
|---:|---|---|
| 1 | How many delivered orders remain after cleaning across 16 weeks? | 316,981 |
| 2 | What is net GMV by city since launch? | Bengaluru leads at ₹32.12M |
| 3 | What share of delivered orders are night orders? | 16.89% |
| 4 | What is night vs day AOV? | ₹475.08 vs ₹575.30 |
| 5 | What is night vs day on-time performance? | 80.31% vs 66.58% |
| 6 | What is night vs day CM per order? | −₹21.52 vs ₹97.17 |
| 7 | Which city has the weakest night CM per order? | Hyderabad, −₹52.14 |
| 8 | What is the night repeat rate? | 85.72% |
| 9 | What is the refund share of GMV? | Night 2.72%; day 1.81% |
| 10 | How many duplicate rows were removed? | 3,702 |
| 11 | How many raw rows are timestamped in UTC? | 102,224 |
| 12 | What was the free-delivery night-order lift? | 14.85% |

The SQL files are maintained under `backend/sql/questions/`, with detailed answers and caveats in `documentation/business_questions.md`.

---

## 📈 11. Demand Forecasting

The forecasting module estimates short-term delivered night-order demand.

### Model Selection

Five candidate approaches are compared using rolling-origin backtesting.

The selected model is:

**Poisson log-trend with weekday.**

### Forecast Results

| Metric | Result |
|---|---:|
| Forecast horizon | W17–W20 |
| Forecast delivered orders | 13,997 |
| Weekly MAE | 36.6 orders |
| MAPE | 1.02% |
| Week-ahead evaluations | 10 |

### Methodology

- Daily delivered night orders over a 56-day period.
- Rolling-origin evaluation.
- Forecast intervals.
- City-level projections.
- Pricing-policy scenarios.
- Comparison of five candidate models.

### Forecast Limitations

The selected model was chosen using the same backtests used for scoring. Only ten week-ahead evaluations are available, making the reported error optimistic.

The forecast should be treated as a short-term planning aid rather than a validated long-term demand model.

---

## 🛠 12. Technology Stack

| Category | Technologies |
|---|---|
| Programming | Python |
| Data Warehouse | DuckDB |
| Query Language | SQL |
| Data Manipulation | Pandas, NumPy |
| Statistical Analysis | SciPy, Statsmodels |
| Forecasting | Python statistical modelling |
| Backend API | FastAPI |
| API Validation | Pydantic |
| ASGI Server | Uvicorn |
| Dashboard | Streamlit |
| Visualisation | Plotly |
| Testing | Pytest |
| Report Generation | ReportLab, pypdf |

---

## 🏗 13. System Architecture

The platform follows a data pipeline and analytical service architecture.

```mermaid
flowchart TD
    A["Source Operational ZIP"] --> B["Python Ingestion & Cleaning"]
    B --> C[("DuckDB Warehouse")]

    C --> D["SQL Marts & Business Questions"]
    C --> E["Unit Economics & Store Costing"]
    C --> F["Experiment Analysis"]
    C --> G["Customer Analytics"]
    C --> H["Demand Forecasting"]

    D --> I["Computed Analytics"]
    E --> I
    F --> I
    G --> I
    H --> I

    I --> J["FastAPI Service"]
    I --> K["Aggregated Dashboard JSON"]
    I --> L["CFO Memo & Project Report"]

    J --> M["API Consumers / Ask Your Data"]
    K --> N["Streamlit Dashboard"]
```

### Architecture Notes

- Python handles data ingestion and transformations.
- DuckDB stores the analytical warehouse.
- SQL powers the business questions and analytical queries.
- Statistical modules evaluate experiments and forecasts.
- FastAPI exposes computed analytical outputs.
- Streamlit displays pre-aggregated dashboard data.
- Documentation and reports communicate the final business findings.

The Streamlit application uses committed aggregated data and does not require raw customer records to display the dashboard.

---

## 📁 14. Repository Structure

```text
Zipto-Night-Owl/
│
├── README.md
├── requirements.txt
│
├── backend/
│   ├── analytics/
│   ├── app/
│   ├── experiment/
│   ├── forecasting/
│   ├── pipeline/
│   ├── sql/
│   │   ├── ask/
│   │   ├── economics/
│   │   └── questions/
│   ├── tests/
│   └── build.py
│
├── streamlit_app/
│   ├── app.py
│   ├── data/
│   ├── assets/
│   ├── export_data.py
│   └── requirements.txt
│
├── documentation/
│   ├── ai_usage_log.md
│   ├── business_questions.md
│   ├── cfo_memo.md
│   ├── cfo_memo.pdf
│   ├── cleaning_report.md
│   ├── data_dictionary.md
│   ├── known_limitations.md
│   ├── methodology.md
│   ├── phase3_report.md
│   └── results_and_findings.md
│
└── report/
    ├── Night_Owl_Report.pdf
    └── make_report.py
```

The dashboard frontend is implemented in `streamlit_app/`. There is no separate `frontend/` directory.

---

## 🚀 15. Run Locally

### Prerequisites

- Python 3.10 or later.
- Git.
- pip.

### Step 1 — Clone the repository

```bash
git clone https://github.com/Shakti13-sys/Zipto-Night-Owl.git

cd Zipto-Night-Owl
```

### Step 2 — Create a virtual environment

```bash
python -m venv .venv
```

Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

Linux/macOS:

```bash
source .venv/bin/activate
```

### Step 3 — Install dashboard dependencies

```bash
pip install -r streamlit_app/requirements.txt
```

### Step 4 — Run the dashboard

```bash
streamlit run streamlit_app/app.py
```

The dashboard uses committed aggregated data and can be explored without the raw operational dataset.

### Rebuilding the Analytics Pipeline

The original raw dataset is not included in the repository.

Obtain the authorised source ZIP separately and place it at:

```text
data/raw/zippto_night_owl_v1_1.zip
```

Install backend dependencies:

```bash
pip install -r requirements.txt
```

Rebuild the warehouse and analytics:

```bash
python -m backend.build
```

Regenerate dashboard data:

```bash
python -m streamlit_app.export_data
```

Run tests:

```bash
python -m pytest -q
```

### Run FastAPI

After completing the backend build:

```bash
uvicorn backend.app.main:app --reload
```

The API will be available at:

```text
http://127.0.0.1:8000
```

Interactive API documentation:

```text
http://127.0.0.1:8000/docs
```

---

## 🔌 16. API Documentation

The FastAPI service exposes computed analytical results through versioned endpoints.

**Base URL:** `http://127.0.0.1:8000`

### Available Endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/api/v1/health` | Service health |
| GET | `/api/v1/overview` | Overview metrics |
| GET | `/api/v1/data-quality` | Data quality results |
| GET | `/api/v1/night-vs-day` | Shift comparison |
| GET | `/api/v1/unit-economics` | Contribution analysis |
| GET | `/api/v1/experiment` | Experiment results |
| GET | `/api/v1/customers` | Customer analytics |
| GET | `/api/v1/business-questions` | Twelve business answers |
| GET | `/api/v1/forecast` | Demand forecast |
| GET | `/api/v1/memo` | CFO memo content |
| GET | `/api/v1/ai-judgment` | AI usage and validation information |
| POST | `/api/v1/ask` | Fixed-template analytical queries |

### Interactive Documentation

FastAPI's Swagger interface is available at:

`http://127.0.0.1:8000/docs`

### Ask Your Data

The Ask Your Data feature selects from a predefined collection of validated SQL templates.

- Recognises supported analytical question patterns.
- Extracts a city from a fixed list.
- Passes the city as a bound SQL parameter.
- Does not insert arbitrary user text into SQL.
- Does not use an LLM for unrestricted SQL generation.

---

## 📚 17. Documentation and Reports

| Resource | Description |
|---|---|
| [CFO Executive Memo](documentation/cfo_memo.pdf) | Business recommendation and city-wise implications |
| [Complete Project Report](report/Night_Owl_Report.pdf) | Consolidated 13-page project report |
| [CFO Memo Source](documentation/cfo_memo.md) | Markdown version |
| [Business Questions](documentation/business_questions.md) | Twelve questions, answers and caveats |
| [Results and Findings](documentation/results_and_findings.md) | Analytical results |
| [Unit Economics Report](documentation/phase3_report.md) | Detailed contribution and financial analysis |
| [Methodology](documentation/methodology.md) | Analytical methodology |
| [Cleaning Report](documentation/cleaning_report.md) | Data processing and validation |
| [Data Dictionary](documentation/data_dictionary.md) | Data definitions |
| [Known Limitations](documentation/known_limitations.md) | Inference and implementation limitations |
| [AI Usage Log](documentation/ai_usage_log.md) | AI assistance and validation record |
| [SQL Queries](backend/sql/) | Analytical query files |
| [Automated Tests](backend/tests/) | Testing suite |

---

## 🤖 18. AI Usage and Judgment

AI assistance was used during selected development activities, including implementation support, debugging, documentation and testing assistance.

The project's AI usage log records the development contributions, project-owner decisions and validation activities.

### Project Owner Responsibilities

The project owner was responsible for:

- Defining the business problem.
- Establishing project requirements.
- Developing the analytical approach.
- Making implementation decisions.
- Evaluating the analytical results.
- Reviewing dashboard behaviour.
- Interpreting business findings.
- Making final recommendations.

The AI usage documentation records project-owner decisions A1–A15.

### Validation Activities

- Independent CSV recounts.
- Synthetic edge-case tests.
- Injected-fault checks.
- Independent pandas recomputation.
- Statistical validation.
- Forecast backtesting.
- Leakage testing.
- API reconciliation.
- Browser testing.
- Dashboard visual review.

### AI Judgment Endpoint

The project exposes an AI Judgment endpoint:

`GET /api/v1/ai-judgment`

It provides an evidence-oriented summary of AI assistance, verification activities, identified mistakes and human-review requirements.

**Transparency note:** The AI usage log records that no independent human code review was documented. AI-assisted development and validation should not be interpreted as independent human code review.

---

## ⚠️ 19. Limitations

### Data and Inference

- No pre-launch night-period comparison or night-time control group.
- Only eight weeks of post-launch pilot observations.
- No evidence of long-term retention or seasonal stability.
- Experiment arms may share riders and stores, creating possible interference.
- Free-delivery lift weakened to approximately zero by W16.

### Financial Assumptions

- The ₹2,300 store-night cost may not be entirely avoidable.
- Support, wastage and payment costs are not supplied.
- Paid-only scenarios assume control-arm behaviour persists after the fee policy changes.
- Refunds are excluded from primary contribution margin and evaluated separately.

### Forecasting

- Only ten week-ahead evaluations.
- Model selection and scoring use the same backtests.
- Forecast intervals have not been demonstrated to be calibrated.
- Forecast pricing scenarios are assumptions, not observed outcomes.

### Product and Deployment

- Ask Your Data uses fixed SQL templates rather than arbitrary natural-language SQL generation.
- The API does not implement authentication or rate limiting.
- No production deployment configuration is included.
- The raw operational dataset is not committed.
- Testing was documented on Linux with Chromium.

These limitations should be considered before translating analytical recommendations into operational decisions.

---

## 🗺 20. Future Scope

Potential extensions to strengthen the analytical platform include:

- Longer-term night-delivery observation.
- Store-level operational cost validation.
- More robust acquisition-cohort analysis.
- Additional experiment designs for delivery fees and minimum basket values.
- Improved forecasting evaluation using additional holdout periods.
- API authentication and rate limiting.
- More extensive deployment and integration testing.
- Automated monitoring of store-level contribution thresholds.

These are potential future improvements, not claims about currently implemented functionality.

---

## 🔗 Project Links

<p align="center">
  <a href="https://zippto-night-owl-wb3qwq2w7cmfw4dofci2hp.streamlit.app/">LIVE DASHBOARD</a>
  &nbsp; · &nbsp;
  <a href="https://github.com/Shakti13-sys/Zipto-Night-Owl">GITHUB REPOSITORY</a>
</p>

<p align="center">
  <a href="documentation/cfo_memo.pdf">CFO EXECUTIVE MEMO</a>
  &nbsp; · &nbsp;
  <a href="report/Night_Owl_Report.pdf">COMPLETE PROJECT REPORT</a>
</p>

---

<p align="center">
  <b>ZIPTTO NIGHT OWL</b><br/>
  <i>Intelligence Beyond Business Hours.</i>
  <br/><br/>
  More orders do not automatically mean more profitable business.
</p>

<p align="right">
  <a href="#-zip tto-night-owl">Back to Top ↑</a>
</p>

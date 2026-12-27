ZIPTTO NIGHT OWL — Night Delivery Intelligence & Experiment Analytics
A decision-support analytics project evaluating whether quick-commerce delivery between 00:00 and 04:00 IST is operationally and financially sustainable.

Live Streamlit Dashboard · Source Repository · [CFO Executive Memo (PDF)](documentation/cfo_memo.pdf) · [Complete Project Report (PDF)](report/Night_Owl_Report.pdf)

The project studies four cities—Bengaluru, Hyderabad, Mumbai and Gurugram—using 16 weeks of operational data. The focused night-delivery pilot evaluation covers eight weeks, 28 September–22 November 2026 (weeks W9–W16). These periods are distinct: the 16-week dataset is the overall analytical base; the eight-week window is the post-launch pilot period.
The business question
Does operating quick-commerce deliveries between midnight and 4 AM create sustainable contribution, or does the additional order activity fail to cover the costs of serving customers overnight?

ZIPTTO NIGHT OWL combines data cleaning, SQL-based unit economics, a randomised free-delivery experiment, customer behaviour analysis, demand forecasting and executive decision support. The goal is not simply to measure night demand, but to distinguish order growth from profitable growth.
Executive findings
The figures below are taken from the updated consolidated report in [Night_Owl_Report.pdf](report/Night_Owl_Report.pdf) and the accompanying analysis documentation.
Finding	Verified result
Night contribution margin, pilot period	−₹6.32 lakh
Night contribution margin per delivered order	−₹21.52
Day contribution margin per delivered order	₹97.17
Night margin per order before allocated store-night cost	₹48.71
Allocated night store cost per night order	₹70.23
Night AOV vs day AOV	₹475.08 vs ₹575.30
Night on-time vs day on-time	80.31% vs 66.58%
Night refunds as share of GMV vs day	2.72% vs 1.81%
On-time caveat: night orders have a 15-minute promise and day orders a 10-minute promise. The on-time percentages are therefore not a like-for-like comparison and do not establish that night deliveries are faster.

Contribution-margin caveat: the primary margin follows the documented cost definition and excludes refunds. The refund-adjusted sensitivity is −₹34.44 per night order (versus ₹86.76 by day). Day contribution does not include a fixed daytime store cost because none is supplied in the dataset. The primary night/day comparison therefore has different fixed-cost treatment.
Experiment: more orders did not mean more profit
A randomised experiment assigned 20,902 users to control and 21,098 to free delivery (42,000 users total).
- Night orders per assigned user: 0.6501 control vs 0.7467 free delivery.
- Estimated night-order lift: 14.9% (95% CI: 10.2%–19.9%).
- Night contribution per assigned user before store cost: ₹40.30 control vs ₹27.82 free delivery, a ₹12.48 reduction in the free-delivery group.
- Estimated break-even lift required to cover the waived fee: 66%.
- The weekly lift faded from 36.6% in W9 to approximately 0% in W16; the report summarises the average lift as 22.4% in W9–W12 and 7.5% in W13–W16.
The experiment supports a causal conclusion about the free-delivery offer within the experiment's design; it does not establish that launching night delivery itself caused the observed night economics. The experiment also does not show that extra orders automatically improve profitability.
Customer behaviour
Metric	Result
Night customers	8,968
Night repeat rate (2+ night orders)	85.72%
Night orders per night customer	3.27
Night customers who also order by day	86.3%
These are descriptive results. Repeaters are self-selected, there are only eight weeks of post-launch observations, and the dataset has no acquisition cohorts. They should not be presented as causal retention evidence or proof of long-term habit formation.
Demand forecast
The selected model is Poisson log-trend with weekday. It forecasts 13,997 delivered night orders across W17–W20 (23 November–20 December 2026), with a backtested weekly MAE of 36.6 orders and MAPE of 1.02% across only 10 week-ahead evaluations. The model was selected on the same backtests used to score it, so the reported error is optimistic and the small evaluation sample limits confidence. Forecast pricing scenarios are modelled assumptions, not observed outcomes.
Business recommendation
The updated CFO memo recommends:
1. Do not expand night delivery in its current form and end free night delivery.
2. Continue paid night delivery only as a time-boxed trial in Bengaluru and Mumbai.
3. Plan to suspend night service in Gurugram and Hyderabad.
4. Use a stop rule of approximately 37 night orders per store-night, with weekly store-level margin reviews.
5. Before adding cities, test store consolidation and other fee or minimum-basket levels in a randomised design where contribution margin is the primary decision metric.
The modelled eight-week paid-only scenario is positive in Bengaluru (₹0.75 lakh), approximately break-even in Mumbai (−₹0.06 lakh; 95% CI −₹0.37 lakh to ₹0.25 lakh), and negative in Gurugram (−₹2.27 lakh) and Hyderabad (−₹2.11 lakh). These are exploratory, modelled policy estimates—not guaranteed results of a full rollout. They assume control-arm behaviour remains unchanged if all users pay, and assume the ₹2,300 store-night cost is avoidable when service is stopped. Operations must validate the avoidability assumption before acting on closure savings.
Dashboard and project deliverables
- Live dashboard — Overview, Unit Economics, Night vs Day, Experiment, Customers, Forecast, 12 Business Questions, Data Quality and CFO Memo.
- [CFO Executive Memo (PDF)](documentation/cfo_memo.pdf) — executive recommendation, city implications, risks and next steps.
- [Consolidated Project Report — `Night_Owl_Report.pdf`](report/Night_Owl_Report.pdf) — the 13-page combined PDF. Its first page is titled “CFO decision memo: Zippto Night Owl”, followed by results and findings, experiment analysis, customer analysis, forecast, 12 SQL-backed business answers, methodology, limitations and AI usage/validation documentation.
- [Source code — backend](backend/) — data pipeline, analytics, experiment, forecasting, FastAPI application, SQL and tests.
- [Source code — Streamlit dashboard](streamlit_app/) — dashboard application, theme, visual assets and aggregated dashboard data.
- [All SQL queries](backend/sql/) — 12 business-question queries, unit-economics queries and fixed-template Ask Your Data queries.
Key features
1. Data cleaning and validation
- Reads the source ZIP without modifying it and checks its SHA-256 hash before and after the build.
- Converts legacy POS timestamps from UTC to IST (UTC+05:30).
- Normalises 13 city spellings into four canonical cities.
- Deduplicates on order_id, removes test orders, and stores refunds separately while attributing each refund to its original order's date, city and segment.
- Builds auditable raw, clean, refund, reject, mart and validation tables in DuckDB.
- Includes independent CSV recounts, synthetic edge cases, injected-fault checks and build-time validation.
2. Unit economics and contribution margin
The documented per-order unit contribution is:
unit_cm = 0.22 × (gmv − discount)
          + delivery_fee
          − rider_cost
          − packaging_cost
Night contribution margin then subtracts ₹2,300 for each eligible night-enabled store-night, including store-nights with no orders. In this dataset, the pilot covers 16 night-enabled stores over 56 nights: 896 store-nights and ₹20,60,800 total store-night cost. That fixed cost is allocated across night orders for per-order reporting. Refunds are excluded from the primary margin and shown separately as a sensitivity.

The dashboard and SQL analysis provide comparisons by city, hour, week, customer segment and store-night, along with break-even order volumes.
3. Randomised free-delivery experiment
- Intention-to-treat comparison across all 42,000 assigned users, including users with no orders.
- Sample-ratio check and pre-assignment covariate balance checks.
- Per-user order and contribution metrics, confidence intervals and significance tests.
- Weekly lift analysis to assess how the effect changed over W9–W16.
- Modelled all-free and all-paid policy scenarios, clearly separated from observed experiment outcomes.
4. Customer analysis
- Night repeat behaviour and orders per night customer.
- Day/night customer overlap.
- Retention by first night-order week.
- Customer contribution segments, including contribution before and after allocated store cost.
All customer-retention outputs are descriptive; the dashboard explicitly notes self-selection and the lack of acquisition cohorts.
5. Twelve business questions
The project includes 12 documented SQL questions, with query files in [](backend/sql/questions/) and answers, result tables and caveats in [business_questions.md](documentation/business_questions.md).
#	Business question	Verified answer / headline
1	How many delivered orders are there after cleaning across all 16 weeks?	316,981
2	What is net GMV by city since launch?	Bengaluru ₹32.12M, Mumbai ₹29.16M, Gurugram ₹17.02M, Hyderabad ₹16.82M
3	What share of delivered orders since launch are night orders?	16.89%
4	What is night vs day AOV?	₹475.08 vs ₹575.30
5	What is night vs day on-time percentage?	80.31% vs 66.58%; promises differ (15 vs 10 minutes)
6	What is night vs day contribution margin per order?	−₹21.52 vs ₹97.17
7	Which city has the weakest night CM per order?	Hyderabad, −₹52.14; all four cities are negative under the current mix
8	What is the night repeat rate?	85.72%
9	What is the refund share of GMV?	Night 2.72%; day 1.81%
10	How many duplicate rows were removed?	3,702
11	How many raw rows are timestamped in UTC?	102,224
12	What was the free-delivery experiment's night-order lift?	14.85% point estimate; experiment report provides interval and significance
6. Demand forecasting
- Forecasts delivered night orders for W17–W20 (23 November–20 December 2026).
- Compares five candidate approaches using rolling-origin backtests.
- Reports weekly and daily error measures and forecast intervals.
- Includes city forecasts and pricing-policy scenarios.
The forecast is a short-horizon planning aid, not a validated long-term demand model. The backtest has only 10 evaluations and the selected model was chosen on the same backtests used for scoring.
7. FastAPI and Ask Your Data
The FastAPI service exposes versioned endpoints for health, overview, data quality, night-vs-day, unit economics, experiment, customers, business questions, forecast, memo and AI judgment. POST /api/v1/ask selects from a fixed set of validated SQL templates. User text is not inserted into SQL; only a city from a fixed list is passed as a bound parameter. Ask Your Data is template-based, not a general-purpose language model.
Technology stack
Layer	Technologies
Data warehouse	DuckDB
Querying	SQL
Data processing	Python, Pandas, NumPy
Statistics and experiment analysis	SciPy, Statsmodels
Forecasting	Python statistical modelling, rolling-origin backtesting
API	FastAPI, Pydantic, Uvicorn
Dashboard	Streamlit, Plotly
Testing	Pytest, independent recomputation and validation checks
Report generation	ReportLab, pypdf
Architecture
```mermaid
flowchart TD
    A[Source operational ZIP] --> B[Python ingestion and cleaning]
    B --> C[(DuckDB warehouse)]
    C --> D[SQL marts and 12 business questions]
    C --> E[Unit economics and store-night costing]
    C --> F[Experiment analysis]
    C --> G[Customer analysis]
    C --> H[Demand forecasting]
    D --> I[Computed analytics and report artifacts]
    E --> I
    F --> I
    G --> I
    H --> I
    I --> J[FastAPI endpoints]
    I --> K[Aggregated dashboard JSON]
    K --> L[Streamlit dashboard]
    J --> M[API consumers / Ask Your Data]
    I --> N[CFO memo and project report]
```
The Streamlit dashboard reads the committed, pre-aggregated streamlit_app/data/dashboard.json file. It can therefore run without access to raw order or customer rows. The reproducible backend build and API require the source dataset ZIP, which is not included in the repository.
Repository structure
.
├── README.md
├── requirements.txt
├── backend/
│   ├── analytics/       # Analytical frames, reports and cross-checks
│   ├── app/             # FastAPI routes, schemas, dashboard and Ask Your Data
│   ├── experiment/      # Randomised experiment analysis
│   ├── forecasting/    # Demand forecasting and scenarios
│   ├── pipeline/        # Ingestion, cleaning, marts and validation
│   ├── sql/
│   │   ├── ask/         # Fixed-template Ask Your Data queries
│   │   ├── economics/   # Unit economics and break-even queries
│   │   └── questions/   # Q1–Q12
│   ├── tests/           # API, pipeline, analytics and integration tests
│   └── build.py         # Rebuild analytics artifacts from raw data
├── streamlit_app/
│   ├── app.py           # Streamlit dashboard
│   ├── data/            # Aggregated dashboard.json (no raw customer rows)
│   ├── assets/          # Dashboard visual assets
│   ├── export_data.py   # Regenerate dashboard JSON after backend build
│   └── requirements.txt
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
└── report/
    ├── Night_Owl_Report.pdf
    └── make_report.py
There is no separate frontend/ directory in this repository; the implemented dashboard frontend is in streamlit_app/.
Run locally
Option A — Run the dashboard using the committed aggregate data
This is the quickest way to explore the dashboard. It does not require the raw dataset.
git clone https://github.com/Shakti13-sys/Zippto-Night-Owl.git
cd Zippto-Night-Owl

python -m venv .venv
# Windows PowerShell:
.venv\Scripts\Activate.ps1
# macOS / Linux:
# source .venv/bin/activate

pip install -r streamlit_app/requirements.txt
streamlit run streamlit_app/app.py
Option B — Rebuild the warehouse, analytics and dashboard data
The raw dataset is not committed. Obtain the authorised source ZIP separately and place it at:
data/raw/zippto_night_owl_v1_1.zip
Then install the project dependencies and rebuild:
pip install -r requirements.txt
python -m backend.build
python -m streamlit_app.export_data
python -m pytest -q
backend.build checks the source ZIP hash and build validations before publishing the DuckDB warehouse and analytics artifacts. streamlit_app.export_data regenerates the aggregated dashboard JSON from those artifacts.
Run the FastAPI service
After completing Option B:
uvicorn backend.app.main:app --reload
The API is available at http://127.0.0.1:8000; interactive API documentation is at http://127.0.0.1:8000/docs.

Selected endpoints:
GET  /api/v1/health
GET  /api/v1/overview
GET  /api/v1/data-quality
GET  /api/v1/night-vs-day
GET  /api/v1/unit-economics
GET  /api/v1/experiment
GET  /api/v1/customers
GET  /api/v1/business-questions
GET  /api/v1/forecast
GET  /api/v1/memo
GET  /api/v1/ai-judgment
POST /api/v1/ask
Documentation and reports
- [CFO Executive Memo — PDF](documentation/cfo_memo.pdf)
- [Consolidated Project Report — `Night_Owl_Report.pdf`](report/Night_Owl_Report.pdf)
- [CFO memo — Markdown source](documentation/cfo_memo.md)
- [Results and findings](documentation/results_and_findings.md)
- [12 business questions, answers and SQL](documentation/business_questions.md)
- [Unit economics and detailed analysis](documentation/phase3_report.md)
- [Methodology](documentation/methodology.md)
- [Data cleaning report](documentation/cleaning_report.md)
- [Data dictionary](documentation/data_dictionary.md)
- [Known limitations](documentation/known_limitations.md)
- [AI usage and validation log](documentation/ai_usage_log.md)
- [AI Judgment implementation](backend/app/content.py) · API route: GET /api/v1/ai-judgment
- [SQL query directory](backend/sql/)
- [Automated tests](backend/tests/)
AI usage disclosure and AI judgment
The repository's standalone [AI usage and validation log](documentation/ai_usage_log.md) records that the analysis, documentation and code were produced with assistance from Claude, while the project owner made the A1–A15 decisions. It documents validation work including independent CSV recounts, synthetic edge cases, injected faults, independent recomputation of analytics, statistical checks, forecast backtesting, API reconciliation and browser review. It also records that no independent human code review is documented and identifies mistakes found and corrected during development.

The FastAPI AI Judgment endpoint (GET /api/v1/ai-judgment) exposes the project's documented assistance areas, verified outputs, correctness checks, known mistakes and human-review requirements. It is an evidence and accountability summary, not a claim that the system or analysis is free of AI assistance.
Limitations and interpretation notes
- There is no night-time control group and no pre-launch night-period comparison. Night-delivery profitability is an accounting analysis, not a causal estimate of the effect of launching night operations.
- Only eight post-launch weeks are available. Seasonality, holiday effects and long-run retention cannot be established.
- The free-delivery experiment tests the fee waiver, not the launch of night delivery. Users may share riders and stores across experiment arms, creating possible interference.
- The free-delivery lift had faded to approximately zero by W16.
- The ₹2,300 store-night cost is assumed to be avoidable in closure scenarios; this requires operational confirmation.
- Paid-only scenarios assume control-arm behaviour would persist if all users paid. Customer behaviour may change when free delivery is removed.
- The primary contribution margin excludes refunds; the refund-adjusted sensitivity is worse.
- Forecast model selection and scoring use the same small set of backtests; reported errors are optimistic and forecast intervals are not proven calibrated.
- Ask Your Data supports fixed query templates, not arbitrary natural-language SQL generation.
- The API has no authentication, rate limiting or deployment configuration. It should be run locally or behind appropriate access controls.
- No independent human code review is recorded in the AI usage log.
Project repository: Shakti13-sys/Zippto-Night-Owl. The source dataset is not included in this repository.

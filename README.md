<div align="center">

# ZIPTTO NIGHT OWL

### Intelligence Beyond Business Hours

**A data-driven investigation into the economics of 10-minute grocery delivery between midnight and 4 AM.**

An end-to-end analytics project combining data engineering, SQL, statistical experimentation, unit economics, forecasting and interactive business intelligence.

<br>

[**🚀 Live Dashboard**](https://zippto-night-owl-wb3qwq2w7cmfw4dofci2hp.streamlit.app/) ·
[**📊 CFO Executive Memo**](documentation/cfo_memo.pdf) ·
[**📄 Complete Project Report**](report/Night_Owl_Report.pdf) ·
[**💻 Source Code**](https://github.com/Shakti13-sys/Zipto-Night-Owl)

<br>

![Python](https://img.shields.io/badge/Python-3.12-blue?logo=python&logoColor=white)
![SQL](https://img.shields.io/badge/SQL-DuckDB-yellow?logo=duckdb&logoColor=black)
![FastAPI](https://img.shields.io/badge/API-FastAPI-009688?logo=fastapi&logoColor=white)
![Streamlit](https://img.shields.io/badge/Dashboard-Streamlit-FF4B4B?logo=streamlit&logoColor=white)
![Pandas](https://img.shields.io/badge/Analysis-Pandas-150458?logo=pandas&logoColor=white)
![Status](https://img.shields.io/badge/Status-Completed-success)

</div>

---

## 01 · The Business Problem

Zippto, a 10-minute grocery delivery platform, launched midnight-to-4 AM delivery across four cities. During the eight-week pilot, delivery fees were waived for a randomly selected half of users.

Two competing questions emerged:

- **Finance:** Is night delivery generating sustainable contribution margin, or consuming cash?
- **Growth:** Does free night delivery create repeat ordering habits that justify its cost?

The objective was to investigate both perspectives using operational data, financial modelling and a randomised experiment—and translate the findings into a practical business recommendation.

### Project Scope

| Parameter | Details |
|---|---|
| Business | Zippto – 10-minute grocery delivery |
| Cities | Bengaluru, Mumbai, Gurugram, Hyderabad |
| Night window | 00:00–04:00 IST |
| Dataset period | 16 weeks |
| Pilot period | 8 weeks |
| Dataset size | Approximately 300,000 orders |
| Experiment | Free delivery vs control |
| Primary objective | Evaluate night-delivery profitability |

---

## 02 · Executive Findings

The analysis found that night delivery was not financially sustainable under the existing operating model.

| Metric | Finding |
|---|---:|
| Night contribution margin | −₹6.32 lakh |
| Night contribution per order | −₹21.52 |
| Day contribution per order | ₹97.17 |
| Night orders per assigned user lift | +14.9% |
| Change in night contribution per user | −₹12.48 |
| Store-nights covering fixed cost | 141 / 896 |

### What the numbers indicate

- Free delivery increased night ordering, but the additional volume did not compensate for the reduction in contribution.
- The experimental order lift weakened over the observation period.
- Store-night operating costs were a major constraint on profitability.
- Paid-delivery economics differed considerably across cities.

### Business Recommendation

Discontinue free night delivery. Continue paid night delivery as a monitored, time-bound trial in Bengaluru and Mumbai, while planning to phase out operations in Gurugram and Hyderabad.

**Read the full reasoning:** [CFO Executive Memo](documentation/cfo_memo.pdf)

---

## 03 · Key Features

<table>
<tr>
<td width="50%">

### 🧹 Data Quality Pipeline

- Duplicate detection and removal
- City-name standardisation
- UTC and IST timestamp handling
- Refund and test-order treatment
- Data-quality checks and validation

</td>
<td width="50%">

### 💰 Unit Economics

- Revenue after discounts
- Rider and packaging costs
- Store-night operating costs
- City and hour-band comparisons
- Break-even analysis

</td>
</tr>
<tr>
<td>

### 🧪 Experiment Analysis

- Randomisation checks
- Treatment and control comparison
- Conversion and frequency analysis
- Confidence intervals and significance
- Novelty-effect investigation

</td>
<td>

### 📈 Forecasting

- Four-week night-demand forecast
- Time-based trend analysis
- Model evaluation
- Backtesting and error metrics

</td>
</tr>
<tr>
<td>

### 📊 Interactive Dashboard

- City and time filters
- Weekly performance
- Customer insights
- Experiment results
- Business performance indicators

</td>
<td>

### 💬 Ask Your Data

- Structured business questions
- Predefined SQL-based queries
- Analytical results through the dashboard

</td>
</tr>
</table>

---

## 04 · Live Dashboard

<div align="center">

### Explore Night Delivery Intelligence

[**OPEN THE LIVE STREAMLIT DASHBOARD →**](https://zippto-night-owl-wb3qwq2w7cmfw4dofci2hp.streamlit.app/)

</div>

The dashboard provides an interactive view of the pilot's operational and financial performance.

**Dashboard areas include:**

- Overview
- Data Quality
- Night vs Day
- Unit Economics
- Experiment Analysis
- Customer Insights
- Business Questions
- Demand Forecast
- Ask Your Data
- CFO Memo
- AI Judgment

The deployed dashboard uses a compact aggregated data file rather than exposing individual order or customer records. It can therefore run without the original raw dataset.

---

## 05 · Analytical Methodology

### Data Preparation

The raw dataset was examined and cleaned before analysis.

Key preparation steps included:

1. Identifying duplicate order records.
2. Standardising inconsistent city names.
3. Handling mixed UTC and IST timestamps.
4. Separating refunds from delivered orders.
5. Identifying and excluding test orders.
6. Validating cleaned records and transformation rules.

### Contribution Margin

The contribution-margin calculation follows the specified project cost model:

```text
Net GMV = GMV - Discounts

Contribution Margin =
    (0.22 × Net GMV)
    + Delivery Fee
    - Rider Cost
    - Packaging Cost
    - Store-Night Cost
```

The ₹2,300 store-night cost is allocated across eligible store-nights, including nights with zero orders.

### Experiment Analysis

The randomised experiment compares users assigned to free delivery against users in the control group.

The analysis examines:

- Randomisation balance
- Night-order frequency
- Conversion
- Average order value
- Contribution margin
- Statistical significance
- Confidence intervals
- Changes in treatment effect over time

---

## 06 · The 12 Business Questions

The project answers all 12 questions specified in the assignment.

| # | Business Question |
|---|---|
| 01 | How many delivered orders remain after cleaning? |
| 02 | What is net GMV by city since launch? |
| 03 | What share of orders are placed at night? |
| 04 | How does average order value compare between night and day? |
| 05 | What is the on-time delivery percentage for night and day? |
| 06 | What is contribution margin per order for night and day? |
| 07 | Which city has the most negative night contribution margin? |
| 08 | What percentage of night customers place repeat orders? |
| 09 | How do refund rates compare between night and day? |
| 10 | How many duplicate order rows were removed? |
| 11 | How many raw rows contain UTC timestamps? |
| 12 | What is the free-delivery experiment's impact on night ordering? |

The corresponding SQL queries are available in [`backend/sql/`](backend/sql/).

Detailed answers, calculations and methodology are included in the [Complete Project Report](report/Night_Owl_Report.pdf).

---

## 07 · Technology Stack

| Area | Technologies |
|---|---|
| Programming | Python |
| Data Processing | Pandas, NumPy |
| SQL Analytics | DuckDB |
| Statistical Analysis | SciPy, Statsmodels |
| Backend | FastAPI |
| Dashboard | Streamlit, Plotly |
| Forecasting | Statistical time-series modelling |
| Testing | Pytest |
| Version Control | Git, GitHub |

---

## 08 · System Architecture

```mermaid
flowchart TD
    A["Raw Dataset"] --> B["Data Cleaning Pipeline"]
    B --> C["Cleaned Analytical Data"]
    C --> D["DuckDB Analytics"]
    D --> E["Business Questions"]
    D --> F["Unit Economics"]
    D --> G["Experiment Analysis"]
    D --> H["Customer Insights"]
    D --> I["Demand Forecast"]

    E --> J["Analytical Results"]
    F --> J
    G --> J
    H --> J
    I --> J

    J --> K["FastAPI Backend"]
    J --> L["Streamlit Dashboard"]

    K --> M["Dashboard Integration"]
    L --> M
    M --> N["Business Recommendations"]
    N --> O["CFO Decision Memo"]
```

---

## 09 · Project Structure

```text
Zipto-Night-Owl/
│
├── backend/
│   ├── sql/
│   │   └── Business-question and economics queries
│   ├── Pipeline and analytics modules
│   ├── Experiment analysis
│   ├── Forecasting
│   └── Tests
│
├── streamlit_app/
│   ├── app.py
│   ├── Dashboard modules
│   └── requirements.txt
│
├── documentation/
│   ├── cfo_memo.pdf
│   ├── ai_usage_log.md
│   ├── Cleaning and audit documentation
│   ├── Methodology
│   └── Analysis reports
│
├── report/
│   └── Night_Owl_Report.pdf
│
├── data/
│   └── Raw dataset location (not included)
│
├── requirements.txt
└── README.md
```

---

## 10 · Run Locally

### Prerequisites

- Python 3.12
- Git
- Original project dataset

### Clone the Repository

```bash
git clone https://github.com/Shakti13-sys/Zipto-Night-Owl.git

cd Zipto-Night-Owl
```

### Install Dashboard Dependencies

```bash
pip install -r streamlit_app/requirements.txt
```

### Start the Dashboard

```bash
streamlit run streamlit_app/app.py
```

### Rebuild from Raw Data

Place the original dataset ZIP at:

```text
data/raw/zippto_night_owl_v1_1.zip
```

Install the project dependencies:

```bash
pip install -r requirements.txt
```

Run the analytical pipeline:

```bash
python -m backend.build
```

Export the dashboard data:

```bash
python -m streamlit_app.export_data
```

Run the test suite:

```bash
python -m pytest -q
```

**Note:** The original dataset is not included in this public repository.

---

## 11 · Project Reports and Documentation

| Resource | Description |
|---|---|
| [CFO Executive Memo](documentation/cfo_memo.pdf) | Final business recommendation and supporting evidence |
| [Complete Project Report](report/Night_Owl_Report.pdf) | Detailed analysis, methodology, results and limitations |
| [SQL Queries](backend/sql/) | Queries for business questions and unit economics |
| [AI Usage Log](documentation/ai_usage_log.md) | AI assistance, validation process and identified mistakes |

---

## 12 · AI Usage and Analytical Judgment

AI tools were used as supporting resources during selected implementation, debugging and documentation tasks.

The project owner directed the analytical workflow, established business requirements, reviewed outputs, investigated inconsistencies and made the final business decisions.

AI-assisted outputs were checked using independent calculations, regression tests, synthetic test cases, statistical cross-checks and application testing.

The validation log documents specific implementation mistakes, how they were identified and the corrections made.

Further details are available in [`documentation/ai_usage_log.md`](documentation/ai_usage_log.md).

---

## 13 · Limitations

The findings should be interpreted within the limits of the available data and assumptions.

- No night-time control group or pre-launch night baseline was available for establishing causal night-delivery profitability.
- Store-night cost avoidability requires confirmation from Operations.
- All-paid scenarios rely on assumptions about how users behave when free delivery is removed.
- The pilot covers eight weeks and does not establish long-term retention or seasonal effects.
- Refund sensitivity affects the estimated night contribution margin.
- Forecast performance is based on a limited backtesting window.

These limitations are considered in the final recommendation rather than treated as established business outcomes.

---

## 14 · Final Takeaway

The analysis demonstrates why increased order volume does not necessarily translate into improved profitability.

Free delivery generated a measurable increase in night ordering, but the contribution impact and fixed store-night costs made the existing model financially unattractive.

The recommended approach is to discontinue free night delivery, retain paid operations only where the economics justify further testing, and evaluate store-level performance before considering expansion.

<div align="center">

---

### ZIPTTO NIGHT OWL

**Intelligence Beyond Business Hours.**

*Turning operational data into business decisions.*

[Live Dashboard](https://zippto-night-owl-wb3qwq2w7cmfw4dofci2hp.streamlit.app/) ·
[Project Repository](https://github.com/Shakti13-sys/Zipto-Night-Owl)

</div>

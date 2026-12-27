# ZIPTTO NIGHT OWL
### Night Delivery Intelligence & Experiment Analytics

**A data-driven decision support system for evaluating the profitability, sustainability and performance of Zippto's night-delivery pilot.**

[![Live Dashboard](https://img.shields.io/badge/Live%20Dashboard-Open-brightgreen)](https://zippto-night-owl-wb3qwq2w7cmfw4dofci2hp.streamlit.app/)

---

## 1. Project Overview

Zippto, a 10-minute grocery delivery platform, introduced midnight-to-4 AM delivery across four Indian cities.

The objective of this project is to evaluate whether the night-delivery model is financially sustainable, whether free delivery improves customer activity, and which cities should continue operating.

ZIPTTO NIGHT OWL combines data engineering, statistical analysis, experimentation, forecasting and business intelligence to turn operational data into actionable business recommendations.

### Business Scope

| Parameter | Details |
|---|---|
| Business | Zippto – 10-minute grocery delivery |
| Cities | Bengaluru, Mumbai, Gurugram, Hyderabad |
| Night Window | 12 AM – 4 AM IST |
| Dataset | Approximately 300,000 orders |
| Observation Period | 16 weeks |
| Pilot Evaluation | 8 weeks |
| Experiment | Free delivery vs Control |

---

## 2. Key Findings

The analysis identifies a significant gap between night-time order growth and actual profitability.

| Metric | Finding |
|---|---:|
| Night Contribution Margin | −₹6.32 lakh |
| Night Contribution per Order | −₹21.52 |
| Day Contribution per Order | +₹97.17 |
| Store-nights covering fixed costs | 141 of 896 |
| Free delivery order lift per assigned user | +14.9% |
| Free delivery contribution impact per assigned user | −₹12.48 |
| Estimated break-even volume | Approximately 37 orders/store-night |

### Business Recommendation

- Discontinue free night delivery in its current form.
- Continue paid night delivery as a time-bound trial in Bengaluru and Mumbai.
- Plan to phase out operations in Gurugram and Hyderabad, subject to store-level validation and fixed-cost avoidability.
- Monitor contribution margin, order density, refunds and customer behaviour before considering expansion.

These recommendations are based on the executed analysis and should be interpreted alongside the project's assumptions and limitations.

---

## 3. Key Features

- **Data Quality Auditing:** Identifies duplicates, inconsistent records, test orders, refund treatment and timestamp issues.
- **Data Pipeline:** Reproducible cleaning and transformation using Python and DuckDB.
- **Unit Economics:** Evaluates contribution margin across cities and time periods.
- **Experiment Analysis:** Compares free delivery and control groups using statistical testing and confidence intervals.
- **Customer Insights:** Studies customer activity and repeat behaviour.
- **Demand Forecasting:** Estimates future night-delivery performance.
- **Business Questions:** Answers 12 predefined business questions using analytical queries.
- **Interactive Dashboard:** Presents business performance through filters and visualisations.
- **CFO Decision Support:** Converts analytical findings into a business recommendation.

---

## 4. Analytical Methodology

### Data Quality

The pipeline evaluates data consistency and applies documented cleaning rules, including duplicate handling, city standardisation, timezone treatment, refunds and test-order filtering.

### Unit Economics

Contribution margin is evaluated at order and store-night levels, accounting for relevant variable costs and fixed store-night operating costs.

Store-nights without orders are also considered to avoid overstating profitability.

### Experiment Analysis

The free-delivery experiment is evaluated against the control group using:

- Order activity and conversion behaviour
- Average order value
- Contribution margin
- Statistical significance
- Confidence intervals
- Novelty and time-based effects

### Forecasting

Historical data is used to estimate future demand and contribution margin under alternative delivery-policy scenarios.

---

## 5. Business Questions

The project answers 12 business questions covering:

- Night versus day performance
- City-level profitability
- Hourly order patterns
- Store-night economics
- Customer repeat behaviour
- Free-delivery experiment outcomes
- Contribution margin
- Cost recovery
- Refund sensitivity
- Demand patterns
- Forecasted performance
- Business sustainability

The corresponding analytical queries and results are included in the repository.

---

## 6. Technology Stack

| Area | Technologies |
|---|---|
| Programming | Python |
| Data Processing | Pandas, NumPy |
| Analytical Database | DuckDB |
| Backend | FastAPI |
| Dashboard | Streamlit |
| Visualisation | Plotly |
| Statistical Analysis | SciPy, Statsmodels |
| Testing | Pytest |
| Version Control | Git, GitHub |

---

## 7. Project Architecture

```text
                 Raw Business Data
                         |
                         v
                 Data Quality Audit
                         |
                         v
                  Cleaning Pipeline
                         |
                         v
                      DuckDB
                         |
             +-----------+-----------+
             |           |           |
             v           v           v
         Unit        Experiment   Forecasting
       Economics      Analysis
             |           |           |
             +-----------+-----------+
                         |
                         v
                  FastAPI Backend
                         |
                         v
                Streamlit Dashboard
                         |
                         v
               Business Recommendations
```

---

## 8. Repository Structure

```text
Zippto-Night-Owl/
│
├── backend/
│   ├── analytics/
│   ├── pipeline/
│   └── sql/
│
├── documentation/
│   └── cfo_memo.pdf
│
├── report/
│   └── Night_Owl_Report.pdf
│
├── streamlit_app/
│   └── app.py
│
├── tests/
│
├── requirements.txt
├── README.md
└── .gitignore
```

*This is a high-level overview. Refer to the repository for the complete implementation.*

---

## 9. Live Dashboard

Explore the interactive business intelligence dashboard:

**[Open ZIPTTO NIGHT OWL Dashboard](https://zippto-night-owl-wb3qwq2w7cmfw4dofci2hp.streamlit.app/)**

The dashboard provides an interactive view of the project's analytical findings and business performance.

---

## 10. Project Documentation

| Document | Access |
|---|---|
| CFO Executive Memo | [View CFO Memo](documentation/cfo_memo.pdf) |
| Complete Project Report | [View Project Report](report/Night_Owl_Report.pdf) |
| SQL Queries | [Explore SQL Source Code](backend/sql/) |

---

## 11. Run Locally

### Prerequisites

- Python 3.12
- Git
- pip

### Clone the Repository

```bash
git clone https://github.com/Shakti13-sys/Zippto-Night-Owl.git
cd Zippto-Night-Owl
```

### Create a Virtual Environment

Windows:

```bash
python -m venv .venv
.venv\Scripts\activate
```

### Install Dependencies

```bash
pip install -r requirements.txt
```

### Run the Dashboard

```bash
python -m streamlit run streamlit_app/app.py
```

### Run the Backend

Use the backend entry point configured in the repository:

```bash
uvicorn backend.main:app --reload
```

*If the backend entry-point differs, use the corresponding module path.*

---

## 12. AI Judgment

AI tools were used as supporting assistance during selected technical tasks, including debugging, reviewing analytical logic and documentation. The project owner remained responsible for development decisions, dashboard design, verification and final business interpretation.

**How the outputs were checked:**
- Analytical results were compared with independent calculations.
- Data-cleaning results were checked through recounts and regression tests.
- Pipeline outputs and dashboard figures were reviewed against the underlying results.

**One instance where AI was wrong:**

An initial duplicate-classification approach produced an incorrect split between exact and other duplicates. The total duplicate count matched, but the categories did not. This was identified through an independent recount of the original data. The comparison logic was corrected and a regression test was added.

**Key takeaway:** AI-generated suggestions and outputs were treated as assistance, not as automatically correct results. Verification was necessary before using them in the final analysis.

---

## 13. Limitations

- The pilot observation period is limited.
- No separate night-time pre-launch or control baseline is available for every comparison.
- Fixed store-night cost avoidability requires operational confirmation.
- Forecast estimates depend on historical patterns and scenario assumptions.
- Experiment results should be interpreted with their confidence intervals and limitations.

---

## 14. Final Takeaway

ZIPTTO NIGHT OWL demonstrates how data analytics can move beyond order growth and evaluate the actual economics of a business decision.

The central finding is that higher night-time order activity does not automatically translate into profitability.

The project provides an analytical foundation for deciding where night delivery should continue, where it should be reconsidered, and what needs to improve before expansion.

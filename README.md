# ZIPTTO NIGHT OWL
### Night Delivery Intelligence & Experiment Analytics

**Are night orders making or losing money?**

A data-driven analytics project evaluating the profitability, customer behaviour and sustainability of Zippto's midnight-to-4 AM delivery pilot across four cities.

**Built by:** Shakti Rajora

---

## 🔗 Project Links

- **Live Dashboard:** https://zippto-night-owl-wb3qwq2w7cmfw4dofci2hp.streamlit.app/
- **Project Report:** [Download Project Report](report/Zippto_Night_Owl_Report.pdf)
- **SQL Queries:** [Explore SQL Files](backend/sql/)

---

## 1. Project Overview

Zippto launched night-time grocery delivery between midnight and 4 AM across Bengaluru, Mumbai, Gurugram and Hyderabad.

The objective of this project was to evaluate whether night delivery was financially sustainable and whether offering free delivery improved order activity enough to justify its cost.

The analysis covers approximately 340,249 raw records across 16 weeks, including an eight-week night-delivery pilot.

After cleaning and validation, the dataset contained **316,981 delivered orders**.

---

## 2. Key Findings

| Metric | Result |
|---|---:|
| Night contribution margin (8 weeks) | −₹6.32 lakh |
| Night contribution margin per order | −₹21.52 |
| Day contribution margin per order | +₹97.17 |
| Free-delivery order lift | +14.85% |
| Contribution margin impact per assigned user | −₹12.48 |
| Store-nights covering fixed cost | 141 / 896 |

### Main takeaway

Free delivery increased night orders, but the additional order volume was insufficient to compensate for the reduction in contribution margin.

The treatment lift also weakened over time, reaching approximately zero in week 16.

---

## 3. Business Recommendation

The analysis recommends:

1. End free night delivery.
2. Continue paid night delivery as a limited four-week trial in Bengaluru and Mumbai.
3. Plan to phase out night operations in Gurugram and Hyderabad.
4. Monitor store-level contribution margin and order density.
5. Verify the avoidability of fixed store-night operating costs before making closure decisions.

Paid-delivery city results are modelled scenarios, not observed outcomes from switching every customer to paid delivery.

---

## 4. Project Features

- Data cleaning and validation
- Duplicate detection and handling
- UTC-to-IST timestamp conversion
- City-name standardisation
- Contribution margin and unit economics
- City-wise and time-based profitability analysis
- Free-delivery A/B experiment analysis
- Confidence intervals and statistical testing
- Customer behaviour analysis
- Demand forecasting and pricing scenarios
- 12 business questions with SQL-based analysis
- Interactive Streamlit dashboard
- FastAPI backend

---

## 5. Technology Stack

| Category | Technologies |
|---|---|
| Programming | Python |
| Data Analysis | Pandas, NumPy |
| Database | DuckDB |
| Querying | SQL |
| Statistics | SciPy, Statsmodels |
| Backend | FastAPI |
| Dashboard | Streamlit, Plotly |
| Testing | Pytest |
| Version Control | Git, GitHub |

---

## 6. Project Architecture

```text
Raw Dataset
    |
    v
Data Cleaning & Validation
    |
    v
DuckDB Database
    |
    +---- SQL Business Analysis
    |
    +---- Unit Economics
    |
    +---- Experiment Analysis
    |
    +---- Customer Insights
    |
    +---- Demand Forecasting
    |
    v
Aggregated Analytical Results
    |
    v
Streamlit Dashboard
```

FastAPI provides an additional backend interface for analytical functionality.

---

## 7. Repository Structure

```text
Zippto-Night-Owl/
│
├── backend/
│   ├── pipeline/
│   ├── sql/
│   ├── experiment/
│   ├── forecasting/
│   ├── app/
│   ├── tests/
│   └── build.py
│
├── streamlit_app/
│
├── documentation/
│
├── report/
│   └── Zippto_Night_Owl_Report.pdf
│
├── readme-assets/
│
├── requirements.txt
└── README.md
```

---

## 8. Run Locally

### Clone the repository

```bash
git clone https://github.com/Shakti13-sys/Zippto-Night-Owl.git
cd Zippto-Night-Owl
```

### Create a virtual environment

```bash
python -m venv .venv
```

### Activate it

Windows:

```powershell
.venv\Scripts\activate
```

macOS/Linux:

```bash
source .venv/bin/activate
```

### Install dependencies

```bash
pip install -r requirements.txt
```

### Run the dashboard

```bash
python -m streamlit run streamlit_app/app.py
```

The original dataset is not included in the repository. Rebuilding the pipeline requires placing the authorised dataset at the expected location under `data/raw/`.

---

## 9. Limitations

- The night-delivery pilot covers only eight weeks.
- Night-versus-day comparisons are descriptive, not causal.
- Paid-only scenarios assume control-group behaviour generalises to all users.
- Fixed-cost savings depend on actual operational avoidability.
- Forecasts have limited historical backtesting observations.

These limitations are considered while interpreting the results and making recommendations.

---

## 10. AI Usage & Validation

AI tools assisted with code development, SQL, dashboard implementation, debugging and documentation.

Generated outputs were independently reviewed through:

- Pandas calculations and reconciliation.
- SQL result validation.
- Data-quality recounts.
- Regression tests.
- Statistical checks.
- API testing.
- Manual dashboard review.

Errors identified during development were corrected and revalidated before finalising the results.

---

## Author

**Shakti Rajora**

[GitHub Profile](https://github.com/Shakti13-sys)

---

*ZIPTTO NIGHT OWL — Turning night-delivery data into business decisions.*

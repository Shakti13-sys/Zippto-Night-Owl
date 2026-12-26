# Zippto Night Owl

Decision support for Zippto's night-delivery pilot: a reproducible DuckDB pipeline, FastAPI backend and Streamlit dashboard.

**Finding:** Night delivery had a contribution margin of −₹6.32 lakh over its first 8 weeks, and free delivery raised orders while lowering margin. Recommendation and evidence: [CFO Executive Memo](documentation/cfo_memo.pdf).

## Live Dashboard (Streamlit)

🚀 **[Open Live Zippto Night Owl Dashboard](https://zippto-night-owl-wb3qwq2w7cmfw4dofci2hp.streamlit.app/)**

Explore the interactive dashboard to understand night-delivery performance, unit economics, customer insights, experiment results and demand forecasts.

The dashboard uses a small aggregated file (no order or customer rows), so it runs without the original dataset.

### Run Locally

```bash
pip install -r streamlit_app/requirements.txt
streamlit run streamlit_app/app.py
```

## Project Reports

- [CFO Executive Memo](documentation/cfo_memo.pdf)
- [Complete Night Owl Project Report](report/Night_Owl_Report.pdf)

## SQL Queries

The SQL queries for the 12 business questions and unit-economics analysis are available in [backend/sql/](backend/sql/).

## AI Usage Disclosure

This project's code, analysis and drafts were produced with the assistance of an AI assistant. Details, verification and mistakes found are documented in [AI Usage Log](documentation/ai_usage_log.md).

## Rebuild from Raw Data

Place the dataset ZIP at:

`data/raw/zippto_night_owl_v1_1.zip`

Then run:

```bash
pip install -r requirements.txt
python -m backend.build
python -m streamlit_app.export_data
python -m pytest -q
```

**Note:** The original dataset is not included in this repository.

## Project Structure

| Folder | Contents |
|---|---|
| `backend/sql/` | 12 business questions and unit-economics queries |
| `backend/` | Cleaning pipeline, experiment analysis, forecasting and tests |
| `streamlit_app/` | Interactive Streamlit dashboard |
| `documentation/` | Findings, CFO memo, methodology, limitations and AI usage |
| `report/` | Complete project report PDF |

---

**ZIPTTO NIGHT OWL — Intelligence Beyond Business Hours.**

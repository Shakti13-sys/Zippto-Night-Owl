# Zippto Night Owl

Decision support for Zippto's night-delivery pilot: a reproducible DuckDB pipeline, FastAPI backend and Streamlit dashboard.

**Finding:** night delivery had a contribution margin of −₹6.32 lakh over its first 8 weeks, and free delivery raised orders while lowering margin. Recommendation and evidence: [`documentation/cfo_memo.pdf`](documentation/cfo_memo.pdf).

## Live dashboard (Streamlit)
`streamlit_app/app.py` shows the results from a small aggregated file (no order or customer rows), so it runs without the dataset:

```bash
pip install -r streamlit_app/requirements.txt
streamlit run streamlit_app/app.py
```
SQL: [`backend/sql/`](backend/sql/). Report with CFO memo: [`report/Night_Owl_Report.pdf`](report/Night_Owl_Report.pdf).

AI assistance: this project's code, analysis and drafts were produced with an AI assistant. Details and mistakes found: [`documentation/ai_usage_log.md`](documentation/ai_usage_log.md).

## Rebuild from the raw data
Place the dataset ZIP at `data/raw/zippto_night_owl_v1_1.zip`, then:

```bash
pip install -r requirements.txt
python -m backend.build
python -m streamlit_app.export_data
python -m pytest -q
```

## Contents
| Folder | What is in it |
|---|---|
| `backend/sql/` | The 12 business questions and unit-economics queries |
| `backend/` | Cleaning pipeline, experiment, forecast and tests |
| `streamlit_app/` | Live dashboard |
| `documentation/` | Findings, CFO memo, method, limitations, AI usage |
| `report/` | Submission report PDF |

The dataset is not included.

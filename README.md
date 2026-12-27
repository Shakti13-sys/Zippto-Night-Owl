<a id="top"></a>
<p align="center"><img src="readme-assets/banner.svg" alt="Zippto Night Owl" width="100%"></p>

<p align="center">
  <img src="https://readme-typing-svg.demolab.com?font=Fira+Code&size=20&duration=2800&pause=900&color=52C97E&center=true&vCenter=true&width=720&lines=Are+night+orders+making+or+losing+money%3F;340%2C249+raw+rows+%E2%86%92+316%2C981+delivered+orders;SQL+%7C+A%2FB+test+%7C+Forecast+%7C+CFO+memo" alt="Project highlights">
</p>

<p align="center">
  <a href="https://zippto-night-owl-wb3qwq2w7cmfw4dofci2hp.streamlit.app/"><img src="https://img.shields.io/badge/▶_Live_Demo-52C97E?style=for-the-badge" alt="Live demo"></a>
  <a href="Night_Owl_Report.pdf"><img src="https://img.shields.io/badge/📄_Report_+_CFO_Memo-2F6BED?style=for-the-badge" alt="Report"></a>
  <a href="backend/sql/"><img src="https://img.shields.io/badge/🗄_SQL-F2B85B?style=for-the-badge" alt="SQL"></a>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white" alt="Python">
  <img src="https://img.shields.io/badge/DuckDB-analytics-FFF000?logo=duckdb&logoColor=black" alt="DuckDB">
  <img src="https://img.shields.io/badge/Streamlit-dashboard-FF4B4B?logo=streamlit&logoColor=white" alt="Streamlit">
  <img src="https://img.shields.io/badge/FastAPI-API-009688?logo=fastapi&logoColor=white" alt="FastAPI">
  <img src="https://img.shields.io/github/last-commit/Shakti13-sys/Zippto-Night-Owl" alt="Last commit">
</p>

<p align="center"><a href="#-the-verdict">Verdict</a> · <a href="#-demo">Demo</a> · <a href="#-features">Features</a> · <a href="#-architecture">Architecture</a> · <a href="#-quick-start">Quick start</a> · <a href="#-faq">FAQ</a></p>

---

## 🎯 The verdict

Zippto, a 10-minute grocery service, started delivering from **midnight to 4 AM** in four cities. This project asks whether it should continue.

> [!IMPORTANT]
> **Not in its current form.** End free night delivery, trial paid night delivery in Bengaluru and Mumbai only, and plan to suspend it in Gurugram and Hyderabad.

| 💸 Night margin (8 weeks) | 🌙 Per night order | ☀️ Per day order | 🧪 Free-delivery order lift | 🏬 Store-nights covering cost |
|:---:|:---:|:---:|:---:|:---:|
| **−₹6.32 lakh** | **−₹21.52** | **+₹97.17** | **+14.9%** | **141 / 896** |

Free delivery added orders but cut night margin per assigned user by ₹12.48, and the lift faded to about zero by week 16.

## 🎥 Demo

<p align="center"><a href="https://zippto-night-owl-wb3qwq2w7cmfw4dofci2hp.streamlit.app/"><img src="readme-assets/demo.gif" alt="Dashboard tour" width="85%"></a></p>

<details><summary><b>📸 Screenshot gallery</b></summary>

| Overview | Unit economics |
|:---:|:---:|
| <img src="readme-assets/overview.png" alt="Overview"> | <img src="readme-assets/unit-economics.png" alt="Unit economics"> |
| **Experiment** | **Forecast** |
| <img src="readme-assets/experiment.png" alt="Experiment"> | <img src="readme-assets/forecast.png" alt="Forecast"> |
| **Business questions** | **Light mode** |
| <img src="readme-assets/questions.png" alt="Business questions"> | <img src="readme-assets/light.png" alt="Light mode"> |

</details>

## ✨ Features

| | | |
|:---|:---|:---|
| 🧹 **Data quality**<br>Duplicates, UTC to IST, city spellings, test orders and refunds | 💰 **Unit economics**<br>Margin by city and hour, including store-night cost | 🧪 **Experiment**<br>Intention-to-treat, confidence intervals, weekly effects |
| 👥 **Customers**<br>Repeat behaviour, segments and retention | 📈 **Forecast**<br>Four weeks ahead with backtests and pricing scenarios | ❓ **12 questions**<br>Each with its answer, result table and SQL |

## 🏗 Architecture

```mermaid
flowchart LR
  A[(Raw dataset)] --> B[Cleaning pipeline]
  B --> C[(DuckDB)]
  C --> D[SQL: economics and 12 questions]
  C --> E[Experiment and customers]
  C --> F[Forecast]
  D & E & F --> G[dashboard.json]
  G --> H[Streamlit dashboard]
  C -. optional .-> I[FastAPI]
```

The live dashboard reads only aggregated results, so it needs neither the raw data nor the API.

<details><summary><b>📁 Project structure</b></summary>

```text
backend/
├── pipeline/       cleaning and validation
├── sql/            business questions and economics
├── experiment/     free-delivery analysis
├── forecasting/    demand models
├── app/            FastAPI (optional)
└── tests/          automated tests
streamlit_app/      dashboard, theme, intro, data
documentation/      method, findings, limitations, AI log
```
</details>

## ⚡ Quick start

```bash
git clone https://github.com/Shakti13-sys/Zippto-Night-Owl.git
cd Zippto-Night-Owl
python -m venv .venv
.venv\Scripts\activate          # macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
python -m streamlit run streamlit_app/app.py
```

<details><summary><b>Rebuild from raw data and run tests</b></summary>

Place the dataset ZIP (not included) at `data/raw/zippto_night_owl_v1_1.zip`.

```bash
python -m backend.build
python -m pytest -q
uvicorn backend.app.main:app --reload    # optional API
```
</details>

## 🧮 Margin formula

```text
margin = 0.22 × (GMV − discount) + delivery fee − rider cost − ₹7 packaging
night also subtracts ₹2,300 per store per night
```

## ❓ FAQ

<details><summary><b>Why do my numbers differ from another analysis?</b></summary>

Common causes are duplicate rows and UTC timestamps. Legacy POS times are UTC and need +5:30 once, after which night orders are identified correctly.
</details>

<details><summary><b>Is the paid-delivery result observed?</b></summary>

No. It is modelled from the control group. Observed night margin is negative in all four cities.
</details>

## ⚠️ Limitations

- Eight weeks of night data, so no seasonality or long-run behaviour.
- The night launch was not randomised; night vs day is descriptive.
- Savings from closing depend on how much fixed cost is avoidable.

## 🤖 AI judgment

An AI assistant produced much of this project, including analysis code, SQL, dashboard and documentation drafts. Outputs were checked with independent Pandas calculations, recounts and regression tests. One error caught: an early duplicate classification split the categories wrongly although the total matched. [Full log](documentation/ai_usage_log.md).

---

<p align="center">Built by <b>Shakti Rajora</b> · <a href="https://github.com/Shakti13-sys">GitHub</a><br>⭐ Star the repo if you found it useful<br><br><a href="#top">⬆ Back to top</a></p>

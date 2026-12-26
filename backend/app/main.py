"""FastAPI application:  uvicorn backend.app.main:app"""
import json
import logging
from datetime import datetime, timezone
from functools import lru_cache

import duckdb
from fastapi import Depends, FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from backend.analytics import frames
from backend.analytics.run import run_queries

from . import ask, config, content, dashboard, pages, schemas as s
from .filters import Filters, make, query_filters

app = FastAPI(title="Zippto Night Owl API", version="1.0")
app.add_middleware(CORSMiddleware, allow_origins=config.CORS_ORIGINS, allow_methods=["GET", "POST"], allow_headers=["*"])
log = logging.getLogger("night_owl")


@app.exception_handler(Exception)
async def unexpected(request: Request, exc: Exception):
    log.exception("Unhandled error on %s", request.url.path)
    return JSONResponse({"detail": "Internal error. See the server log."}, status_code=500)


@lru_cache
def state():
    """Loaded once. The database is opened read-only."""
    if not (config.DB_PATH.exists() and config.ARTIFACTS.exists()):
        raise HTTPException(503, "Data is not built. Run: python -m backend.build")
    con = duckdb.connect(str(config.DB_PATH), read_only=True)
    artifacts = json.loads(config.ARTIFACTS.read_text())
    source = con.execute("select sha256 from audit.manifest where file = 'source_zip'").fetchall()[0][0]
    checks_ok = con.execute("select bool_and(passed) from audit.validation").fetchall()[0][0]
    cur = con.cursor()
    dashboard.prepare(cur)
    users, orders = frames.users(cur), frames.delivered_orders(cur)
    results = run_queries(cur)
    return dict(con=con, artifacts=artifacts, users=users, orders=orders, results=results,
                validated=bool(checks_ok) and artifacts.get("datasetSha256") == source)


def cursor():
    cur = state()["con"].cursor()
    dashboard.prepare(cur)
    try:
        yield cur
    finally:
        cur.close()


def wrap(data):
    return {"data": data, "meta": {"source": "api", "validated": state()["validated"],
                                   "generatedAt": datetime.now(timezone.utc).isoformat()}}


@app.get("/api/v1/health")
def health():
    return {"status": "ok", "validated": state()["validated"]}


@app.get("/api/v1/overview", response_model=s.Envelope[s.Overview])
def overview(f: Filters = Depends(query_filters), cur=Depends(cursor)):
    a, results = state()["artifacts"], state()["results"]
    stages = [dict(id=f"m{i}", label=label, criterion=f"M{i}", status="complete") for i, label in enumerate(
        ["Data Quality", "Unit Economics", "Business Questions", "Experiment", "Dashboard", "CFO Memo", "AI Judgment"], 1)]
    return wrap({**dashboard.overview(cur, f), "verdict": content.recommendation(a, results), "validationStages": stages})


@app.get("/api/v1/data-quality", response_model=s.Envelope[s.DataQuality])
def data_quality(cur=Depends(cursor)):
    return wrap(pages.data_quality(cur))


@app.get("/api/v1/night-vs-day", response_model=s.Envelope[s.NightVsDay])
def night_vs_day(f: Filters = Depends(query_filters), cur=Depends(cursor)):
    return wrap(dashboard.night_vs_day(cur, f))


@app.get("/api/v1/unit-economics", response_model=s.Envelope[s.UnitEconomics])
def unit_economics(f: Filters = Depends(query_filters), cur=Depends(cursor)):
    return wrap(dashboard.unit_economics(cur, f))


@app.get("/api/v1/experiment", response_model=s.Envelope[s.Experiment])
def experiment(f: Filters = Depends(query_filters)):
    return wrap(pages.experiment(state()["artifacts"], f.city))             # city only (A13)


@app.get("/api/v1/customers", response_model=s.Envelope[s.Customers])
def customer_insights(f: Filters = Depends(query_filters)):
    return wrap(pages.customer_page(state()["users"], state()["orders"], f.city, f.group))


@app.get("/api/v1/business-questions", response_model=s.Envelope[list[s.Question]])
def business_questions(cur=Depends(cursor)):
    return wrap(pages.business_questions(cur))                              # filters ignored by design (A13)


@app.get("/api/v1/forecast", response_model=s.Envelope[s.Forecast])
def forecast(f: Filters = Depends(query_filters)):
    return wrap(pages.forecast(state()["artifacts"], f.city))


@app.get("/api/v1/memo", response_model=s.Envelope[s.Memo])
def memo():
    return wrap(content.memo(state()["artifacts"], state()["results"]))


@app.get("/api/v1/ai-judgment", response_model=s.Envelope[s.AiJudgment])
def ai_judgment():
    state()
    return wrap(content.ai_judgment())


@app.post("/api/v1/ask", response_model=s.AskResponse)
def ask_data(body: s.AskRequest, cur=Depends(cursor)):
    question = body.question.strip()
    if not question or len(question) > 500:
        raise HTTPException(422, "Question must be 1 to 500 characters.")
    make(city=body.filters.city)
    return ask.answer(cur, state()["artifacts"], question, body.filters.city)

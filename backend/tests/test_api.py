"""API contract, filters, reconciliation with the approved SQL results, and Ask Your Data safety."""
import json

import pytest
from fastapi.testclient import TestClient

from backend.app import ask, config, main
from backend.build import compute

GETS = ["overview", "data-quality", "night-vs-day", "unit-economics", "experiment", "customers", "business-questions",
        "forecast", "memo", "ai-judgment"]


@pytest.fixture(scope="module")
def client(built):
    artifacts = built / "artifacts.json"
    artifacts.write_text(json.dumps(compute(built / "w.duckdb", reps=200)))
    with pytest.MonkeyPatch.context() as m:
        m.setattr(config, "DB_PATH", built / "w.duckdb")
        m.setattr(config, "ARTIFACTS", artifacts)
        main.state.cache_clear()
        yield TestClient(main.app)
        main.state.cache_clear()


def data(client, path):
    r = client.get(f"/api/v1/{path}")
    assert r.status_code == 200, (path, r.text)
    assert r.json()["meta"]["source"] == "api" and r.json()["meta"]["validated"] is True
    return r.json()["data"]


@pytest.mark.parametrize("endpoint", GETS)
@pytest.mark.parametrize("query", ["", "?city=Mumbai", "?week=W3", "?hour_band=day", "?hour_band=night&group=control",
                                   "?date_from=2026-08-03&date_to=2026-08-30"])
def test_every_endpoint_under_every_filter(client, endpoint, query):
    data(client, endpoint + query)                               # response models reject shape errors


@pytest.mark.parametrize("query", ["city=Pune", "week=W17", "hour_band=dusk", "group=x", "date_from=yesterday",
                                   "date_from=2026-11-01&date_to=2026-10-01"])
def test_invalid_filters_are_rejected(client, query):
    assert client.get(f"/api/v1/overview?{query}").status_code == 422


def test_dashboard_reconciles_with_approved_figures(client):
    ue = data(client, "unit-economics")
    assert ue["totalCm"]["night"] == pytest.approx(-631513, abs=1)
    assert ue["cmPerOrder"]["night"] == pytest.approx(-21.52, abs=0.01)
    assert ue["cmPerOrder"]["day"] == pytest.approx(97.17, abs=0.01)
    assert ue["refundAdjustedCmPerOrder"]["night"] == pytest.approx(-34.44, abs=0.01)
    s = ue["storeNights"]
    assert (s["total"], s["coveringCost"], s["coveringCostRefundAdjusted"], s["totalCost"]) == (896, 141, 49, 2060800)
    assert ue["waterfall"][-1]["value"] == pytest.approx(ue["totalCm"]["night"])
    assert sum(x["value"] for x in ue["waterfall"][:-1]) == pytest.approx(ue["totalCm"]["night"])
    o = data(client, "overview")
    assert [x["orders"] for x in o["split"]] == [29343, 144383]
    assert sum(c["orders"] for c in o["cities"]) == 173726
    assert sum(c["totalCm"] for c in o["cities"]) == pytest.approx(ue["totalCm"]["night"])


def test_filters_partition_totals(client):
    total = data(client, "unit-economics")["totalCm"]["night"]
    by_city = sum(data(client, f"unit-economics?city={c}")["totalCm"]["night"] for c in config.CITIES)
    by_week = sum(data(client, f"unit-economics?week=W{w}")["totalCm"]["night"] for w in range(9, 17))
    assert by_city == pytest.approx(total) and by_week == pytest.approx(total)


def test_empty_selection_is_null_not_zero(client):
    d = data(client, "overview?week=W3")                         # before the default date window
    assert d["cities"] == [] and all(k["value"] is None for k in d["kpis"])
    pre = data(client, "unit-economics?date_from=2026-08-03&date_to=2026-08-30")
    assert pre["cmPerOrder"]["night"] is None and pre["waterfall"] == [] and pre["cmPerOrder"]["day"] > 0


def test_business_questions_ignore_filters_and_show_executed_sql(client):
    a, b = data(client, "business-questions"), data(client, "business-questions?city=Mumbai&week=W9")
    assert a == b and [q["id"] for q in a] == list(range(1, 13))
    assert a[0]["resultRows"] == [[316981]] and a[9]["resultRows"][0][-1] == 3702
    for q in a:
        text = (main.dashboard.SQL / "questions" / f"q{q['id']:02d}.sql").read_text()
        assert q["sql"] == text and q["answer"] and q["interpretation"] and q["caveats"]


def test_experiment_takes_city_only(client):
    assert data(client, "experiment?week=W9&group=control&hour_band=day") == data(client, "experiment")
    assert data(client, "experiment?city=Mumbai")["scope"] == "Mumbai"


def test_memo_uses_computed_figures_and_no_invented_author(client):
    memo = data(client, "memo")
    assert memo["preparedBy"] is None and len(memo["evidence"]) == 3
    assert "−₹6.32 lakh" in memo["evidence"][0]["detail"] and "141 of 896" in memo["evidence"][0]["detail"]


def ask_api(client, question, city="all"):
    return client.post("/api/v1/ask", json={"question": question, "filters": {"city": city, "week": "all",
                       "hourBand": "all", "group": "all", "dateRange": {"from": "2026-09-28", "to": "2026-11-22"}}})


@pytest.mark.parametrize("question, intent", [
    ("What is night contribution margin per order by city?", "cm_by_city"),
    ("Did free delivery improve orders per assigned user?", "free_delivery"),
    ("Which hours inside the night window lose money?", "hourly_cm"),
    ("How many night customers also order during the day?", "day_overlap"),
    ("How many duplicate rows?", "duplicates"), ("How many UTC rows?", "utc"), ("Show the forecast", "forecast"),
    ("Store-night break even?", "store_nights"), ("What is the refund rate?", "refund"), ("night on-time %", "on_time"),
    ("night AOV", "aov"), ("share of night orders", "night_share"), ("repeat rate", "repeat"),
    ("net GMV by city", "city_gmv"), ("how many delivered orders", "orders")])
def test_every_template_runs(client, question, intent):
    assert ask.match(question) == intent
    r = ask_api(client, question)
    assert r.status_code == 200 and r.json()["answer"] and (r.json()["sql"] or intent == "forecast")


@pytest.mark.parametrize("attack", ["'; DROP TABLE mart.orders; --", "select * from raw.orders",
                                    "margin'; delete from mart.orders where '1'='1", "what is the weather"])
def test_user_text_is_never_executed(client, attack):
    r = ask_api(client, attack)
    assert r.status_code == 200
    assert r.json()["sql"] is None or "delete" not in r.json()["sql"].lower()
    assert data(client, "business-questions")[0]["resultRows"] == [[316981]]


def test_ask_city_parameter_and_validation(client):
    r = ask_api(client, "night margin in Hyderabad").json()
    assert "Hyderabad −₹52.14" in r["answer"] and "$city = Hyderabad" in r["sql"] and "Mumbai" not in r["answer"]
    assert ask_api(client, "").status_code == 422
    assert ask_api(client, "x" * 501).status_code == 422
    assert ask_api(client, "margin", city="Pune").status_code == 422


def test_cors_and_unbuilt_state(client, tmp_path):
    ok = client.get("/api/v1/health", headers={"Origin": "http://localhost:3000"})
    assert ok.headers["access-control-allow-origin"] == "http://localhost:3000"
    assert "access-control-allow-origin" not in client.get("/api/v1/health", headers={"Origin": "http://evil.test"}).headers
    with pytest.MonkeyPatch.context() as m:
        m.setattr(config, "ARTIFACTS", tmp_path / "missing.json")
        main.state.cache_clear()
        assert client.get("/api/v1/overview").status_code == 503
    main.state.cache_clear()

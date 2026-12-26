"""The executed SQL against an independent pandas recomputation from the raw ZIP."""
import re
import zipfile

import duckdb
import pandas as pd
import pytest

from backend.analytics import crosscheck
from backend.analytics.run import ECONOMICS, QUESTIONS, SQL, run_queries
from backend.pipeline import config

CLOSE = dict(rel=1e-9, abs=1e-6)
TEXT = {"segment", "city", "experiment_group", "store_id"}
ECONOMICS_KEYS = {"segment": ["segment"], "city": ["city", "segment"], "week": ["week_number", "segment"],
                  "hour": ["hour"], "city_hour": ["city", "hour"], "store_night": ["store_id", "night_date"],
                  "breakeven": ["city"]}


@pytest.fixture(scope="module")
def results(built):
    con = duckdb.connect(str(built / "w.duckdb"), read_only=True)
    out = run_queries(con)
    con.close()
    return out


@pytest.fixture(scope="module")
def expected():
    return crosscheck.answers(config.RAW_ZIP), crosscheck.economics(config.RAW_ZIP)


def assert_same_table(got, want):
    """Same columns, same rows, every cell. A new SQL column with no independent value fails here."""
    assert sorted(got.columns) == sorted(want.columns)
    assert len(got) == len(want) > 0
    for column in got.columns:
        a, b = got[column].reset_index(drop=True), want[column].reset_index(drop=True)
        if column in TEXT:
            assert a.astype(str).tolist() == b.astype(str).tolist(), column
        elif column == "night_date":
            assert pd.to_datetime(a).tolist() == pd.to_datetime(b).tolist(), column
        else:
            assert a.astype(float).to_numpy() == pytest.approx(
                b.astype(float).to_numpy(), nan_ok=True, **CLOSE), column


@pytest.mark.parametrize("q", QUESTIONS)
def test_question_every_column_matches_pandas(results, expected, q):
    assert_same_table(results[q], expected[0][q])          # row order included: it carries the ranking


@pytest.mark.parametrize("name", ECONOMICS)
def test_economics_every_column_matches_pandas(results, expected, name):
    keys = ECONOMICS_KEYS[name]
    assert_same_table(results[name].sort_values(keys), expected[1][name].sort_values(keys))


@pytest.mark.parametrize("column, count", [("contribution_margin", 141), ("refund_adjusted_cm", 49)])
def test_positive_store_night_counts(results, expected, column, count):
    """Store-nights strictly above zero AFTER the store charge, primary and refund-adjusted."""
    for table in [results["store_night"], expected[1]["store_night"]]:
        assert int((table[column].astype(float) > 0).sum()) == count
    s = results["store_night"]
    assert (s.store_cost == 2300).all()
    assert s[column].astype(float).abs().min() > 1e-6     # none sits on the zero boundary


def test_totals_and_denominators_reconcile(results):
    seg = results["segment"].set_index("segment")
    total = lambda frame, col: float(frame[col].astype(float).sum())
    for name in ["city", "week", "hour", "city_hour"]:
        frame = results[name]
        if name == "week":
            frame = frame[frame.week_number >= 9]
        assert total(frame, "delivered_orders") == total(seg, "delivered_orders"), name
    for name in ["city", "week"]:
        frame = results[name] if name == "city" else results[name][results[name].week_number >= 9]
        assert total(frame, "contribution_margin") == pytest.approx(total(seg, "contribution_margin"), **CLOSE)
    hours = results["hour"]
    assert float((hours.cm_per_order * hours.delivered_orders).sum()) == pytest.approx(
        total(seg, "contribution_margin"), **CLOSE)       # allocation loses nothing
    assert total(results["store_night"], "contribution_margin") == pytest.approx(
        float(seg.loc["night", "contribution_margin"]), **CLOSE)
    assert results["q03"].all_delivered_orders[0] == total(seg, "delivered_orders")
    assert results["q03"].night_delivered_orders[0] == seg.loc["night", "delivered_orders"]
    assert results["q12"].assigned_users.sum() == 42000
    assert results["q12"].night_orders.sum() == seg.loc["night", "delivered_orders"]
    assert results["q08"].night_customers[0] == results["q12"].users_with_a_night_order.sum()
    assert results["store_night"].unallocated_cost.sum() == 0 and len(results["store_night"]) == 896


def test_sql_headers_quote_questions_md_exactly():
    with zipfile.ZipFile(config.RAW_ZIP) as z:
        md = z.read("questions.md").decode()
    lines = re.findall(r"^\d+\. .*$", md, re.M)
    assert len(lines) == 12
    for q, line in zip(QUESTIONS, lines):
        assert (SQL / "questions" / f"{q}.sql").read_text().splitlines()[0] == f"-- {line}"

"""The real dataset. Expected values are cross-checked by a second reader that shares no pipeline code."""
import csv
import io
import zipfile
from datetime import datetime, timedelta

import pytest

from backend.pipeline import config
from backend.pipeline.errors import PipelineError
from backend.pipeline.ingest import load_raw, sha256_file
from backend.pipeline.run import build


def one(db, sql):
    return db.execute(sql).fetchall()[0][0]


@pytest.fixture(scope="module")
def independent():
    with zipfile.ZipFile(config.RAW_ZIP) as z:
        rows = list(csv.DictReader(io.TextIOWrapper(z.open("orders.csv"), encoding="utf-8", newline="")))
    ids = {r["order_id"]: r for r in rows}
    real = [r for r in ids.values() if r["is_test"] == "False"]

    def ist(r):
        s = r["created_at"]
        t = datetime.fromisoformat(s.rstrip("Z"))
        return t + timedelta(hours=5, minutes=30) if s.endswith("Z") else t

    refunds = [r for r in real if r["status"] == "REFUNDED"]
    night = lambda r: ist(r).hour < 4
    return {
        "raw": len(rows),
        "exact": len(rows) - len({tuple(r.values()) for r in rows}),
        "excess": len(rows) - len(ids),
        "utc": sum(r["created_at"].endswith("Z") for r in rows),
        "test": len(ids) - len(real),
        "delivered": sum(r["status"] == "DELIVERED" for r in real),
        "cancelled": sum(r["status"] == "CANCELLED" for r in real),
        "refunds": len(refunds),
        "refund_total": round(-sum(float(r["gmv"]) for r in refunds), 2),
        "night_flips": sum(night(r) != night(ids[r["order_id"][:-2]]) for r in refunds),
        "launch_flips": sum((ist(r) >= config.LAUNCH) != (ist(ids[r["order_id"][:-2]]) >= config.LAUNCH) for r in refunds),
    }


def test_counts_match_independent_reader_and_decisions(db, independent):
    got = {
        "raw": one(db, "select count(*) from raw.orders"),
        "exact": one(db, "select count(*) from audit.rejects where reason_code='exact_duplicate'"),
        "excess": one(db, "select count(*) from audit.rejects where reason_code like '%duplicate'"),
        "utc": one(db, "select count(*) from raw.orders where source_system='legacy_pos'"),
        "test": one(db, "select count(*) from audit.rejects where reason_code='test_order'"),
        "delivered": one(db, "select count(*) from clean.orders where status='DELIVERED'"),
        "cancelled": one(db, "select count(*) from clean.orders where status='CANCELLED'"),
        "refunds": one(db, "select count(*) from clean.refunds"),
        "refund_total": float(one(db, "select sum(refund_amount) from clean.refunds")),
    }
    assert got == {k: independent[k] for k in got}
    assert (got["excess"], got["utc"]) == (3702, 102224)        # decisions A5, A6


def test_refund_attribution(db, independent):
    flips = one(db, "select count(*) from clean.refunds where (hour(refunded_at_ist) < 4) <> is_night")
    launch = one(db, f"select count(*) from clean.refunds where (refunded_at_ist >= timestamp '{config.LAUNCH}') <> post_launch")
    assert (flips, launch) == (independent["night_flips"], independent["launch_flips"])
    assert flips > 0                                             # using the refund's own time would be wrong
    assert one(db, "select count(distinct date_diff('second', order_created_at_ist, refunded_at_ist)) from clean.refunds") == 1
    assert one(db, "select min(date_diff('minute', order_created_at_ist, refunded_at_ist)) from clean.refunds") == 360


def test_timezone_conversion_agrees_across_duplicate_pairs(db):
    """Every app/legacy pair matches to the second after +05:30, and none matches without it."""
    pairs = """from audit.rejects d join raw.orders k on k.raw_row_number = d.kept_raw_row_number
               where d.source_system <> k.source_system"""
    parse = lambda c: f"strptime(replace(replace({c}, 'T', ' '), 'Z', ''), '%Y-%m-%d %H:%M:%S')"
    shift = lambda t: f"({parse(t + '.created_at')} + case when {t}.source_system='legacy_pos' then interval 330 minute else interval 0 minute end)"
    total = one(db, f"select count(*) {pairs}")
    assert total > 1000
    assert one(db, f"select count(*) {pairs} and {shift('d')} = {shift('k')}") == total
    assert one(db, f"select count(*) {pairs} and {parse('d.created_at')} = {parse('k.created_at')}") == 0


def test_store_nights(db):
    assert one(db, "select count(*) from mart.store_night") == 16 * 56
    assert float(one(db, "select sum(store_cost) from mart.store_night")) == 896 * 2300
    assert one(db, "select count(*) from mart.store_night where delivered_orders = 0") == 0


def test_cancelled_orders_and_experiment_spine(db):
    assert one(db, "select count(*) from mart.orders where status='CANCELLED' and rider_cost + packaging_cost <> 0") == 0
    assert one(db, "select count(*) from mart.orders where is_refunded and not is_delivered") == 0
    assert one(db, "select count(*) from mart.experiment_user") == 42000


def test_rejects_log_quotes_raw_rows_verbatim(db):
    mismatch = " or ".join(f"d.{c} is distinct from r.{c}" for c in config.ORDER_COLUMNS)
    assert one(db, f"select count(*) from audit.rejects d join raw.orders r using (raw_row_number) where {mismatch}") == 0


def test_all_recorded_validations_passed(db):
    assert one(db, "select count(*) from audit.validation where not passed") == 0


def test_rebuild_is_identical_and_raw_is_untouched(db, tmp_path):
    import duckdb
    before = sha256_file(config.RAW_ZIP)
    build(db_path=tmp_path / "again.duckdb", rejects_csv=tmp_path / "rejects.csv")
    other = duckdb.connect(str(tmp_path / "again.duckdb"), read_only=True)
    tables = db.execute("select table_schema || '.' || table_name from information_schema.tables order by 1").fetchall()
    for (t,) in tables:
        sql = f"select count(*), bit_xor(hash(x)), sum(hash(x)) from {t} x"
        assert db.execute(sql).fetchall() == other.execute(sql).fetchall(), t
    other.close()
    assert sha256_file(config.RAW_ZIP) == before == config.RAW_ZIP_SHA256


def test_failed_build_publishes_nothing(tmp_path, monkeypatch):
    from backend.pipeline import validate
    monkeypatch.setitem(validate.CHECKS, "forced failure", "select false")
    with pytest.raises(PipelineError, match="forced failure"):
        build(db_path=tmp_path / "w.duckdb", rejects_csv=tmp_path / "r.csv")
    assert list(tmp_path.iterdir()) == []


def test_tampered_zip_is_refused(tmp_path):
    bad = tmp_path / "raw.zip"
    bad.write_bytes(config.RAW_ZIP.read_bytes() + b"x")
    with pytest.raises(PipelineError, match="hash mismatch"):
        load_raw(bad)

"""Build the warehouse:  python -m backend.pipeline.run"""
import os
from pathlib import Path

import duckdb
import pandas as pd

from . import clean, config, ingest, marts, validate
from .errors import require

MONEY_COLUMNS = {"gmv", "discount", "delivery_fee", "refund_amount", "rider_cost", "packaging_cost"}


def _write(con, name, df):
    """Money is stored as DECIMAL so totals are exact."""
    con.register("_df", df)
    cols = ", ".join(f'cast("{c}" as decimal(12,2)) as "{c}"' if c in MONEY_COLUMNS and not name.startswith("raw.")
                     else f'"{c}"' for c in df.columns)
    con.execute(f"create table {name} as select {cols} from _df")
    con.unregister("_df")


def cleaning_log(raw_orders, result):
    typed, rej, orders, refunds = (result[k] for k in ["typed", "rejects", "orders", "refunds"])
    n_raw = len(typed)
    count = rej.reason_code.value_counts()
    exact, rep, test = (int(count.get(k, 0)) for k in ["exact_duplicate", "representation_duplicate", "test_order"])
    utc = int((typed.source_system == "legacy_pos").sum())
    respelled = int((typed.city != typed.city_raw).sum())
    rows = [
        ("R01", "Parse types and validate domains", "transform", n_raw, 0, n_raw),
        ("R02", "Convert legacy_pos UTC timestamps to IST (+05:30)", "transform", utc, 0, n_raw),
        ("R03", "Map city spellings to four canonical cities", "transform", respelled, 0, n_raw),
        ("R04", "Remove exact duplicate rows", "remove", exact, exact, n_raw - exact),
        ("R05", "Remove representation duplicates (keep app copy)", "remove", rep, rep, n_raw - exact - rep),
        ("R06", "Remove test orders (after deduplication)", "remove", test, test, n_raw - exact - rep - test),
        ("R07", "Move refund rows to clean.refunds, linked by id without -R", "move", len(refunds), 0, len(orders)),
        ("R08", "Give refunds the original order's date, segment and city", "transform", len(refunds), 0, len(orders)),
        ("F01", "Refund exceeds GMV net of discount (kept)", "flag", int(refunds.exceeds_net_of_discount.sum()), 0, len(orders)),
        ("F02", "Full refund; order stays delivered (kept)", "flag", int(refunds.is_full_refund.sum()), 0, len(orders)),
        ("F03", "Refund dated after the data window (kept, attributed to order)", "flag",
         int((refunds.refunded_at_ist.dt.date > config.DATA_END).sum()), 0, len(orders)),
    ]
    return pd.DataFrame(rows, columns=["rule_id", "rule", "action", "rows_affected", "rows_removed", "order_rows_after"])


def build(zip_path=config.RAW_ZIP, db_path=config.DB_PATH, rejects_csv=config.REJECTS_CSV,
          expected_sha=config.RAW_ZIP_SHA256):
    raw, manifest = ingest.load_raw(zip_path, expected_sha)
    ref = marts.reference_tables(raw)
    result = clean.clean_orders(raw["orders"])
    orders, refunds = result["orders"], result["refunds"]
    marts.check_references(orders, ref)
    enriched = marts.enrich_orders(orders, refunds, ref)
    store_night = marts.build_store_night(enriched, ref["stores"], config.LAUNCH.date(), config.DATA_END,
                                          ref["costs"]["night_store_cost_per_store_per_night_inr"])

    db_path = Path(db_path)
    db_path.parent.mkdir(parents=True, exist_ok=True)
    tmp = db_path.with_suffix(".duckdb.tmp")
    tmp.unlink(missing_ok=True)
    con = duckdb.connect(str(tmp))
    try:
        for schema in ["raw", "clean", "mart", "audit"]:
            con.execute(f"create schema {schema}")
        raw_orders = raw["orders"].copy()
        raw_orders.insert(0, "raw_row_number", range(1, len(raw_orders) + 1))
        _write(con, "raw.orders", raw_orders)
        for name in ["customers", "stores", "riders", "experiment_assignment", "cost_rider_by_hour"]:
            _write(con, f"raw.{name}", raw[name])
        _write(con, "raw.cost_sheet", pd.DataFrame([{k: str(v) for k, v in raw["cost_sheet"].items()}]))
        keep = ["raw_row_number", *config.ORDER_COLUMNS, "created_at_raw", "created_at_ist", "city_raw",
                "source_systems_seen", "raw_copies", "order_date_ist", "order_hour_ist", "is_night",
                "post_launch", "week_number"]
        keep.remove("created_at")
        _write(con, "clean.orders", orders[keep])
        _write(con, "clean.refunds", refunds)
        for name, key in [("stores", "stores"), ("riders", "riders"), ("customers", "customers"),
                          ("experiment_assignment", "experiment"), ("rider_cost_by_hour", "rates")]:
            _write(con, f"clean.{name}", ref[key])
        _write(con, "clean.cost_sheet", pd.DataFrame([ref["costs"]]))
        extra = ["is_delivered", "refund_amount", "is_refunded", "night_enabled", "experiment_group",
                 "rider_cost", "packaging_cost"]
        _write(con, "mart.orders", enriched[keep + extra])
        _write(con, "mart.store_night", store_night)
        _write(con, "mart.experiment_user", marts.experiment_users(ref))
        _write(con, "audit.rejects", result["rejects"])
        _write(con, "audit.cleaning_log", cleaning_log(raw["orders"], result))
        _write(con, "audit.manifest", pd.DataFrame(
            [("source_zip", manifest["zip_sha256"]), *manifest["members"].items()], columns=["file", "sha256"]))
        checks = validate.run_checks(con)
        _write(con, "audit.validation", pd.DataFrame(checks, columns=["check_name", "passed"]))
        failed = [n for n, ok in checks if not ok]
        require(not failed, f"Validation failed: {failed}")
    except Exception:
        con.close()
        tmp.unlink(missing_ok=True)
        raise
    con.close()
    require(ingest.sha256_file(zip_path) == manifest["zip_sha256"], "Raw ZIP changed during build")
    os.replace(tmp, db_path)
    Path(rejects_csv).parent.mkdir(parents=True, exist_ok=True)
    result["rejects"].to_csv(rejects_csv, index=False)
    return checks


if __name__ == "__main__":
    for name, ok in build():
        print("PASS" if ok else "FAIL", name)

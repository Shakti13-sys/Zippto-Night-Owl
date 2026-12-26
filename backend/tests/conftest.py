import pandas as pd
import pytest

from backend.pipeline import config

BASE = dict(order_id="O1", customer_id="C1", store_id="S1", rider_id="R1", city="Mumbai",
            created_at="2026-10-05 01:00:00", source_system="app", status="DELIVERED", gmv="500.0",
            discount="0.0", delivery_fee="15.0", promo_code="", promised_minutes="15",
            delivered_minutes="12.0", is_test="False")


def row(**changes):
    return {**BASE, **changes}


def refund(order_id="O1", **changes):
    return row(**{"order_id": order_id + "-R", "status": "REFUNDED", "gmv": "-100.0", "delivery_fee": "0.0",
                  "delivered_minutes": "", "created_at": "2026-10-05 07:00:00", **changes})


def frame(*rows):
    return pd.DataFrame(list(rows), columns=config.ORDER_COLUMNS)


@pytest.fixture(scope="session")
def built(tmp_path_factory):
    """One real build in a temp directory. Fails (not skips) if the raw ZIP is missing."""
    from backend.pipeline.run import build
    out = tmp_path_factory.mktemp("build")
    build(db_path=out / "w.duckdb", rejects_csv=out / "rejects.csv")
    return out


@pytest.fixture(scope="session")
def db(built):
    import duckdb
    con = duckdb.connect(str(built / "w.duckdb"), read_only=True)
    yield con
    con.close()

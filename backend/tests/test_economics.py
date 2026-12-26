"""Hand-calculated fixture run through the real SQL files, including an empty store-night."""
from datetime import date

import duckdb
import pandas as pd
import pytest

from backend.analytics.run import SQL
from backend.pipeline.marts import build_store_night

D1, D2 = date(2026, 9, 28), date(2026, 9, 29)


def order(oid, customer, store, day, hour, gmv, discount, fee, rider, status="DELIVERED", refund=0.0, city="Mumbai"):
    night, delivered = hour < 4, status == "DELIVERED"
    return dict(order_id=oid, customer_id=customer, store_id=store, city=city, status=status, gmv=gmv,
                discount=discount, delivery_fee=fee, rider_cost=rider if delivered else 0.0,
                packaging_cost=7.0 if delivered else 0.0, refund_amount=refund, order_date_ist=day,
                order_hour_ist=hour, week_number=9, is_night=night, post_launch=True)


@pytest.fixture
def con():
    orders = pd.DataFrame([
        order("n1", "u1", "A", D1, 0, 500.0, 0.0, 25.0, 58.0),                  # 110 + 25 - 65 = 70
        order("n2", "u1", "A", D1, 3, 1000.0, 100.0, 0.0, 58.0, refund=1000.0),  # 198 - 65 = 133
        order("n3", "u2", "A", D2, 1, 300.0, 0.0, 0.0, 58.0),                   # 66 - 65 = 1
        order("nx", "u2", "A", D2, 1, 900.0, 0.0, 0.0, 58.0, status="CANCELLED"),
        order("d1", "u1", "A", D1, 12, 500.0, 0.0, 15.0, 34.0),                 # 110 + 15 - 41 = 84
    ])
    stores = pd.DataFrame({"store_id": ["A", "B"], "city": ["Mumbai", "Mumbai"], "night_enabled": [True, True]})
    store_night = build_store_night(orders, stores, D1, D2, 2300)        # B has two empty nights
    users = pd.DataFrame({"customer_id": ["u1", "u2", "u3", "u4"],
                          "experiment_group": ["free_delivery", "control", "free_delivery", "control"]})
    costs = pd.DataFrame([{"gross_margin_on_goods": 0.22}])
    refunds = orders[orders.refund_amount > 0][["order_id", "city", "is_night", "post_launch", "refund_amount"]]
    c = duckdb.connect()
    c.execute("create schema mart; create schema clean")
    for table, frame in [("mart.orders", orders), ("mart.store_night", store_night),
                         ("mart.experiment_user", users), ("clean.cost_sheet", costs), ("clean.refunds", refunds)]:
        c.register("f", frame)
        c.execute(f"create table {table} as select * from f")
        c.unregister("f")
    c.execute((SQL / "economics" / "views.sql").read_text())
    yield c
    c.close()


def run(con, path, key=None):
    frame = con.execute((SQL / path).read_text()).df()
    return frame.set_index(key) if key else frame


def test_unit_cm(con):
    got = dict(con.execute("select order_id, cast(unit_cm as double) from order_economics").fetchall())
    assert got == {"n1": 70, "n2": 133, "n3": 1, "d1": 84}                # cancelled order excluded


def test_night_cm_includes_empty_store_nights(con):
    q = run(con, "questions/q06.sql", "segment")
    assert float(q.loc["night", "contribution_margin"]) == 204 - 4 * 2300
    assert q.loc["night", "cm_per_order"] == pytest.approx((204 - 9200) / 3)
    assert float(q.loc["day", "contribution_margin"]) == 84


def test_allocation_and_unallocated(con):
    s = run(con, "economics/store_night.sql", ["store_id", "night_date"])
    assert s.cost_per_delivered_order.dropna().tolist() == [1150, 2300]
    assert s.loc["B"].unallocated_cost.tolist() == [2300, 2300]
    assert s.loc["B"].contribution_margin.tolist() == [-2300, -2300]
    hours = run(con, "economics/hour.sql", "hour")
    assert hours.allocated_store_cost.sum() + s.unallocated_cost.sum() == 4 * 2300


def test_refund_sensitivity_is_separate(con):
    seg = run(con, "economics/segment.sql", "segment")
    assert float(seg.loc["night", "contribution_margin"]) == 204 - 9200
    assert float(seg.loc["night", "refund_adjusted_cm"]) == 204 - 9200 - 1000


def test_experiment_denominator_keeps_users_without_orders(con):
    q = run(con, "questions/q12.sql", "experiment_group")
    assert q.assigned_users.tolist() == [2, 2]
    assert q.night_orders_per_assigned_user.tolist() == [1.0, 0.5]         # free: 2/2, control: 1/2
    assert q.loc["free_delivery", "lift_vs_control_pct"] == pytest.approx(100)


def test_repeat_rate_and_refund_rate(con):
    assert run(con, "questions/q08.sql").night_repeat_rate_pct[0] == 50
    assert run(con, "questions/q09.sql", "segment").loc["night", "refund_rate_pct"] == pytest.approx(100 * 1000 / 1800)

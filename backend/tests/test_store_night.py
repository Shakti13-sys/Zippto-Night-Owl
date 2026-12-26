"""Store-night costing, including nights with no orders."""
from datetime import date

import pandas as pd

from backend.pipeline.marts import build_store_night

STORES = pd.DataFrame({"store_id": ["A", "B", "OFF"], "city": ["Mumbai"] * 3,
                       "night_enabled": [True, True, False]})


def orders(*rows):
    return pd.DataFrame(rows, columns=["store_id", "order_date_ist", "is_night", "status"])


def test_synthetic_zero_order_store_night_keeps_its_cost():
    d1, d2 = date(2026, 10, 1), date(2026, 10, 2)
    o = orders(("A", d1, True, "DELIVERED"), ("A", d1, True, "DELIVERED"), ("A", d2, True, "DELIVERED"),
               ("B", d1, True, "DELIVERED"), ("B", d2, False, "DELIVERED"))   # B has no NIGHT order on d2
    s = build_store_night(o, STORES, d1, d2, 2300).set_index(["store_id", "night_date"])
    assert len(s) == 4 and "OFF" not in s.index.get_level_values(0)
    empty = s.loc[("B", d2)]
    assert (empty.delivered_orders, empty.store_cost, empty.unallocated_cost) == (0, 2300, 2300)
    assert pd.isna(empty.cost_per_delivered_order)
    assert s.loc[("A", d1)].cost_per_delivered_order == 1150
    allocated = (s.cost_per_delivered_order.fillna(0) * s.delivered_orders).sum()
    assert allocated + s.unallocated_cost.sum() == s.store_cost.sum() == 9200


def test_night_with_only_cancelled_orders_is_unallocated():
    d = date(2026, 10, 1)
    s = build_store_night(orders(("A", d, True, "CANCELLED")), STORES, d, d, 2300).set_index("store_id")
    assert (s.loc["A"].placed_orders, s.loc["A"].delivered_orders, s.loc["A"].unallocated_cost) == (1, 0, 2300)
    assert s.unallocated_cost.sum() == 4600

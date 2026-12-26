"""Rules and failure modes on small hand-made inputs."""
import pandas as pd
import pytest

from backend.pipeline.clean import clean_orders
from backend.pipeline.errors import PipelineError

from .conftest import frame, refund, row


@pytest.mark.parametrize("utc, ist, night, post, week", [
    ("2026-09-27T18:29:59Z", "2026-09-27 23:59:59", False, False, 8),   # last second before launch
    ("2026-09-27T18:30:00Z", "2026-09-28 00:00:00", True, True, 9),     # launch instant
    ("2026-10-04T22:29:59Z", "2026-10-05 03:59:59", True, True, 10),    # last night second
    ("2026-10-04T22:30:00Z", "2026-10-05 04:00:00", False, True, 10),   # first day second
    ("2026-08-03T00:30:00Z", "2026-08-03 06:00:00", False, False, 1),
])
def test_utc_to_ist_boundaries(utc, ist, night, post, week):
    o = clean_orders(frame(row(created_at=utc, source_system="legacy_pos")))["orders"].iloc[0]
    assert o.created_at_ist == pd.Timestamp(ist)
    assert (o.is_night, o.post_launch, o.week_number) == (night, post, week)


def test_app_timestamps_are_not_shifted():
    o = clean_orders(frame(row(created_at="2026-10-05 03:59:59")))["orders"].iloc[0]
    assert o.created_at_ist == pd.Timestamp("2026-10-05 03:59:59")


@pytest.mark.parametrize("extra, reason", [
    (row(), "exact_duplicate"),
    (row(city="Bombay"), "representation_duplicate"),
    (row(created_at="2026-10-04T19:30:00Z", source_system="legacy_pos"), "representation_duplicate"),
])
def test_duplicates(extra, reason):
    r = clean_orders(frame(row(), extra))
    assert len(r["orders"]) == 1
    assert r["rejects"].reason_code.tolist() == [reason]
    assert r["rejects"].kept_raw_row_number.tolist() == [1]


def test_exact_duplicate_with_blank_fields():
    """Regression: blank delivered_minutes once made identical cancelled rows look different."""
    c = row(status="CANCELLED", delivered_minutes="")
    assert clean_orders(frame(c, c))["rejects"].reason_code.tolist() == ["exact_duplicate"]


def test_app_copy_is_kept_even_when_second():
    legacy = row(created_at="2026-10-04T19:30:00Z", source_system="legacy_pos")
    r = clean_orders(frame(legacy, row()))
    assert r["orders"].source_system.tolist() == ["app"]
    assert r["orders"].source_systems_seen.tolist() == ["app+legacy_pos"]


def test_dedup_happens_before_test_removal():
    t = row(order_id="T1", customer_id="C_TEST_QA", is_test="True", gmv="1.0", discount="75.0")
    r = clean_orders(frame(row(), t, t))
    assert r["rejects"].reason_code.tolist() == ["test_order", "exact_duplicate"]


def test_refund_takes_original_segment():
    night = row(created_at="2026-10-05 01:00:00")
    ref = refund(created_at="2026-10-05 07:00:00")            # stamped in daytime
    r = clean_orders(frame(night, ref))["refunds"].iloc[0]
    assert r.is_night and r.post_launch and r.order_id == "O1" and r.refund_amount == 100.0
    assert r.refunded_at_ist == pd.Timestamp("2026-10-05 07:00:00")


def test_refund_across_launch_boundary():
    r = clean_orders(frame(row(created_at="2026-09-27 20:00:00"),
                           refund(created_at="2026-09-28 02:00:00")))["refunds"].iloc[0]
    assert (r.is_night, r.post_launch, r.week_number) == (False, False, 8)


@pytest.mark.parametrize("rows, message", [
    ([row(city="Pune")], "Unmapped city"),
    ([row(status="LOST")], "Unknown status"),
    ([row(source_system="pos2")], "Unknown source_system"),
    ([row(created_at="2026-10-05T01:00:00Z")], "does not match source_system"),
    ([row(), row(gmv="501.0")], "Conflicting duplicates"),
    ([refund("O9")], "Orphan refund"),
    ([row(), refund(customer_id="C2")], "Refund customer_id differs"),
    ([row(), refund(gmv="-600.0")], "Refund exceeds order GMV"),
    ([row(status="CANCELLED", delivered_minutes=""), refund()], "non-delivered"),
    ([row(), refund(created_at="2026-10-05 00:00:00")], "Refund precedes"),
    ([row(is_test="True")], "Test-order markers disagree"),
    ([row(discount="501.0")], "Discount exceeds GMV"),
    ([row(gmv="-1.0")], "GMV sign"),
    ([row(delivered_minutes="")], "delivered_minutes"),
    ([row(created_at="2026-11-23 01:00:00")], "outside the 16-week"),
])
def test_bad_input_stops_the_build(rows, message):
    with pytest.raises(PipelineError, match=message):
        clean_orders(frame(*rows))

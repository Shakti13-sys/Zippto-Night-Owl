"""Order cleaning. Pure functions over text DataFrames; every rule logs its impact."""
import pandas as pd

from . import config
from .errors import require

MONEY = ["gmv", "discount", "delivery_fee"]


def parse_timestamps(created_at, source_system):
    """app rows are IST 'YYYY-MM-DD HH:MM:SS'; legacy_pos rows are UTC 'YYYY-MM-DDTHH:MM:SSZ'."""
    require(source_system.isin(["app", "legacy_pos"]).all(), "Unknown source_system")
    utc = source_system == "legacy_pos"
    z = created_at.str.endswith("Z")
    require((z == utc).all(), "Timestamp format does not match source_system")
    out = pd.Series(pd.NaT, index=created_at.index, dtype="datetime64[us]")
    out[~utc] = pd.to_datetime(created_at[~utc], format="%Y-%m-%d %H:%M:%S")
    out[utc] = pd.to_datetime(created_at[utc], format="%Y-%m-%dT%H:%M:%SZ") + config.IST_OFFSET
    return out


def type_orders(raw):
    """Add raw_row_number and typed columns. Removes nothing."""
    require(list(raw.columns) == config.ORDER_COLUMNS, "orders.csv columns changed")
    df = raw.copy().reset_index(drop=True)
    df.insert(0, "raw_row_number", range(1, len(df) + 1))
    for col in ["order_id", "customer_id", "store_id", "rider_id"]:
        require((df[col].str.strip() != "").all(), f"Blank {col}")
    require(df.status.isin(config.STATUSES).all(), "Unknown status")
    require(df.is_test.isin(["True", "False"]).all(), "Unknown is_test value")
    for col in MONEY:
        require(df[col].str.fullmatch(r"-?\d+(\.\d{1,2})?").all(), f"{col}: not money with <=2 decimals")
        df[col] = df[col].astype(float)
    require(df.promised_minutes.str.fullmatch(r"\d+").all(), "Bad promised_minutes")
    df["promised_minutes"] = df.promised_minutes.astype(int)
    df["delivered_minutes"] = pd.to_numeric(df.delivered_minutes.replace("", None), errors="raise").astype("Float64")
    require((df.delivered_minutes.notna() == (df.status == "DELIVERED")).all(),
            "delivered_minutes must be present exactly on DELIVERED rows")
    df["is_test"] = df.is_test == "True"
    df["created_at_raw"] = df.created_at
    df["created_at_ist"] = parse_timestamps(df.created_at, df.source_system)
    unknown = sorted(set(df.city) - set(config.CITY_MAP))
    require(not unknown, f"Unmapped city spellings: {unknown}")
    df["city_raw"] = df.city
    df["city"] = df.city.map(config.CITY_MAP)
    refund = df.status == "REFUNDED"
    require((df.order_id.str.endswith(config.REFUND_SUFFIX) == refund).all(), "-R suffix and status disagree")
    require((df.gmv[refund] < 0).all() and (df.gmv[~refund] > 0).all(), "GMV sign does not match status")
    require(((df.discount >= 0) & (df.delivery_fee >= 0)).all(), "Negative discount or fee")
    # QA test orders (GMV 1) carry discounts above GMV, so this rule applies to real orders only.
    require((df.discount[~df.is_test] <= df.gmv[~df.is_test].abs()).all(), "Discount exceeds GMV")
    return df


def deduplicate(df, raw):
    """One row per order_id. Copies must agree after normalisation. Keep the app copy, else the first."""
    compare = ["customer_id", "store_id", "rider_id", "city", "created_at_ist", "status", *MONEY,
               "promo_code", "promised_minutes", "delivered_minutes", "is_test"]
    dup = df[df.order_id.duplicated(keep=False)]
    conflicts = dup.groupby("order_id")[compare].nunique(dropna=False).gt(1).any(axis=1)
    require(not conflicts.any(), f"Conflicting duplicates: {list(conflicts[conflicts].index[:5])}")

    ranked = df.assign(_rank=(df.source_system != "app").astype(int)).sort_values(
        ["order_id", "_rank", "raw_row_number"], kind="stable")
    kept = ranked.drop_duplicates("order_id").drop(columns="_rank")
    removed = df[~df.raw_row_number.isin(kept.raw_row_number)].copy()

    kept_row = kept.set_index("order_id").raw_row_number
    removed["kept_raw_row_number"] = removed.order_id.map(kept_row).astype("Int64")
    # "Exact" is judged on the untouched source text: typed blanks do not compare equal to each other.
    text = raw[config.ORDER_COLUMNS].to_numpy()
    same = (text[removed.raw_row_number.to_numpy() - 1]
            == text[removed.kept_raw_row_number.to_numpy(dtype=int) - 1]).all(axis=1)
    removed["reason_code"] = ["exact_duplicate" if s else "representation_duplicate" for s in same]

    sources = dup.groupby("order_id").source_system.agg(lambda s: "+".join(sorted(set(s))))
    kept = kept.assign(source_systems_seen=kept.order_id.map(sources).fillna(kept.source_system),
                       raw_copies=kept.order_id.map(df.order_id.value_counts()))
    return kept.sort_values("raw_row_number"), removed


def remove_test_orders(df):
    by_flag = df.is_test
    require((by_flag == df.order_id.str.startswith(config.TEST_PREFIX)).all()
            and (by_flag == (df.customer_id == config.TEST_CUSTOMER)).all(), "Test-order markers disagree")
    removed = df[by_flag].copy()
    removed["kept_raw_row_number"] = pd.array([pd.NA] * len(removed), dtype="Int64")
    removed["reason_code"] = "test_order"
    return df[~by_flag].copy(), removed


def add_time_fields(df):
    ts = df.created_at_ist
    start = pd.Timestamp(config.DATA_START)
    return df.assign(order_date_ist=ts.dt.date, order_hour_ist=ts.dt.hour,
                     is_night=ts.dt.hour < config.NIGHT_END_HOUR, post_launch=ts >= config.LAUNCH,
                     week_number=(ts.dt.normalize() - start).dt.days // 7 + 1)


def split_refunds(df):
    """Refunds get the ORIGINAL order's time fields, segment and city. Their own timestamp is kept separately."""
    orders = add_time_fields(df[df.status != "REFUNDED"])
    ref = df[df.status == "REFUNDED"].copy()
    ref["original_order_id"] = ref.order_id.str.removesuffix(config.REFUND_SUFFIX)
    require(not ref.original_order_id.duplicated().any(), "More than one refund for an order")
    j = ref.merge(orders, left_on="original_order_id", right_on="order_id", how="left",
                  suffixes=("_refund", ""), validate="one_to_one")
    require(j.order_id.notna().all(), "Orphan refund")
    require((j.status == "DELIVERED").all(), "Refund against a non-delivered order")
    for col in ["customer_id", "store_id", "rider_id", "city"]:
        require((j[f"{col}_refund"] == j[col]).all(), f"Refund {col} differs from original")
    require((-j.gmv_refund <= j.gmv + 0.005).all(), "Refund exceeds order GMV")
    require((j.created_at_ist_refund >= j.created_at_ist).all(), "Refund precedes its order")
    refunds = pd.DataFrame({
        "refund_order_id": j.order_id_refund, "order_id": j.order_id,
        "raw_row_number": j.raw_row_number_refund, "refund_amount": (-j.gmv_refund).round(2),
        "refunded_at_ist": j.created_at_ist_refund, "refund_source_system": j.source_system_refund,
        "order_created_at_ist": j.created_at_ist, "order_date_ist": j.order_date_ist,
        "order_hour_ist": j.order_hour_ist, "is_night": j.is_night, "post_launch": j.post_launch,
        "week_number": j.week_number, "city": j.city, "store_id": j.store_id, "customer_id": j.customer_id,
        "exceeds_net_of_discount": (-j.gmv_refund) > (j.gmv - j.discount) + 0.005,
        "is_full_refund": ((-j.gmv_refund) - j.gmv).abs() < 0.005,
    })
    in_window = (orders.created_at_ist.dt.date >= config.DATA_START) & (orders.created_at_ist.dt.date <= config.DATA_END)
    require(in_window.all(), "Order outside the 16-week data window")
    return orders, refunds


def clean_orders(raw):
    typed = type_orders(raw)
    deduped, dup_rejects = deduplicate(typed, raw)
    real, test_rejects = remove_test_orders(deduped)
    orders, refunds = split_refunds(real)
    rejects = pd.concat([dup_rejects, test_rejects]).sort_values("raw_row_number")
    reasons = {
        "exact_duplicate": "All 15 raw fields identical to the kept row",
        "representation_duplicate": "Same order; differs only in city spelling and/or timestamp format or source",
        "test_order": "is_test, T-prefixed id and QA customer",
    }
    # The log holds the untouched source text so each reject can be checked against the CSV.
    original = raw.reset_index(drop=True).loc[rejects.raw_row_number - 1].reset_index(drop=True)
    log = pd.concat([rejects[["raw_row_number", "reason_code"]].reset_index(drop=True),
                     rejects.reason_code.map(reasons).rename("reason").reset_index(drop=True),
                     rejects.kept_raw_row_number.reset_index(drop=True), original], axis=1)
    return {"typed": typed, "orders": orders, "refunds": refunds, "rejects": log}

"""Shared loaders over the read-only warehouse, reusing the approved economics views."""
import duckdb

from backend.pipeline import config

from .run import SQL


def connect(db_path=config.DB_PATH):
    con = duckdb.connect(str(db_path), read_only=True)
    con.execute((SQL / "economics" / "views.sql").read_text())
    return con


def delivered_orders(con):
    """One row per delivered order with approved unit_cm and allocated store cost."""
    df = con.execute("""
        select a.*, m.customer_id, m.delivered_minutes, m.promised_minutes, m.experiment_group
        from order_allocation a join mart.orders m using (order_id) order by order_id""").df()
    money = ["gmv", "discount", "delivery_fee", "rider_cost", "packaging_cost", "refund_amount",
             "goods_margin", "unit_cm", "unit_cm_refund_adjusted", "allocated_store_cost"]
    df[money] = df[money].astype(float)
    return df


def users(con):
    return con.execute("select * from mart.experiment_user order by customer_id").df()

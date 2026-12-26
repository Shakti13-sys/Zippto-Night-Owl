"""Write the aggregated data the Streamlit app reads (no order or customer rows).
Run after `python -m backend.build`:  python -m streamlit_app.export_data"""
import json
from pathlib import Path

from backend.analytics import frames
from backend.analytics.run import SQL, run_queries
from backend.app import content, pages
from backend.build import ARTIFACTS

OUT = Path(__file__).parent / "data" / "dashboard.json"


def main():
    con = frames.connect()
    o = frames.delivered_orders(con)
    o["on_time"] = o.delivered_minutes <= o.promised_minutes
    o = o[o.post_launch]
    cube = o.groupby(["city", "week_number", "hour", "segment"], as_index=False).agg(
        orders=("order_id", "size"), gmv=("gmv", "sum"), discount=("discount", "sum"), goods=("goods_margin", "sum"),
        fee=("delivery_fee", "sum"), rider=("rider_cost", "sum"), packaging=("packaging_cost", "sum"),
        cm0=("unit_cm", "sum"), store=("allocated_store_cost", "sum"), refunds=("refund_amount", "sum"),
        on_time=("on_time", "sum"))
    assert con.execute("select sum(unallocated_cost) from mart.store_night").fetchall()[0][0] == 0
    results = run_queries(con)
    artifacts = json.loads(ARTIFACTS.read_text())
    text = content.report.question_text(results) if hasattr(content, "report") else pages.report.question_text(results)
    questions = [dict(id=i, question=(SQL / "questions" / f"q{i:02d}.sql").read_text().splitlines()[0].split(". ", 1)[1].replace("**", ""),
                      answer=text[f"q{i:02d}"][0], caveat=text[f"q{i:02d}"][1], takeaway=content.INTERPRETATIONS[i],
                      sql=(SQL / "questions" / f"q{i:02d}.sql").read_text(),
                      table=json.loads(results[f"q{i:02d}"].to_json(orient="records"))) for i in range(1, 13)]
    data = dict(cube=json.loads(cube.to_json(orient="records")), questions=questions,
                experiment=artifacts["experiment"], customers=artifacts["customers"], forecast=artifacts["forecast"],
                quality=pages.data_quality(con), memo=content.memo(artifacts, results),
                store_nights=dict(total=len(results["store_night"]),
                                  covering=int((results["store_night"].contribution_margin.astype(float) > 0).sum())))
    con.close()
    OUT.write_text(json.dumps(data, default=float), encoding="utf-8")
    print("wrote", OUT, f"{OUT.stat().st_size / 1024:.0f} KB")


if __name__ == "__main__":
    main()

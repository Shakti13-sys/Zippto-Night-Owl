"""One command that rebuilds everything the API serves:  python -m backend.build"""
import json

from backend.analytics import customers, final_report, frames, report
from backend.analytics.run import main as run_sql
from backend.experiment import analysis
from backend.forecasting import model
from backend.pipeline import config
from backend.pipeline.ingest import sha256_file
from backend.pipeline.run import build as build_warehouse

ARTIFACTS = config.ROOT / "data" / "analytics" / "artifacts.json"
CITIES = model.CITIES


def compute(db_path=config.DB_PATH, reps=analysis.REPS):
    con = frames.connect(db_path)
    users, orders = frames.users(con), frames.delivered_orders(con)
    every = con.execute("select city, order_date_ist, is_night, status from mart.orders").df()
    con.close()
    experiment = {s or "all": analysis.analyse(users, orders, s, reps) for s in [None, *CITIES]}
    fc = model.forecast(model.daily_series(every), model.daily_series(every, placed=True))
    fc["scenarios"] = model.scenarios(fc, experiment, orders)
    return dict(datasetSha256=sha256_file(config.RAW_ZIP), experiment=experiment, forecast=fc, customers=customers.summarise(users, orders))


def main():
    build_warehouse()
    results = run_sql()
    (report.OUT / "phase3_report.md").write_text(report.economics_report(results))
    (report.OUT / "business_questions.md").write_text(report.questions_report(results))
    artifacts = compute()
    ARTIFACTS.parent.mkdir(parents=True, exist_ok=True)
    ARTIFACTS.write_text(json.dumps(artifacts, indent=1))
    final_report.write(artifacts, results)
    return artifacts


if __name__ == "__main__":
    main()

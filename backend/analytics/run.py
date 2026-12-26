"""Run every SQL file against the warehouse (read-only):  python -m backend.analytics.run"""
from pathlib import Path

import duckdb

from backend.pipeline import config

SQL = config.ROOT / "backend" / "sql"
RESULTS = config.ROOT / "data" / "analytics" / "results"
QUESTIONS = [f"q{i:02d}" for i in range(1, 13)]
ECONOMICS = ["segment", "city", "week", "hour", "city_hour", "store_night", "breakeven"]


def run_queries(con):
    """Each result comes from executing the file text exactly as written."""
    con.execute((SQL / "economics" / "views.sql").read_text())
    out = {n: con.execute((SQL / "questions" / f"{n}.sql").read_text()).df() for n in QUESTIONS}
    out |= {n: con.execute((SQL / "economics" / f"{n}.sql").read_text()).df() for n in ECONOMICS}
    return out


def main(db_path=config.DB_PATH, out_dir=RESULTS):
    con = duckdb.connect(str(db_path), read_only=True)
    results = run_queries(con)
    con.close()
    Path(out_dir).mkdir(parents=True, exist_ok=True)
    for name, frame in results.items():
        frame.to_csv(Path(out_dir) / f"{name}.csv", index=False)
    return results


if __name__ == "__main__":
    main()

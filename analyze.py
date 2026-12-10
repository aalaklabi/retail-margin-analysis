"""Run and verify the synthetic retail margin example."""

import sqlite3
from contextlib import closing
from pathlib import Path


def read_margins(db):
    missing = db.execute(
        "SELECT line_id FROM order_line_usd WHERE list_sales IS NULL ORDER BY line_id"
    ).fetchall()
    if missing:
        raise ValueError(f"Missing day/currency rate for lines: {[row[0] for row in missing]}")
    return db.execute("SELECT * FROM channel_margin ORDER BY channel").fetchall()


def main():
    sql = Path(__file__).with_name("analysis.sql").read_text(encoding="utf-8")
    with closing(sqlite3.connect(":memory:")) as db:
        db.executescript(sql)
        rows = read_margins(db)

    expected = [
        ("Online", 2, 236.0, 32.0, 204.0, 114.0, 90.0, 44.12),
        ("Store", 1, 160.0, 10.0, 150.0, 120.0, 30.0, 20.00),
    ]
    if rows != expected:
        raise SystemExit(f"Fixture mismatch: {rows!r}")

    print("channel,orders,list_sales_usd,discounts_usd,net_sales_usd,cost_usd,gross_profit_usd,gross_margin_pct")
    for channel, orders, *amounts in rows:
        print(",".join([channel, str(orders), *(f"{amount:.2f}" for amount in amounts)]))


if __name__ == "__main__":
    main()

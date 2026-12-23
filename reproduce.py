"""Recompute the 2025 Contoso study from the SQLBI csv-100k release."""

import argparse
import csv
import json
from collections import defaultdict
from decimal import Decimal, ROUND_HALF_UP
from hashlib import sha256
from pathlib import Path


INPUT_SHA256 = {
    "sales.csv": "c258b1c6b2aafe4ec0aad8eb7320bf976a21e660a6a85dc37c0f99e2b2cc5eda",
    "store.csv": "8e1efb4dcd03f89487550ae74f8d20367b42c10adfea3ff7102b56b2b37e9af9",
    "product.csv": "442bd9804dee0f41d6d0a5eeac197bf8c3d2ece6a16d3a7e0414e574994010da",
}


def verify_inputs(folder):
    for filename, expected in INPUT_SHA256.items():
        path = folder / filename
        if not path.is_file():
            raise SystemExit(f"Missing source file: {filename}. See DATA.md.")
        if sha256(path.read_bytes()).hexdigest() != expected:
            raise SystemExit(f"Source checksum mismatch: {filename}. Use the revision in DATA.md.")

def read_csv(folder, name):
    with (folder / name).open(encoding="utf-8-sig", newline="") as file:
        yield from csv.DictReader(file)


def summarize(folder):
    stores = {row["StoreKey"]: row["CountryName"] for row in read_csv(folder, "store.csv")}
    categories = {row["ProductKey"]: row["CategoryName"] for row in read_csv(folder, "product.csv")}
    monthly = defaultdict(lambda: {"orders": set(), "lines": 0, "quantity": 0,
                                   "list": Decimal(0), "net": Decimal(0), "cost": Decimal(0)})
    orders = set()
    line_keys = set()
    for row in read_csv(folder, "sales.csv"):
        if not row["OrderDate"].startswith("2025-"):
            continue
        key = (row["OrderKey"], row["LineNumber"])
        if key in line_keys:
            raise ValueError(f"Duplicate sales line {key}")
        line_keys.add(key)
        orders.add(row["OrderKey"])
        if not categories.get(row["ProductKey"]):
            raise ValueError(f"Missing product category for {key}")
        country = stores[row["StoreKey"]]
        current = monthly[(row["OrderDate"][:7], "Online" if country == "Online" else "Store")]
        amount_factor = int(row["Quantity"]) * Decimal(row["ExchangeRate"])
        if amount_factor <= 0:
            raise ValueError(f"Non-positive FX or quantity for {key}")
        current["orders"].add(row["OrderKey"])
        current["lines"] += 1
        current["quantity"] += int(row["Quantity"])
        for target, source in (("list", "UnitPrice"), ("net", "NetPrice"), ("cost", "UnitCost")):
            current[target] += amount_factor * Decimal(row[source])
    return monthly, len(orders), len(line_keys)


def usd(amount):
    return str(amount.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("input", type=Path, help="Folder with the three Contoso CSV inputs")
    cli.add_argument("--export", type=Path, help="Optional month-by-channel CSV")
    args = cli.parse_args()
    verify_inputs(args.input)
    monthly, orders, lines = summarize(args.input)
    if (orders, lines, len(monthly)) != (15709, 37708, 24):
        raise SystemExit(f"Unexpected release coverage: {orders=} {lines=} groups={len(monthly)}")
    amounts = {name: sum(row[name] for row in monthly.values()) for name in ("list", "net", "cost")}
    report = {"orders": orders, "lines": lines, "quantity": sum(r["quantity"] for r in monthly.values()),
              **{key + "_usd": usd(value) for key, value in amounts.items()},
              "gross_profit_usd": usd(amounts["net"] - amounts["cost"])}
    print(json.dumps(report, indent=2))
    if args.export:
        with args.export.open("w", encoding="utf-8", newline="") as out:
            writer = csv.writer(out, lineterminator="\n")
            writer.writerow(("period", "channel", "orders", "lines", "quantity", "list_usd",
                             "net_usd", "cost_usd", "gross_profit_usd"))
            for (period, channel), row in sorted(monthly.items()):
                writer.writerow((period, channel, len(row["orders"]), row["lines"], row["quantity"],
                                 usd(row["list"]), usd(row["net"]), usd(row["cost"]),
                                 usd(row["net"] - row["cost"])))


if __name__ == "__main__":
    main()

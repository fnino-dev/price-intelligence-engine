from __future__ import annotations

import csv
from pathlib import Path


def read_history(path: Path) -> list[dict]:
    if not path.exists():
        return []

    with path.open("r", newline="", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def history_key(row: dict) -> tuple:
    return (
        row.get("vendor", "").lower(),
        row.get("product", "").lower(),
        row.get("category", "").lower(),
        row.get("protein_type", "").lower(),
        row.get("weight_kg", ""),
        row.get("coupon", "").lower(),
    )


def historical_stats(path: Path) -> dict[tuple, dict]:
    rows = read_history(path)
    stats: dict[tuple, dict] = {}

    for row in rows:
        key = history_key(row)

        try:
            price = float(row["price_eur"])
            eur_per_kg = float(row["eur_per_kg"])
        except (KeyError, TypeError, ValueError):
            continue

        if key not in stats:
            stats[key] = {
                "lowest_price_eur": price,
                "highest_price_eur": price,
                "lowest_eur_per_kg": eur_per_kg,
                "highest_eur_per_kg": eur_per_kg,
            }
            continue

        stats[key]["lowest_price_eur"] = min(stats[key]["lowest_price_eur"], price)
        stats[key]["highest_price_eur"] = max(stats[key]["highest_price_eur"], price)
        stats[key]["lowest_eur_per_kg"] = min(stats[key]["lowest_eur_per_kg"], eur_per_kg)
        stats[key]["highest_eur_per_kg"] = max(stats[key]["highest_eur_per_kg"], eur_per_kg)

    return stats

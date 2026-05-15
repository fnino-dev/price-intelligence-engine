from __future__ import annotations

import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
COUPONS = ROOT / "data" / "sources" / "coupon_codes.json"


def load_coupons() -> list[dict]:
    return json.loads(COUPONS.read_text(encoding="utf-8-sig"))


def best_coupon_by_vendor() -> dict[str, dict]:
    coupons = load_coupons()

    best: dict[str, dict] = {}

    for coupon in coupons:
        vendor = coupon["vendor"]

        current = best.get(vendor)

        if not current:
            best[vendor] = coupon
            continue

        if coupon["typical_discount_pct"] > current["typical_discount_pct"]:
            best[vendor] = coupon

    return best

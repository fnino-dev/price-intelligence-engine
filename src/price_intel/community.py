from __future__ import annotations

import json
from dataclasses import dataclass
from datetime import date
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
COMMUNITY_DIR = ROOT / "data" / "community"
COMMUNITY_DEALS = COMMUNITY_DIR / "community_deals.json"
COMMUNITY_COUPONS = COMMUNITY_DIR / "community_coupons.json"


@dataclass(frozen=True)
class CommunityDeal:
    source: str
    vendor: str
    product: str
    price_eur: float
    coupon: str | None
    community_score: int
    notes: str
    detected_at: str


@dataclass(frozen=True)
class CommunityCoupon:
    source: str
    vendor: str
    code: str
    discount_pct: int
    community_score: int
    notes: str
    detected_at: str


def _read_payload(path: Path) -> list[dict]:
    raw = json.loads(path.read_text(encoding="utf-8-sig"))

    if not isinstance(raw, list):
        raise ValueError(f"Expected top-level list in {path}")

    for idx, item in enumerate(raw):
        if not isinstance(item, dict):
            raise ValueError(f"Expected object at index {idx} in {path}")

    return raw


def _validate_date(value: str, field: str, idx: int, path: Path) -> None:
    try:
        date.fromisoformat(value)
    except ValueError as exc:
        raise ValueError(
            f"Invalid ISO date '{value}' for {field} at index {idx} in {path}"
        ) from exc


def load_community_deals(path: Path = COMMUNITY_DEALS) -> list[CommunityDeal]:
    rows = _read_payload(path)
    deals: list[CommunityDeal] = []

    for idx, row in enumerate(rows):
        try:
            _validate_date(str(row["detected_at"]), "detected_at", idx, path)
            deals.append(
                CommunityDeal(
                    source=str(row["source"]).strip().lower(),
                    vendor=str(row["vendor"]).strip(),
                    product=str(row["product"]).strip(),
                    price_eur=float(row["price_eur"]),
                    coupon=(str(row["coupon"]).strip() or None)
                    if "coupon" in row
                    else None,
                    community_score=int(row["community_score"]),
                    notes=str(row.get("notes", "")).strip(),
                    detected_at=str(row["detected_at"]),
                )
            )
        except KeyError as exc:
            raise ValueError(f"Missing key {exc.args[0]} at index {idx} in {path}") from exc
        except (TypeError, ValueError) as exc:
            raise ValueError(f"Malformed deal payload at index {idx} in {path}") from exc

    return sorted(
        deals,
        key=lambda item: (
            item.detected_at,
            item.source,
            item.vendor.lower(),
            item.product.lower(),
            item.price_eur,
        ),
    )


def load_community_coupons(path: Path = COMMUNITY_COUPONS) -> list[CommunityCoupon]:
    rows = _read_payload(path)
    coupons: list[CommunityCoupon] = []

    for idx, row in enumerate(rows):
        try:
            _validate_date(str(row["detected_at"]), "detected_at", idx, path)
            coupons.append(
                CommunityCoupon(
                    source=str(row["source"]).strip().lower(),
                    vendor=str(row["vendor"]).strip(),
                    code=str(row["code"]).strip().upper(),
                    discount_pct=int(row["discount_pct"]),
                    community_score=int(row["community_score"]),
                    notes=str(row.get("notes", "")).strip(),
                    detected_at=str(row["detected_at"]),
                )
            )
        except KeyError as exc:
            raise ValueError(f"Missing key {exc.args[0]} at index {idx} in {path}") from exc
        except (TypeError, ValueError) as exc:
            raise ValueError(f"Malformed coupon payload at index {idx} in {path}") from exc

    return sorted(
        coupons,
        key=lambda item: (
            item.detected_at,
            item.source,
            item.vendor.lower(),
            item.code,
        ),
    )

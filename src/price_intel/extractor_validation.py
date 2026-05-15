from __future__ import annotations

from pathlib import Path

from .historical import historical_stats, history_key

ROOT = Path(__file__).resolve().parents[2]
HISTORY = ROOT / "data" / "history" / "price_history.csv"

BLOCKED_MARKERS = ("blocked", "captcha", "access denied", "cloudflare")


def validation_reason(
    offer: dict,
    stats: dict[tuple, dict] | None = None,
) -> str | None:
    if not isinstance(offer, dict):
        return "Malformed payload"

    product = str(offer.get("product") or "")
    if not product:
        return "Missing product"

    lower_product = product.lower()
    if any(marker in lower_product for marker in BLOCKED_MARKERS):
        return "Blocked page marker detected"

    try:
        price_eur = float(offer.get("price_eur"))
    except (TypeError, ValueError):
        return "Invalid price_eur"

    if price_eur <= 0:
        return "Non-positive price"

    try:
        weight_kg = float(offer.get("weight_kg"))
    except (TypeError, ValueError):
        return "Invalid weight_kg"

    category = str(offer.get("category") or "").lower()
    protein_type = str(offer.get("protein_type") or "").lower()

    if category == "protein" and weight_kg >= 2:
        if protein_type == "whey_concentrate" and price_eur < 20:
            return "Suspiciously cheap whey concentrate"
        if protein_type == "whey_isolate" and price_eur < 30:
            return "Suspiciously cheap whey isolate"

    if category == "creatine" and weight_kg >= 1 and price_eur < 12:
        return "Suspiciously cheap creatine"

    stats = stats or historical_stats(HISTORY)
    key = history_key(
        {
            "vendor": str(offer.get("vendor") or ""),
            "product": product,
            "category": category,
            "protein_type": protein_type,
            "weight_kg": str(weight_kg),
            "coupon": str(offer.get("coupon") or ""),
        }
    )

    item = stats.get(key)
    if item:
        low = float(item["lowest_price_eur"])
        high = float(item["highest_price_eur"])
        if price_eur < low * 0.5 or price_eur > high * 2:
            return "Price out of historical range"

    return None


def is_valid_offer_payload(offer: dict, stats: dict[tuple, dict] | None = None) -> bool:
    return validation_reason(offer, stats=stats) is None

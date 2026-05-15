from __future__ import annotations

from .models import Offer
from .vendors import get_vendor_profile


TARGETS = {
    "whey_concentrate": {
        "buy": 20.0,
        "strong_buy": 18.0,
        "wait": 23.0,
    },
    "whey_isolate": {
        "buy": 28.0,
        "strong_buy": 26.0,
        "wait": 32.0,
    },
    "creatine": {
        "buy": 20.0,
        "strong_buy": 18.0,
        "wait": 25.0,
    },
}


def _base_decision(offer: Offer) -> str:
    key = offer.protein_type if offer.category == "protein" else offer.category
    target = TARGETS.get(key)

    if not target:
        return "UNKNOWN"

    metric = offer.eur_per_kg

    if metric <= target["strong_buy"]:
        return "STRONG_BUY"
    if metric <= target["buy"]:
        return "BUY"
    if metric >= target["wait"]:
        return "WAIT"

    return "OK"


def decision(offer: Offer) -> str:
    base = _base_decision(offer)

    if base in {"UNKNOWN", "WAIT"}:
        return base

    profile = get_vendor_profile(offer.vendor)
    pricing_behavior = profile.get("pricing_behavior")
    coupon_frequency = profile.get("coupon_frequency")

    # Conservative deterministic adjustment: for volatile/aggressive vendors,
    # demote non-exceptional positive recommendations to WAIT.
    if pricing_behavior == "volatile" and base in {"BUY", "OK"}:
        return "WAIT"
    if coupon_frequency == "aggressive" and base == "BUY":
        return "WAIT"

    return base


def score(offer: Offer) -> float:
    key = offer.protein_type if offer.category == "protein" else offer.category
    target = TARGETS.get(key)

    if not target:
        return 0.0

    metric = offer.eur_per_kg
    buy_target = target["buy"]

    raw = 100 * (buy_target / metric)

    profile = get_vendor_profile(offer.vendor)
    reliability = float(profile.get("reliability", 70))
    pricing_behavior = profile.get("pricing_behavior")

    # Confidence multiplier anchored at 70 baseline.
    confidence_multiplier = 1 + ((reliability - 70) / 200)
    if pricing_behavior == "volatile":
        confidence_multiplier -= 0.10

    adjusted = raw * confidence_multiplier
    return round(min(adjusted, 120), 2)

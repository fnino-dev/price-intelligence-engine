from __future__ import annotations

from .models import Offer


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


def decision(offer: Offer) -> str:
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


def score(offer: Offer) -> float:
    key = offer.protein_type if offer.category == "protein" else offer.category
    target = TARGETS.get(key)

    if not target:
        return 0.0

    metric = offer.eur_per_kg
    buy_target = target["buy"]

    raw = 100 * (buy_target / metric)
    return round(min(raw, 120), 2)

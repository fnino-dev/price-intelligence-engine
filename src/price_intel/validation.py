from __future__ import annotations

from .models import Offer


def suspicious_reason(offer: Offer) -> str | None:
    if offer.category == "protein":
        if offer.protein_type == "whey_concentrate":
            if offer.weight_kg >= 2 and offer.price_eur < 20:
                return "Suspiciously cheap whey concentrate"

        if offer.protein_type == "whey_isolate":
            if offer.weight_kg >= 2 and offer.price_eur < 30:
                return "Suspiciously cheap whey isolate"

    if offer.category == "creatine":
        if offer.weight_kg >= 1 and offer.price_eur < 12:
            return "Suspiciously cheap creatine"

    return None


def is_suspicious(offer: Offer) -> bool:
    return suspicious_reason(offer) is not None

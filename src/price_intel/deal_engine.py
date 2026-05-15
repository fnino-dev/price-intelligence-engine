from __future__ import annotations

from .models import Offer
from .scoring import decision, score
from .validation import suspicious_reason


def evaluate_deal(
    offer: Offer,
    *,
    historical_label: str | None = None,
    vendor_profile: dict | None = None,
    coupon: dict | None = None,
) -> dict:
    del vendor_profile

    suspicious = suspicious_reason(offer)
    if suspicious:
        return {
            "signal": "SUSPICIOUS",
            "confidence": 1.0,
            "reasons": [suspicious],
        }

    base_decision = decision(offer)
    current_score = score(offer)

    signal = "UNKNOWN"
    confidence = 0.5
    reasons: list[str] = []

    if base_decision == "STRONG_BUY" and historical_label == "HISTORICAL_LOW":
        signal = "STRONG_BUY"
        confidence = 0.95
        reasons.extend(["Strong buy threshold reached", "Historical low"])
    elif base_decision in {"BUY", "OK"}:
        coupon_working = (coupon or {}).get("status") == "working"
        if coupon_working and current_score >= 90:
            signal = "BUY_NOW"
            confidence = 0.86 if base_decision == "BUY" else 0.8
            reasons.extend(["Good current pricing", "Coupon is marked working"])
        else:
            signal = "WAIT"
            confidence = 0.65
            reasons.append("Not enough confidence for immediate buy")
    elif base_decision == "WAIT":
        signal = "OVERPRICED" if current_score < 75 else "WAIT"
        confidence = 0.88 if signal == "OVERPRICED" else 0.75
        reasons.append("Above wait threshold")
    elif base_decision == "STRONG_BUY":
        signal = "BUY_NOW"
        confidence = 0.84
        reasons.append("Strong buy threshold reached")

    if historical_label == "HISTORICAL_LOW" and "Historical low" not in reasons:
        reasons.append("Historical low")
    elif historical_label == "HISTORICAL_HIGH":
        reasons.append("Historical high")

    if not reasons:
        reasons.append("Insufficient context")

    return {
        "signal": signal,
        "confidence": round(confidence, 2),
        "reasons": reasons,
    }

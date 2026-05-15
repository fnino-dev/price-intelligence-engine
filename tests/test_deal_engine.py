from price_intel.deal_engine import evaluate_deal
from price_intel.models import Offer


def test_suspicious_offer_returns_suspicious():
    offer = Offer(
        vendor="Test",
        product="Cheap isolate",
        category="protein",
        protein_type="whey_isolate",
        weight_kg=2,
        price_eur=25,
        protein_pct=0.9,
    )

    result = evaluate_deal(offer)

    assert result["signal"] == "SUSPICIOUS"
    assert result["confidence"] == 1.0


def test_historical_low_plus_strong_buy_returns_strong_buy():
    offer = Offer(
        vendor="Test",
        product="Good whey",
        category="protein",
        protein_type="whey_concentrate",
        weight_kg=2,
        price_eur=30,
        protein_pct=0.8,
    )

    result = evaluate_deal(offer, historical_label="HISTORICAL_LOW")

    assert result["signal"] == "STRONG_BUY"


def test_wait_threshold_returns_wait_or_overpriced():
    offer = Offer(
        vendor="Test",
        product="Expensive creatine",
        category="creatine",
        weight_kg=1,
        price_eur=30,
    )

    result = evaluate_deal(offer)

    assert result["signal"] in {"WAIT", "OVERPRICED"}

from price_intel.models import Offer
from price_intel.scoring import decision, score


def test_eur_per_kg():
    offer = Offer(
        vendor="HSN",
        product="Evowhey",
        category="protein",
        protein_type="whey_concentrate",
        weight_kg=2,
        price_eur=40,
        protein_pct=0.80,
    )
    assert offer.eur_per_kg == 20
    assert offer.eur_per_kg_protein == 25


def test_decision_buy():
    offer = Offer(
        vendor="Test",
        product="Whey",
        category="protein",
        protein_type="whey_concentrate",
        weight_kg=2,
        price_eur=36,
        protein_pct=0.80,
    )
    assert decision(offer) == "STRONG_BUY"
    assert score(offer) > 100

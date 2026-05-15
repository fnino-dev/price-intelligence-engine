from price_intel.cli import best_by_category
from price_intel.models import Offer


def test_best_by_category_uses_lowest_eur_per_kg():
    expensive = Offer(
        vendor="A",
        product="Expensive whey",
        category="protein",
        protein_type="whey_concentrate",
        weight_kg=1,
        price_eur=25,
        protein_pct=0.80,
    )
    cheap = Offer(
        vendor="B",
        product="Cheap whey",
        category="protein",
        protein_type="whey_concentrate",
        weight_kg=2,
        price_eur=38,
        protein_pct=0.80,
    )

    winners = best_by_category([expensive, cheap])

    assert winners["whey_concentrate"].vendor == "B"



def test_dashboard_render_offer_includes_signal_and_confidence():
    from price_intel.dashboard import render_offer

    offer = Offer(
        vendor="B",
        product="Cheap whey",
        category="protein",
        protein_type="whey_concentrate",
        weight_kg=2,
        price_eur=38,
        protein_pct=0.80,
    )

    line = render_offer(offer)

    assert "SIGNAL=" in line
    assert "CONFIDENCE=" in line
    assert "REASONS=" in line

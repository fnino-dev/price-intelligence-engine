from price_intel.models import Offer
from price_intel.scoring import decision, score
from price_intel.vendors import (
    DEFAULT_VENDOR_PROFILE,
    get_vendor_profile,
    load_vendor_profiles,
)


def test_load_vendor_profiles_contains_expected_vendors():
    profiles = load_vendor_profiles()

    assert "MyProtein" in profiles
    assert "HSN" in profiles


def test_get_vendor_profile_fallback_for_unknown_vendor():
    profile = get_vendor_profile("Unknown Vendor")

    assert profile == DEFAULT_VENDOR_PROFILE


def test_deterministic_vendor_adjustments_for_recommendations():
    myprotein_offer = Offer(
        vendor="MyProtein",
        product="Impact Whey",
        category="protein",
        protein_type="whey_concentrate",
        weight_kg=2,
        price_eur=39,
        protein_pct=0.80,
    )
    hsn_offer = Offer(
        vendor="HSN",
        product="Evowhey",
        category="protein",
        protein_type="whey_concentrate",
        weight_kg=2,
        price_eur=39,
        protein_pct=0.80,
    )

    assert decision(myprotein_offer) == "WAIT"
    assert decision(hsn_offer) == "BUY"
    assert score(hsn_offer) > score(myprotein_offer)

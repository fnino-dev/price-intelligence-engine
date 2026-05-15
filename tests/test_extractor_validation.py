from price_intel.extractor_validation import is_valid_offer_payload, validation_reason


def test_blocked_page_detection() -> None:
    offer = {
        "vendor": "HSN",
        "product": "Access Denied by Cloudflare",
        "category": "protein",
        "protein_type": "whey_concentrate",
        "weight_kg": 2,
        "price_eur": 45,
    }

    assert not is_valid_offer_payload(offer, stats={})
    assert validation_reason(offer, stats={}) == "Blocked page marker detected"


def test_suspicious_low_price_rejected() -> None:
    offer = {
        "vendor": "HSN",
        "product": "Evowhey Protein",
        "category": "protein",
        "protein_type": "whey_concentrate",
        "weight_kg": 2,
        "price_eur": 6.14,
    }

    assert validation_reason(offer, stats={}) == "Suspiciously cheap whey concentrate"


def test_valid_offer_accepted() -> None:
    offer = {
        "vendor": "HSN",
        "product": "Evowhey Protein",
        "category": "protein",
        "protein_type": "whey_concentrate",
        "weight_kg": 2,
        "price_eur": 44.99,
    }

    assert is_valid_offer_payload(offer, stats={})
    assert validation_reason(offer, stats={}) is None

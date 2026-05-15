import json

import pytest

from price_intel.community import load_community_coupons, load_community_deals


def test_load_community_files():
    deals = load_community_deals()
    coupons = load_community_coupons()

    assert deals
    assert coupons
    assert deals[0].detected_at <= deals[-1].detected_at
    assert coupons[0].detected_at <= coupons[-1].detected_at


def test_malformed_payload_handling(tmp_path):
    bad = tmp_path / "bad_deals.json"
    bad.write_text(json.dumps([{"source": "reddit"}]), encoding="utf-8")

    with pytest.raises(ValueError, match="Missing key"):
        load_community_deals(bad)


def test_deterministic_parsing(tmp_path):
    payload = [
        {
            "source": "Reddit",
            "vendor": "B",
            "product": "Deal 2",
            "price_eur": 20,
            "coupon": "bb",
            "community_score": 70,
            "notes": "",
            "detected_at": "2026-05-15",
        },
        {
            "source": "chollometro",
            "vendor": "A",
            "product": "Deal 1",
            "price_eur": 10,
            "coupon": "aa",
            "community_score": 90,
            "notes": "",
            "detected_at": "2026-05-14",
        },
    ]
    path = tmp_path / "deals.json"
    path.write_text(json.dumps(payload), encoding="utf-8")

    parsed = load_community_deals(path)

    assert [item.vendor for item in parsed] == ["A", "B"]
    assert parsed[1].source == "reddit"

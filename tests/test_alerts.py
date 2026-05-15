import json

from price_intel import alerts
from price_intel.models import Offer


def test_alert_emitted_for_strong_buy(monkeypatch):
    offer = Offer(
        vendor="HSN",
        product="Cheap Whey",
        category="protein",
        protein_type="whey_concentrate",
        weight_kg=2,
        price_eur=30,
        coupon="CODE",
        source_url="https://example.com",
    )

    monkeypatch.setattr(alerts, "load_offers", lambda: [offer])
    monkeypatch.setattr(alerts, "historical_stats", lambda _path: {})

    result = alerts.generate_alerts()

    assert len(result) == 1
    assert result[0]["decision"] == "STRONG_BUY"


def test_no_alert_for_wait(monkeypatch):
    offer = Offer(
        vendor="HSN",
        product="Expensive Whey",
        category="protein",
        protein_type="whey_concentrate",
        weight_kg=1,
        price_eur=30,
    )

    monkeypatch.setattr(alerts, "load_offers", lambda: [offer])
    monkeypatch.setattr(alerts, "historical_stats", lambda _path: {})

    result = alerts.generate_alerts()

    assert result == []


def test_alerts_json_is_valid(tmp_path, monkeypatch):
    offer = Offer(
        vendor="HSN",
        product="Cheap Whey",
        category="protein",
        protein_type="whey_concentrate",
        weight_kg=2,
        price_eur=30,
    )

    monkeypatch.setattr(alerts, "load_offers", lambda: [offer])
    monkeypatch.setattr(alerts, "historical_stats", lambda _path: {})

    out = tmp_path / "alerts.json"
    alerts.write_alerts(out)

    payload = json.loads(out.read_text(encoding="utf-8"))
    assert isinstance(payload, list)
    assert payload[0]["vendor"] == "HSN"

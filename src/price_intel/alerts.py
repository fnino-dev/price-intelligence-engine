from __future__ import annotations

import json
from pathlib import Path

from .cli import historical_label, load_offers
from .historical import historical_stats
from .scoring import decision


ROOT = Path(__file__).resolve().parents[2]
HISTORY = ROOT / "data" / "history" / "price_history.csv"
OUTPUT = ROOT / "data" / "reports" / "alerts.json"


def build_alert(offer, history: str) -> dict:
    deal_decision = decision(offer)
    reasons: list[str] = []

    if deal_decision == "STRONG_BUY":
        reasons.append("Below target price")
    if history == "HISTORICAL_LOW":
        reasons.append("Historical low")

    return {
        "vendor": offer.vendor,
        "product": offer.product,
        "signal": deal_decision,
        "decision": deal_decision,
        "history": history,
        "price_eur": round(offer.price_eur, 2),
        "eur_per_kg": round(offer.eur_per_kg, 2),
        "coupon": offer.coupon,
        "source_url": offer.source_url,
        "reasons": reasons,
    }


def generate_alerts() -> list[dict]:
    offers = load_offers()
    stats = historical_stats(HISTORY)

    alerts: list[dict] = []

    for offer in offers:
        history = historical_label(offer, stats)
        deal_decision = decision(offer)

        if (
            deal_decision == "STRONG_BUY"
            or history == "HISTORICAL_LOW"
            or deal_decision == "STRONG_BUY"
        ):
            alerts.append(build_alert(offer, history))

    return alerts


def write_alerts(path: Path = OUTPUT) -> list[dict]:
    alerts = generate_alerts()
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(alerts, indent=2, ensure_ascii=False), encoding="utf-8")
    return alerts


def main() -> None:
    alerts = write_alerts()
    print(f"Alerts written to {OUTPUT} ({len(alerts)} items)")


if __name__ == "__main__":
    main()

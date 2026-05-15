from __future__ import annotations

import json
from pathlib import Path

from .historical import historical_stats, history_key
from .history import append_history
from .models import Offer
from .scoring import decision, score


ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "data" / "current_offers.json"
REPORT = ROOT / "data" / "reports" / "best_buy.md"
BEST_BUY_JSON = ROOT / "data" / "reports" / "best_buy.json"
HISTORY = ROOT / "data" / "history" / "price_history.csv"


def load_offers(path: Path = DATA) -> list[Offer]:
    raw = json.loads(path.read_text(encoding="utf-8-sig"))
    return [Offer(**item) for item in raw]


def offer_to_history_like_row(offer: Offer) -> dict:
    return {
        "vendor": offer.vendor,
        "product": offer.product,
        "category": offer.category,
        "protein_type": offer.protein_type or "",
        "weight_kg": str(offer.weight_kg),
        "coupon": offer.coupon or "",
    }


def historical_label(offer: Offer, stats: dict[tuple, dict]) -> str:
    key = history_key(offer_to_history_like_row(offer))
    item = stats.get(key)

    if not item:
        return "NEW"

    if offer.eur_per_kg <= float(item["lowest_eur_per_kg"]):
        return "HISTORICAL_LOW"

    if offer.eur_per_kg >= float(item["highest_eur_per_kg"]):
        return "HISTORICAL_HIGH"

    return "NORMAL"


def best_by_category(offers: list[Offer]) -> dict[str, Offer]:
    groups: dict[str, list[Offer]] = {}

    for offer in offers:
        key = offer.protein_type if offer.category == "protein" else offer.category
        groups.setdefault(key or "unknown", []).append(offer)

    return {
        key: sorted(group, key=lambda item: item.eur_per_kg)[0]
        for key, group in groups.items()
    }


def render_report(offers: list[Offer]) -> str:
    ranked = sorted(offers, key=score, reverse=True)
    winners = best_by_category(offers)
    stats = historical_stats(HISTORY)

    lines = [
        "# Price Intelligence Report",
        "",
        "## Best buy por categoría",
        "",
        "| Category | Decision | History | Vendor | Product | €/kg | €/kg protein | Coupon |",
        "|---|---|---|---|---|---:|---:|---|",
    ]

    for category, offer in sorted(winners.items()):
        protein_real = offer.eur_per_kg_protein
        lines.append(
            "| {category} | {decision} | {history} | {vendor} | {product} | {eurkg:.2f}€ | {eurprot} | {coupon} |".format(
                category=category,
                decision=decision(offer),
                history=historical_label(offer, stats),
                vendor=offer.vendor,
                product=offer.product,
                eurkg=offer.eur_per_kg,
                eurprot=f"{protein_real:.2f}€" if protein_real is not None else "-",
                coupon=offer.coupon or "-",
            )
        )

    lines += [
        "",
        "## Ranking actual",
        "",
        "| Rank | Decision | History | Score | Vendor | Product | Type | Price | Kg | €/kg | €/kg protein | Coupon |",
        "|---:|---|---|---:|---|---|---|---:|---:|---:|---:|---|",
    ]

    for idx, offer in enumerate(ranked, start=1):
        protein_real = offer.eur_per_kg_protein
        lines.append(
            "| {rank} | {decision} | {history} | {score} | {vendor} | {product} | {type} | {price:.2f}€ | {kg:.2f} | {eurkg:.2f}€ | {eurprot} | {coupon} |".format(
                rank=idx,
                decision=decision(offer),
                history=historical_label(offer, stats),
                score=score(offer),
                vendor=offer.vendor,
                product=offer.product,
                type=offer.protein_type or offer.category,
                price=offer.price_eur,
                kg=offer.weight_kg,
                eurkg=offer.eur_per_kg,
                eurprot=f"{protein_real:.2f}€" if protein_real is not None else "-",
                coupon=offer.coupon or "-",
            )
        )

    lines += [
        "",
        "## Reglas",
        "",
        "- HISTORICAL_LOW: mejor precio visto para ese producto/cupón/formato.",
        "- HISTORICAL_HIGH: peor precio visto para ese producto/cupón/formato.",
        "- BUY/STRONG_BUY: precio suficientemente bueno según umbrales.",
        "",
    ]

    return "\n".join(lines)


def write_best_buy_json(offers: list[Offer]) -> None:
    winners = best_by_category(offers)
    stats = historical_stats(HISTORY)

    payload = {
        key: {
            "vendor": offer.vendor,
            "product": offer.product,
            "decision": decision(offer),
            "history": historical_label(offer, stats),
            "score": score(offer),
            "price_eur": offer.price_eur,
            "weight_kg": offer.weight_kg,
            "eur_per_kg": round(offer.eur_per_kg, 4),
            "eur_per_kg_protein": round(offer.eur_per_kg_protein, 4)
            if offer.eur_per_kg_protein is not None
            else None,
            "coupon": offer.coupon,
            "source_url": offer.source_url,
        }
        for key, offer in winners.items()
    }

    BEST_BUY_JSON.parent.mkdir(parents=True, exist_ok=True)
    BEST_BUY_JSON.write_text(
        json.dumps(payload, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )


def main() -> None:
    offers = load_offers()

    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text(render_report(offers), encoding="utf-8")

    write_best_buy_json(offers)
    append_history(offers, HISTORY)

    print(f"Report written to {REPORT}")
    print(f"Best-buy JSON written to {BEST_BUY_JSON}")
    print(f"History updated at {HISTORY}")


if __name__ == "__main__":
    main()

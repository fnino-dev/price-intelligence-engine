from __future__ import annotations

import json
from pathlib import Path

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

    lines = [
        "# Price Intelligence Report",
        "",
        "## Best buy por categorÃ­a",
        "",
        "| Category | Decision | Vendor | Product | â‚¬/kg | â‚¬/kg protein | Coupon |",
        "|---|---|---|---|---:|---:|---|",
    ]

    for category, offer in sorted(winners.items()):
        protein_real = offer.eur_per_kg_protein
        lines.append(
            "| {category} | {decision} | {vendor} | {product} | {eurkg:.2f}â‚¬ | {eurprot} | {coupon} |".format(
                category=category,
                decision=decision(offer),
                vendor=offer.vendor,
                product=offer.product,
                eurkg=offer.eur_per_kg,
                eurprot=f"{protein_real:.2f}â‚¬" if protein_real is not None else "-",
                coupon=offer.coupon or "-",
            )
        )

    lines += [
        "",
        "## Ranking actual",
        "",
        "| Rank | Decision | Score | Vendor | Product | Type | Price | Kg | â‚¬/kg | â‚¬/kg protein | Coupon |",
        "|---:|---|---:|---|---|---|---:|---:|---:|---:|---|",
    ]

    for idx, offer in enumerate(ranked, start=1):
        protein_real = offer.eur_per_kg_protein
        lines.append(
            "| {rank} | {decision} | {score} | {vendor} | {product} | {type} | {price:.2f}â‚¬ | {kg:.2f} | {eurkg:.2f}â‚¬ | {eurprot} | {coupon} |".format(
                rank=idx,
                decision=decision(offer),
                score=score(offer),
                vendor=offer.vendor,
                product=offer.product,
                type=offer.protein_type or offer.category,
                price=offer.price_eur,
                kg=offer.weight_kg,
                eurkg=offer.eur_per_kg,
                eurprot=f"{protein_real:.2f}â‚¬" if protein_real is not None else "-",
                coupon=offer.coupon or "-",
            )
        )

    lines += [
        "",
        "## Reglas V2",
        "",
        "- Whey concentrado: BUY <= 20 â‚¬/kg, STRONG_BUY <= 18 â‚¬/kg.",
        "- Whey isolate: BUY <= 28 â‚¬/kg, STRONG_BUY <= 26 â‚¬/kg.",
        "- Creatina: BUY <= 20 â‚¬/kg, STRONG_BUY <= 18 â‚¬/kg.",
        "",
    ]

    return "\n".join(lines)


def write_best_buy_json(offers: list[Offer]) -> None:
    winners = best_by_category(offers)

    payload = {
        key: {
            "vendor": offer.vendor,
            "product": offer.product,
            "decision": decision(offer),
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
        encoding="utf-8-sig",
    )


def main() -> None:
    offers = load_offers()

    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text(render_report(offers), encoding="utf-8-sig")

    write_best_buy_json(offers)
    append_history(offers, HISTORY)

    print(f"Report written to {REPORT}")
    print(f"Best-buy JSON written to {BEST_BUY_JSON}")
    print(f"History updated at {HISTORY}")


if __name__ == "__main__":
    main()


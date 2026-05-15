from __future__ import annotations

import json
from pathlib import Path

from .models import Offer
from .scoring import decision, score


ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "data" / "current_offers.json"
REPORT = ROOT / "data" / "reports" / "best_buy.md"


def load_offers(path: Path = DATA) -> list[Offer]:
    raw = json.loads(path.read_text(encoding="utf-8"))
    return [Offer(**item) for item in raw]


def render_report(offers: list[Offer]) -> str:
    ranked = sorted(offers, key=score, reverse=True)

    lines = [
        "# Price Intelligence Report",
        "",
        "## Ranking actual",
        "",
        "| Rank | Decision | Score | Vendor | Product | Type | Price | Kg | €/kg | €/kg protein | Coupon |",
        "|---:|---|---:|---|---|---|---:|---:|---:|---:|---|",
    ]

    for idx, offer in enumerate(ranked, start=1):
        protein_real = offer.eur_per_kg_protein
        lines.append(
            "| {rank} | {decision} | {score} | {vendor} | {product} | {type} | {price:.2f}€ | {kg:.2f} | {eurkg:.2f}€ | {eurprot} | {coupon} |".format(
                rank=idx,
                decision=decision(offer),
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
        "## Reglas MVP",
        "",
        "- Whey concentrado: BUY <= 20 €/kg, STRONG_BUY <= 18 €/kg.",
        "- Whey isolate: BUY <= 28 €/kg, STRONG_BUY <= 26 €/kg.",
        "- Creatina: BUY <= 20 €/kg, STRONG_BUY <= 18 €/kg.",
        "",
    ]

    return "\n".join(lines)


def main() -> None:
    offers = load_offers()
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text(render_report(offers), encoding="utf-8")
    print(f"Report written to {REPORT}")


if __name__ == "__main__":
    main()

from __future__ import annotations

import csv
from datetime import datetime, timezone
from pathlib import Path

from .models import Offer
from .scoring import decision, score


HEADER = [
    "captured_at",
    "vendor",
    "product",
    "category",
    "protein_type",
    "weight_kg",
    "price_eur",
    "protein_pct",
    "eur_per_kg",
    "eur_per_kg_protein",
    "coupon",
    "decision",
    "score",
]


def append_history(offers: list[Offer], path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    exists = path.exists()

    captured_at = datetime.now(timezone.utc).isoformat(timespec="seconds")

    with path.open("a", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=HEADER)

        if not exists:
            writer.writeheader()

        for offer in offers:
            writer.writerow(
                {
                    "captured_at": captured_at,
                    "vendor": offer.vendor,
                    "product": offer.product,
                    "category": offer.category,
                    "protein_type": offer.protein_type or "",
                    "weight_kg": offer.weight_kg,
                    "price_eur": offer.price_eur,
                    "protein_pct": offer.protein_pct or "",
                    "eur_per_kg": round(offer.eur_per_kg, 4),
                    "eur_per_kg_protein": round(offer.eur_per_kg_protein, 4)
                    if offer.eur_per_kg_protein is not None
                    else "",
                    "coupon": offer.coupon or "",
                    "decision": decision(offer),
                    "score": score(offer),
                }
            )

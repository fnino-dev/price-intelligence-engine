from __future__ import annotations

from dataclasses import dataclass
from typing import Optional


@dataclass(frozen=True)
class Offer:
    vendor: str
    product: str
    category: str
    weight_kg: float
    price_eur: float
    protein_type: Optional[str] = None
    protein_pct: Optional[float] = None
    coupon: Optional[str] = None
    source_url: Optional[str] = None

    @property
    def eur_per_kg(self) -> float:
        return self.price_eur / self.weight_kg

    @property
    def eur_per_kg_protein(self) -> Optional[float]:
        if self.category != "protein" or not self.protein_pct:
            return None
        return self.eur_per_kg / self.protein_pct

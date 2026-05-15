from __future__ import annotations

from pathlib import Path

from .cli import best_by_category, load_offers
from .historical import historical_stats
from .models import Offer
from .scoring import decision, score
from .validation import suspicious_reason`r`nfrom .coupons import best_coupon_by_vendor


ROOT = Path(__file__).resolve().parents[2]
OUTPUT = ROOT / "data" / "reports" / "dashboard.md"
HISTORY = ROOT / "data" / "history" / "price_history.csv"


def render_offer(offer: Offer) -> str:
    protein_real = (
        f"{offer.eur_per_kg_protein:.2f}€/kg protein"
        if offer.eur_per_kg_protein is not None
        else "-"
    )

    suspicious = suspicious_reason(offer)

    warning = f" ⚠️ {suspicious}" if suspicious else ""

    return (
        f"- {offer.vendor} | {offer.product} | "
        f"{offer.price_eur:.2f}€ | "
        f"{offer.eur_per_kg:.2f}€/kg | "
        f"{protein_real} | "
        f"{decision(offer)} | "
        f"score={score(offer)}"
        f"{warning}"
    )


def main() -> None:
    offers = load_offers()
    best = best_by_category(offers)
    stats = historical_stats(HISTORY)`r`n    coupons = best_coupon_by_vendor()

    ranked = sorted(offers, key=score, reverse=True)

    lines = [
        "# Price Intelligence Dashboard",
        "",
        "## 🏆 Mejores compras actuales",
        "",
    ]

    for category, offer in sorted(best.items()):
        lines.append(f"### {category}")
        lines.append(render_offer(offer))
        lines.append("")

    lines += [
        "## 🎟️ Best coupons by vendor",`r`n        "",`r`n    ]`r`n`r`n    for vendor, coupon in sorted(coupons.items()):`r`n        lines.append(f"- {vendor}: {coupon['code']} | {coupon['typical_discount_pct']}% | {coupon['status']} | {coupon['source']}")`r`n`r`n    lines += [`r`n        "## 📊 Top ranking global",
        "",
    ]

    for idx, offer in enumerate(ranked[:10], start=1):
        lines.append(f"{idx}. {render_offer(offer)}")

    lines += [
        "",
        "## 📉 Historical Intelligence",
        "",
    ]

    for category, offer in sorted(best.items()):
        key = (
            offer.vendor.lower(),
            offer.product.lower(),
            offer.category.lower(),
            (offer.protein_type or "").lower(),
            str(offer.weight_kg),
            (offer.coupon or "").lower(),
        )

        item = stats.get(key)

        if not item:
            continue

        lines.append(
            f"- {offer.product}: "
            f"LOW={item['lowest_price_eur']:.2f}€ | "
            f"HIGH={item['highest_price_eur']:.2f}€"
        )

    suspicious = [offer for offer in offers if suspicious_reason(offer)]

    lines += [
        "",
        "## ⚠️ Suspicious prices",
        "",
    ]

    if suspicious:
        for offer in suspicious:
            lines.append(render_offer(offer))
    else:
        lines.append("- No suspicious prices detected.")

    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text("\n".join(lines), encoding="utf-8")

    print(f"Dashboard written to {OUTPUT}")


if __name__ == "__main__":
    main()


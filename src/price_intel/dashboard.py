from __future__ import annotations

import json
from pathlib import Path

from .cli import best_by_category, load_offers
from .community import load_community_coupons, load_community_deals
from .coupons import best_coupon_by_vendor
from .historical import historical_stats
from .deal_engine import evaluate_deal
from .models import Offer
from .scoring import decision, score
from .validation import suspicious_reason
from .alerts import write_alerts


ROOT = Path(__file__).resolve().parents[2]
OUTPUT = ROOT / "data" / "reports" / "dashboard.md"
HISTORY = ROOT / "data" / "history" / "price_history.csv"
WARNINGS = ROOT / "data" / "reports" / "extraction_warnings.json"




def load_warnings() -> list[dict]:
    if not WARNINGS.exists():
        return []

    try:
        data = json.loads(WARNINGS.read_text(encoding="utf-8-sig"))
    except json.JSONDecodeError:
        return []

    return data if isinstance(data, list) else []

def render_offer(offer: Offer) -> str:
    protein_real = (
        f"{offer.eur_per_kg_protein:.2f} EUR/kg protein"
        if offer.eur_per_kg_protein is not None
        else "-"
    )

    suspicious = suspicious_reason(offer)
    warning = f" [WARNING: {suspicious}]" if suspicious else ""
    deal = evaluate_deal(offer)
    reasons = "; ".join(deal["reasons"])

    return (
        f"- {offer.vendor} | {offer.product} | "
        f"{offer.price_eur:.2f} EUR | "
        f"{offer.eur_per_kg:.2f} EUR/kg | "
        f"{protein_real} | "
        f"{decision(offer)} | "
        f"score={score(offer)} | "
        f"SIGNAL={deal['signal']} | CONFIDENCE={deal['confidence']:.2f} | "
        f"REASONS={reasons}"
        f"{warning}"
    )


def main() -> None:
    offers = load_offers()
    alerts = write_alerts()

    best = best_by_category(offers)
    stats = historical_stats(HISTORY)
    coupons = best_coupon_by_vendor()

    ranked = sorted(offers, key=score, reverse=True)
    community_deals = load_community_deals()
    community_coupons = load_community_coupons()

    lines = [
        "# Price Intelligence Dashboard",
        "",
        "## BEST CURRENT DEALS",
        "",
    ]

    for category, offer in sorted(best.items()):
        lines.append(f"### {category}")
        lines.append(render_offer(offer))
        lines.append("")

    lines += [
        "## BEST COUPONS",
        "",
    ]

    for vendor, coupon in sorted(coupons.items()):
        lines.append(
            f"- {vendor} | "
            f"CODE={coupon['code']} | "
            f"DISCOUNT={coupon['typical_discount_pct']}% | "
            f"STATUS={coupon['status']} | "
            f"SOURCE={coupon['source']}"
        )


    lines += [
        "",
        "## COMMUNITY SIGNALS",
        "",
    ]

    top_coupons = sorted(community_coupons, key=lambda item: item.community_score, reverse=True)[:5]
    lines.append("### Hottest coupons")
    if top_coupons:
        for coupon in top_coupons:
            lines.append(
                f"- {coupon.vendor} | CODE={coupon.code} | DISCOUNT={coupon.discount_pct}% | SCORE={coupon.community_score} | SOURCE={coupon.source}"
            )
    else:
        lines.append("- No coupons ingested.")

    vendor_counts: dict[str, int] = {}
    for deal in community_deals:
        vendor_counts[deal.vendor] = vendor_counts.get(deal.vendor, 0) + 1

    lines.append("")
    lines.append("### Most repeated vendors")
    if vendor_counts:
        for vendor, count in sorted(vendor_counts.items(), key=lambda item: (-item[1], item[0]))[:5]:
            lines.append(f"- {vendor} | MENTIONS={count}")
    else:
        lines.append("- No vendor mentions ingested.")

    lines.append("")
    lines.append("### Highest community scores")
    top_deals = sorted(community_deals, key=lambda item: item.community_score, reverse=True)[:5]
    if top_deals:
        for deal in top_deals:
            lines.append(
                f"- {deal.vendor} | {deal.product} | PRICE={deal.price_eur:.2f} EUR | SCORE={deal.community_score} | SOURCE={deal.source}"
            )
    else:
        lines.append("- No deals ingested.")

    lines += [
        "",
        "## TOP GLOBAL RANKING",
        "",
    ]

    for idx, offer in enumerate(ranked[:10], start=1):
        lines.append(f"{idx}. {render_offer(offer)}")

    lines += [
        "",
        "## HISTORICAL INTELLIGENCE",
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
            f"LOW={item['lowest_price_eur']:.2f} EUR | "
            f"HIGH={item['highest_price_eur']:.2f} EUR"
        )


    lines += [
        "",
        "## ALERTS",
        "",
    ]

    if alerts:
        for alert in alerts:
            lines.append(
                f"- {alert['vendor']} | {alert['product']} | "
                f"{alert['signal']} | {alert['history']} | "
                f"{alert['price_eur']:.2f} EUR | {alert['eur_per_kg']:.2f} EUR/kg"
            )
    else:
        lines.append("- No active alerts.")

    suspicious = [offer for offer in offers if suspicious_reason(offer)]

    lines += [
        "",
        "## SUSPICIOUS PRICES",
        "",
    ]

    if suspicious:
        for offer in suspicious:
            lines.append(render_offer(offer))
    else:
        lines.append("- No suspicious prices detected.")

    warnings = load_warnings()

    lines += [
        "",
        "## EXTRACTION WARNINGS",
        "",
    ]

    if warnings:
        for item in warnings:
            offer = item.get("offer", {})
            lines.append(
                f"- {offer.get('vendor','unknown')} | {offer.get('product','unknown')} | "
                f"{offer.get('price_eur','n/a')} EUR | REASON={item.get('reason','unknown')}"
            )
    else:
        lines.append("- No extraction warnings.")

    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text("\n".join(lines), encoding="utf-8")

    print(f"Dashboard written to {OUTPUT}")


if __name__ == "__main__":
    main()

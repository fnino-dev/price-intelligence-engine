from __future__ import annotations

import json
from datetime import datetime, timezone
from html import escape
from pathlib import Path

from .alerts import write_alerts
from .cli import historical_label, load_offers, offer_to_history_like_row
from .community import COMMUNITY_COUPONS, COMMUNITY_DEALS, load_community_coupons, load_community_deals
from .deal_engine import evaluate_deal
from .historical import historical_stats
from .scoring import score
from .validation import suspicious_reason


ROOT = Path(__file__).resolve().parents[2]
REPORTS_DIR = ROOT / "data" / "reports"
OUTPUT = REPORTS_DIR / "dashboard.html"
HISTORY = ROOT / "data" / "history" / "price_history.csv"
WARNINGS = REPORTS_DIR / "extraction_warnings.json"

SIGNAL_ORDER = {
    "STRONG_BUY": 0,
    "BUY_NOW": 1,
    "WAIT": 2,
    "OVERPRICED": 3,
    "SUSPICIOUS": 4,
    "UNKNOWN": 5,
}


def _read_warnings(path: Path = WARNINGS) -> list[dict]:
    if not path.exists():
        return []
    try:
        data = json.loads(path.read_text(encoding="utf-8-sig"))
    except json.JSONDecodeError:
        return []
    return data if isinstance(data, list) else []


def _safe_load_community() -> tuple[list, list]:
    deals = []
    coupons = []

    if COMMUNITY_DEALS.exists():
        try:
            deals = load_community_deals()
        except ValueError:
            deals = []

    if COMMUNITY_COUPONS.exists():
        try:
            coupons = load_community_coupons()
        except ValueError:
            coupons = []

    return deals, coupons


def _signal_class(signal: str) -> str:
    return signal.lower().replace("_", "-")


def _render_table(headers: list[str], rows: list[list[str]]) -> str:
    if not rows:
        return "<p class=\"empty\">No data available.</p>"

    head = "".join(f"<th>{escape(col)}</th>" for col in headers)
    body = []
    for row in rows:
        body.append("<tr>" + "".join(f"<td>{cell}</td>" for cell in row) + "</tr>")
    return (
        "<div class=\"table-wrap\"><table><thead><tr>"
        + head
        + "</tr></thead><tbody>"
        + "".join(body)
        + "</tbody></table></div>"
    )


def render_dashboard_html(now: datetime | None = None) -> str:
    now = now or datetime.now(timezone.utc)
    offers = load_offers()
    stats = historical_stats(HISTORY)
    alerts = write_alerts()
    warnings = _read_warnings()
    community_deals, community_coupons = _safe_load_community()

    ranked_rows = []
    suspicious_count = 0

    for offer in offers:
        history = historical_label(offer, stats)
        deal = evaluate_deal(offer, historical_label=history)
        suspicious = suspicious_reason(offer)
        if suspicious:
            suspicious_count += 1

        ranked_rows.append(
            {
                "product": offer.product,
                "vendor": offer.vendor,
                "signal": deal["signal"],
                "confidence": float(deal["confidence"]),
                "eurkg": offer.eur_per_kg,
                "coupon": offer.coupon or "-",
                "history": history,
            }
        )

    ranked_rows.sort(
        key=lambda item: (
            SIGNAL_ORDER.get(item["signal"], 99),
            -item["confidence"],
            item["eurkg"],
            item["vendor"].lower(),
            item["product"].lower(),
        )
    )

    best_deals_rows = [
        [
            escape(item["product"]),
            escape(item["vendor"]),
            f'<span class="pill {_signal_class(item["signal"])}">{escape(item["signal"])}</span>',
            f"{item['confidence']:.2f}",
            f"{item['eurkg']:.2f}",
            escape(item["coupon"]),
            escape(item["history"]),
        ]
        for item in ranked_rows
    ]

    historical_rows = []
    for offer in offers:
        key = offer_to_history_like_row(offer)
        item = stats.get((
            key["vendor"].lower(),
            key["product"].lower(),
            key["category"].lower(),
            key["protein_type"].lower(),
            key["weight_kg"],
            key["coupon"].lower(),
        ))
        if not item:
            continue
        lowest = float(item["lowest_eur_per_kg"])
        current = offer.eur_per_kg
        delta = ((current - lowest) / lowest * 100.0) if lowest > 0 else 0.0
        historical_rows.append(
            [
                escape(offer.product),
                escape(offer.vendor),
                f"{item['lowest_price_eur']:.2f}",
                f"{item['highest_price_eur']:.2f}",
                f"{delta:+.1f}%",
            ]
        )

    vendor_agg: dict[str, dict[str, float]] = {}
    for deal in ranked_rows:
        vendor = deal["vendor"]
        bucket = vendor_agg.setdefault(vendor, {"offers": 0, "good": 0, "coupon": 0, "avg": 0.0})
        bucket["offers"] += 1
        bucket["avg"] += deal["eurkg"]
        if deal["signal"] in {"STRONG_BUY", "BUY_NOW"}:
            bucket["good"] += 1
        if deal["coupon"] != "-":
            bucket["coupon"] += 1

    vendor_rows = []
    for vendor in sorted(vendor_agg):
        item = vendor_agg[vendor]
        avg = item["avg"] / item["offers"]
        reliability = "HIGH" if item["good"] / item["offers"] >= 0.5 else "MEDIUM"
        behavior = "AGGRESSIVE" if avg < 20 else "STANDARD"
        coupon_freq = f"{(item['coupon'] / item['offers']) * 100:.0f}%"
        vendor_rows.append([escape(vendor), reliability, behavior, coupon_freq, f"{avg:.2f}"])

    alert_rows = [
        [
            escape(a["product"]),
            escape(a["vendor"]),
            escape(a["signal"]),
            escape(a["history"]),
            f"{float(a['price_eur']):.2f}",
        ]
        for a in alerts
    ]

    community_rows = [
        [escape(d.vendor), escape(d.product), f"{d.price_eur:.2f}", str(d.community_score), escape(d.source)]
        for d in sorted(community_deals, key=lambda item: item.community_score, reverse=True)[:5]
    ]

    community_coupon_rows = [
        [escape(c.vendor), escape(c.code), f"{c.discount_pct}%", str(c.community_score), escape(c.source)]
        for c in sorted(community_coupons, key=lambda item: item.community_score, reverse=True)[:5]
    ]

    warning_rows = [
        [
            escape(str(item.get("offer", {}).get("vendor", "unknown"))),
            escape(str(item.get("offer", {}).get("product", "unknown"))),
            escape(str(item.get("reason", "unknown"))),
        ]
        for item in warnings
    ]

    alerts_html = (
        _render_table(["Product", "Vendor", "Signal", "History", "Price EUR"], alert_rows)
        if alerts
        else '<p class="empty">No active alerts.</p>'
    )

    return f"""<!doctype html>
<html lang=\"en\">
<head>
<meta charset=\"utf-8\" />
<meta name=\"viewport\" content=\"width=device-width, initial-scale=1\" />
<title>Price Intelligence Executive Dashboard</title>
<style>
:root {{ color-scheme: dark; --bg:#0b1020; --panel:#121a2c; --ink:#e9edf7; --muted:#98a2b3; --line:#27324a; }}
* {{ box-sizing:border-box; }}
body {{ margin:0; font-family:Inter,Segoe UI,Arial,sans-serif; background:var(--bg); color:var(--ink); }}
main {{ max-width:1200px; margin:0 auto; padding:20px; }}
h1,h2 {{ margin:0 0 12px; }}
section {{ background:var(--panel); border:1px solid var(--line); border-radius:10px; padding:14px; margin:12px 0; }}
.grid {{ display:grid; grid-template-columns:repeat(auto-fit,minmax(180px,1fr)); gap:10px; }}
.kpi {{ background:#0f1728; border:1px solid var(--line); border-radius:8px; padding:10px; }}
.kpi .v {{ font-size:1.3rem; font-weight:700; }}
.kpi .l {{ color:var(--muted); font-size:.85rem; }}
.table-wrap {{ overflow-x:auto; }}
table {{ width:100%; border-collapse:collapse; font-size:.9rem; }}
th,td {{ text-align:left; padding:8px; border-bottom:1px solid var(--line); white-space:nowrap; }}
th {{ color:#c7d2e5; font-weight:600; }}
.pill {{ display:inline-block; padding:2px 8px; border-radius:999px; font-size:.78rem; font-weight:700; }}
.strong-buy {{ background:#0f5132; color:#c6f6d5; }} .buy-now {{ background:#114272; color:#b6dcff; }}
.wait {{ background:#5c4510; color:#ffe49c; }} .overpriced,.suspicious {{ background:#5a1c24; color:#ffd0d8; }}
.empty {{ color:var(--muted); margin:0; }}
</style>
</head>
<body>
<main>
<section>
  <h1>Executive Price Dashboard</h1>
  <div class=\"grid\">
    <div class=\"kpi\"><div class=\"v\">{len(offers)}</div><div class=\"l\">Total offers</div></div>
    <div class=\"kpi\"><div class=\"v\">{len(alerts)}</div><div class=\"l\">Total alerts</div></div>
    <div class=\"kpi\"><div class=\"v\">{suspicious_count}</div><div class=\"l\">Suspicious offers</div></div>
    <div class=\"kpi\"><div class=\"v\">{escape(now.isoformat(timespec='seconds'))}</div><div class=\"l\">Generated at (UTC)</div></div>
  </div>
</section>
<section><h2>Best Deals</h2>{_render_table(['Product','Vendor','Signal','Confidence','EUR/kg','Coupon','Historical'], best_deals_rows)}</section>
<section><h2>Alerts</h2>{alerts_html}</section>
<section><h2>Historical Intelligence</h2>{_render_table(['Product','Vendor','Low EUR','High EUR','Current vs Low'], historical_rows)}</section>
<section><h2>Vendor Intelligence</h2>{_render_table(['Vendor','Reliability','Pricing behavior','Coupon frequency','Typical EUR/kg'], vendor_rows)}</section>
<section><h2>Community Signals</h2>{_render_table(['Vendor','Product','Price EUR','Score','Source'], community_rows)}{_render_table(['Vendor','Code','Discount','Score','Source'], community_coupon_rows)}</section>
<section><h2>Extraction Warnings</h2>{_render_table(['Vendor','Product','Reason'], warning_rows)}</section>
</main>
</body>
</html>"""


def main() -> None:
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text(render_dashboard_html(), encoding="utf-8")
    print(f"Dashboard written to {OUTPUT}")


if __name__ == "__main__":
    main()

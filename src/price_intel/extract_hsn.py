from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

from playwright.sync_api import sync_playwright

from .import_offers import main as import_main


ROOT = Path(__file__).resolve().parents[2]
OUTPUT = ROOT / "data" / "imports" / "hsn_latest.json"


PRODUCTS = [
    {
        "url": "https://www.hsnstore.com/marcas/sport-series/evowhey-protein",
        "category": "protein",
        "protein_type": "whey_concentrate",
        "protein_pct": 0.80,
        "fallback_weight_kg": 2.0,
    },
    {
        "url": "https://www.hsnstore.com/marcas/sport-series/evolate-2-0-whey-isolate-cfm",
        "category": "protein",
        "protein_type": "whey_isolate",
        "protein_pct": 0.90,
        "fallback_weight_kg": 2.0,
    },
    {
        "url": "https://www.hsnstore.com/marcas/raw-series/creatina-monohidrato-en-polvo-200-mesh",
        "category": "creatine",
        "protein_type": None,
        "protein_pct": None,
        "fallback_weight_kg": 1.0,
    },
]


def parse_price(text: str) -> float | None:
    matches = re.findall(r"([0-9]+(?:[.,][0-9]{2}))\s*€", text)

    if not matches:
        matches = re.findall(r"€\s*([0-9]+(?:[.,][0-9]{2}))", text)

    if not matches:
        return None

    values = [float(value.replace(",", ".")) for value in matches]

    # Evitamos precios absurdamente bajos de cuotas/envíos o textos secundarios.
    values = [value for value in values if value >= 5]

    if not values:
        return None

    return min(values)


def parse_weight_kg(text: str) -> float | None:
    lower = text.lower()

    kg_match = re.search(r"([0-9]+(?:[.,][0-9]+)?)\s*kg", lower)
    if kg_match:
        return float(kg_match.group(1).replace(",", "."))

    g_match = re.search(r"([0-9]+)\s*g", lower)
    if g_match:
        return float(g_match.group(1)) / 1000

    return None


def extract_product(page, config: dict) -> dict:
    page.goto(config["url"], wait_until="domcontentloaded", timeout=60000)
    page.wait_for_timeout(3000)

    title = page.locator("h1").first.inner_text(timeout=15000).strip()
    body_text = page.locator("body").inner_text(timeout=15000)

    price = parse_price(body_text)
    if price is None:
        raise RuntimeError(f"Could not parse price for {title}")

    weight_kg = parse_weight_kg(title) or parse_weight_kg(body_text)

    if weight_kg is None:
        weight_kg = config["fallback_weight_kg"]

    return {
        "vendor": "HSN",
        "product": title,
        "category": config["category"],
        "protein_type": config["protein_type"],
        "weight_kg": weight_kg,
        "price_eur": price,
        "protein_pct": config["protein_pct"],
        "coupon": "none",
        "source_url": config["url"],
    }


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Extract HSN offers with Playwright.")
    parser.add_argument("--rebuild", action="store_true")
    parser.add_argument("--headed", action="store_true")
    return parser.parse_args()


def main() -> None:
    args = parse_args()

    OUTPUT.parent.mkdir(parents=True, exist_ok=True)

    offers = []

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=not args.headed)
        page = browser.new_page(
            user_agent=(
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36 (KHTML, like Gecko) "
                "Chrome/124.0.0.0 Safari/537.36"
            ),
            locale="es-ES",
        )

        for product in PRODUCTS:
            try:
                extracted = extract_product(page, product)
                offers.append(extracted)
                print(f"Extracted: {extracted['product']} -> {extracted['price_eur']}€")
            except Exception as exc:
                print(f"Failed: {product['url']}")
                print(exc)

        browser.close()

    OUTPUT.write_text(
        json.dumps(offers, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )

    print(f"Saved {len(offers)} offers to {OUTPUT}")

    if args.rebuild:
        import sys

        sys.argv = [
            "import_offers",
            "--file",
            str(OUTPUT),
            "--rebuild",
        ]

        import_main()


if __name__ == "__main__":
    main()

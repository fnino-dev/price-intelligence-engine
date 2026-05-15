from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

import requests
from bs4 import BeautifulSoup

from .import_offers import main as import_main


ROOT = Path(__file__).resolve().parents[2]
OUTPUT = ROOT / "data" / "imports" / "hsn_latest.json"


PRODUCTS = [
    {
        "url": "https://www.hsnstore.com/marcas/sport-series/evowhey-protein",
        "category": "protein",
        "protein_type": "whey_concentrate",
        "protein_pct": 0.80,
    },
    {
        "url": "https://www.hsnstore.com/marcas/sport-series/evolate-2-0-whey-isolate-cfm",
        "category": "protein",
        "protein_type": "whey_isolate",
        "protein_pct": 0.90,
    },
    {
        "url": "https://www.hsnstore.com/marcas/raw-series/creatina-monohidrato-en-polvo-200-mesh",
        "category": "creatine",
        "protein_type": None,
        "protein_pct": None,
    },
]


HEADERS = {
    "User-Agent": "Mozilla/5.0",
}


def parse_price(text: str) -> float | None:
    match = re.search(r"([0-9]+,[0-9]+)", text)
    if not match:
        return None

    return float(match.group(1).replace(",", "."))


def parse_weight_kg(name: str) -> float | None:
    lower = name.lower()

    kg_match = re.search(r"([0-9]+(?:[.,][0-9]+)?)\s*kg", lower)
    if kg_match:
        return float(kg_match.group(1).replace(",", "."))

    g_match = re.search(r"([0-9]+)\s*g", lower)
    if g_match:
        return float(g_match.group(1)) / 1000

    return None


def extract_product(config: dict) -> dict:
    response = requests.get(config["url"], headers=HEADERS, timeout=30)
    response.raise_for_status()

    soup = BeautifulSoup(response.text, "lxml")

    title = soup.find("h1")
    if not title:
        raise RuntimeError(f"Could not find title for {config['url']}")

    product_name = title.get_text(strip=True)

    price_candidates = soup.find_all(string=re.compile(r"€"))

    price = None

    for candidate in price_candidates:
        parsed = parse_price(str(candidate))
        if parsed:
            price = parsed
            break

    if price is None:
        raise RuntimeError(f"Could not parse price for {product_name}")

    weight_kg = parse_weight_kg(product_name)

    if weight_kg is None:
        weight_kg = 1.0

    return {
        "vendor": "HSN",
        "product": product_name,
        "category": config["category"],
        "protein_type": config["protein_type"],
        "weight_kg": weight_kg,
        "price_eur": price,
        "protein_pct": config["protein_pct"],
        "coupon": "none",
        "source_url": config["url"],
    }


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Extract HSN offers.")
    parser.add_argument("--rebuild", action="store_true")
    return parser.parse_args()


def main() -> None:
    args = parse_args()

    OUTPUT.parent.mkdir(parents=True, exist_ok=True)

    offers = []

    for product in PRODUCTS:
        try:
            extracted = extract_product(product)
            offers.append(extracted)

            print(f"Extracted: {extracted['product']}")
        except Exception as exc:
            print(f"Failed: {product['url']}")
            print(exc)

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

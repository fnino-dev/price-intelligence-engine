from __future__ import annotations

import json
from pathlib import Path

from .cli import main as rebuild_reports


ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "data" / "current_offers.json"


VENDOR_ALIASES = {
    "hsn": "HSN",
    "myprotein": "MyProtein",
    "bulk": "Bulk",
}


PROTEIN_TYPES = {
    "1": "whey_concentrate",
    "2": "whey_isolate",
    "3": "other",
}


CATEGORY_TYPES = {
    "1": "protein",
    "2": "creatine",
    "3": "other",
}


def ask(prompt: str, default: str | None = None) -> str:
    suffix = f" [{default}]" if default else ""
    value = input(f"{prompt}{suffix}: ").strip()

    if not value and default is not None:
        return default

    return value


def load_json() -> list[dict]:
    return json.loads(DATA.read_text(encoding="utf-8-sig"))


def save_json(payload: list[dict]) -> None:
    DATA.write_text(
        json.dumps(payload, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )


def main() -> None:
    payload = load_json()

    print("=== Add Offer ===")

    vendor_input = ask("Vendor (hsn/myprotein/bulk)")
    vendor = VENDOR_ALIASES.get(vendor_input.lower(), vendor_input)

    product = ask("Product")

    print("Category:")
    print("1. protein")
    print("2. creatine")
    print("3. other")

    category = CATEGORY_TYPES.get(ask("Select category", "1"), "other")

    protein_type = None
    protein_pct = None

    if category == "protein":
        print("Protein type:")
        print("1. whey_concentrate")
        print("2. whey_isolate")
        print("3. other")

        protein_type = PROTEIN_TYPES.get(ask("Select protein type", "1"), "other")
        protein_pct = float(ask("Protein % (example 0.80)", "0.80"))

    weight_kg = float(ask("Weight kg"))
    price_eur = float(ask("Price EUR"))

    coupon = ask("Coupon", "none")
    source_url = ask("Source URL", "manual")

    new_offer = {
        "vendor": vendor,
        "product": product,
        "category": category,
        "protein_type": protein_type,
        "weight_kg": weight_kg,
        "price_eur": price_eur,
        "protein_pct": protein_pct,
        "coupon": coupon,
        "source_url": source_url,
    }

    payload.append(new_offer)

    save_json(payload)

    print("Offer added successfully.")
    print("Rebuilding reports...")

    rebuild_reports()

    print("Done.")


if __name__ == "__main__":
    main()

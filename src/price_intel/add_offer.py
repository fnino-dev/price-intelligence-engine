from __future__ import annotations

import argparse
import json
from pathlib import Path

from .cli import main as rebuild_reports


ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "data" / "current_offers.json"


def load_json() -> list[dict]:
    return json.loads(DATA.read_text(encoding="utf-8-sig"))


def save_json(payload: list[dict]) -> None:
    DATA.write_text(
        json.dumps(payload, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Add a new offer non-interactively.")

    parser.add_argument("--vendor", required=True)
    parser.add_argument("--product", required=True)
    parser.add_argument("--category", required=True, choices=["protein", "creatine", "other"])
    parser.add_argument("--protein-type", default=None)
    parser.add_argument("--protein-pct", type=float, default=None)
    parser.add_argument("--weight-kg", type=float, required=True)
    parser.add_argument("--price-eur", type=float, required=True)
    parser.add_argument("--coupon", default="none")
    parser.add_argument("--source-url", default="manual")
    parser.add_argument("--rebuild", action="store_true", help="Rebuild reports after adding offer.")

    return parser.parse_args()


def main() -> None:
    args = parse_args()

    if args.category == "protein":
        if not args.protein_type:
            raise SystemExit("--protein-type is required when --category protein")
        if args.protein_pct is None:
            raise SystemExit("--protein-pct is required when --category protein")

    payload = load_json()

    new_offer = {
        "vendor": args.vendor,
        "product": args.product,
        "category": args.category,
        "protein_type": args.protein_type,
        "weight_kg": args.weight_kg,
        "price_eur": args.price_eur,
        "protein_pct": args.protein_pct,
        "coupon": args.coupon,
        "source_url": args.source_url,
    }

    payload.append(new_offer)
    save_json(payload)

    print("Offer added:")
    print(json.dumps(new_offer, indent=2, ensure_ascii=False))

    if args.rebuild:
        rebuild_reports()


if __name__ == "__main__":
    main()

from __future__ import annotations

import argparse
import json
from pathlib import Path

from .add_offer import offer_key
from .cli import main as rebuild_reports
from .extractor_validation import validation_reason



ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "data" / "current_offers.json"
WARNINGS = ROOT / "data" / "reports" / "extraction_warnings.json"


def load_json(path: Path) -> list[dict]:
    return json.loads(path.read_text(encoding="utf-8-sig"))


def save_json(path: Path, payload: list[dict]) -> None:
    path.write_text(
        json.dumps(payload, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Batch import offers from a JSON file.")
    parser.add_argument("--file", required=True, help="Path to JSON file with offer list.")
    parser.add_argument("--rebuild", action="store_true")
    return parser.parse_args()


def main() -> None:
    args = parse_args()

    import_path = Path(args.file)
    if not import_path.is_absolute():
        import_path = ROOT / import_path

    current = load_json(DATA)
    incoming = load_json(import_path)

    if not isinstance(incoming, list):
        raise SystemExit("Import file must contain a JSON list.")

    index = {offer_key(offer): idx for idx, offer in enumerate(current)}

    added = 0
    updated = 0
    skipped = 0
    warnings: list[dict] = []

    for offer in incoming:
        reason = validation_reason(offer)
        if reason:
            skipped += 1
            warning = {"offer": offer, "reason": reason}
            warnings.append(warning)
            print(f"SKIPPED INVALID OFFER: {reason} | {offer.get('product', 'unknown')}")
            continue

        key = offer_key(offer)

        if key in index:
            current[index[key]] = offer
            updated += 1
        else:
            current.append(offer)
            index[key] = len(current) - 1
            added += 1

    save_json(DATA, current)
    save_json(WARNINGS, warnings)

    print(f"Imported {len(incoming)} offers.")
    print(f"Added: {added}")
    print(f"Updated: {updated}")
    print(f"Skipped invalid: {skipped}")

    if args.rebuild:
        rebuild_reports()


if __name__ == "__main__":
    main()

from __future__ import annotations

import json
from importlib import util as importlib_util
from pathlib import Path

from .cli import load_offers, render_report, write_best_buy_json
from .dashboard import OUTPUT as DASHBOARD_OUTPUT
from .dashboard import main as build_dashboard
from .history import append_history
from .import_offers import DATA as CURRENT_OFFERS_PATH
from .import_offers import load_json, save_json


ROOT = Path(__file__).resolve().parents[2]
REPORT = ROOT / "data" / "reports" / "best_buy.md"
HISTORY = ROOT / "data" / "history" / "price_history.csv"

DEFAULT_IMPORT_FILES = (
    ROOT / "data" / "imports" / "myprotein_today.json",
    ROOT / "data" / "imports" / "hsn_latest.json",
)


class StepFailed(RuntimeError):
    pass


def merge_import_file(import_path: Path) -> tuple[int, int, int]:
    current = load_json(CURRENT_OFFERS_PATH)
    incoming = load_json(import_path)

    if not isinstance(incoming, list):
        raise StepFailed(f"Import file must contain JSON list: {import_path}")

    index = {
        (
            str(offer.get("vendor", "")).lower(),
            str(offer.get("product", "")).lower(),
            str(offer.get("category", "")).lower(),
            str(offer.get("protein_type") or "").lower(),
            str(offer.get("weight_kg")),
            str(offer.get("coupon") or "").lower(),
        ): idx
        for idx, offer in enumerate(current)
    }

    added = 0
    updated = 0

    for offer in incoming:
        key = (
            str(offer.get("vendor", "")).lower(),
            str(offer.get("product", "")).lower(),
            str(offer.get("category", "")).lower(),
            str(offer.get("protein_type") or "").lower(),
            str(offer.get("weight_kg")),
            str(offer.get("coupon") or "").lower(),
        )
        if key in index:
            current[index[key]] = offer
            updated += 1
        else:
            current.append(offer)
            index[key] = len(current) - 1
            added += 1

    save_json(CURRENT_OFFERS_PATH, current)
    return len(incoming), added, updated


def run_imports(import_files: tuple[Path, ...] = DEFAULT_IMPORT_FILES) -> list[str]:
    messages: list[str] = []
    for path in import_files:
        if not path.exists():
            messages.append(f"SKIP missing {path}")
            continue
        total, added, updated = merge_import_file(path)
        messages.append(f"OK {path} imported={total} added={added} updated={updated}")
    return messages


def rebuild_reports() -> dict[str, str]:
    offers = load_offers()
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text(render_report(offers), encoding="utf-8")
    write_best_buy_json(offers)
    append_history(offers, HISTORY)
    return {
        "best_buy_md": str(REPORT),
        "best_buy_json": str(ROOT / "data" / "reports" / "best_buy.json"),
        "history_csv": str(HISTORY),
    }


def maybe_generate_alerts() -> str:
    if importlib_util.find_spec("price_intel.alerts") is None:
        return "SKIP alerts module not implemented"

    module = __import__("price_intel.alerts", fromlist=["main"])  # noqa: PLC0415
    if not hasattr(module, "main"):
        return "SKIP alerts.main not implemented"

    module.main()
    alerts_path = ROOT / "data" / "reports" / "alerts.json"
    return f"OK alerts generated at {alerts_path}"


def run_daily() -> int:
    summary: list[str] = []

    try:
        print("START imports")
        import_messages = run_imports()
        print("OK imports")
        summary.extend(import_messages)

        print("START reports")
        report_outputs = rebuild_reports()
        print("OK reports")
        summary.extend(f"OK generated {path}" for path in report_outputs.values())

        print("START dashboard")
        build_dashboard()
        print("OK dashboard")
        summary.append(f"OK generated {DASHBOARD_OUTPUT}")

        print("START alerts")
        alerts_message = maybe_generate_alerts()
        print("OK alerts")
        summary.append(alerts_message)

    except Exception as exc:  # noqa: BLE001
        print(f"FAILED {exc}")
        return 1

    print("SUMMARY")
    print(json.dumps(summary, indent=2, ensure_ascii=False))
    return 0


def main() -> None:
    raise SystemExit(run_daily())


if __name__ == "__main__":
    main()

from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
VENDOR_PROFILES_PATH = ROOT / "data" / "vendors" / "vendor_profiles.json"

DEFAULT_VENDOR_PROFILE = {
    "reliability": 70,
    "coupon_frequency": "unknown",
    "typical_discount_pct": 0,
    "pricing_behavior": "stable",
}


@lru_cache(maxsize=1)
def load_vendor_profiles() -> dict[str, dict[str, object]]:
    if not VENDOR_PROFILES_PATH.exists():
        return {}

    with VENDOR_PROFILES_PATH.open("r", encoding="utf-8") as f:
        raw = json.load(f)

    return {str(vendor): dict(profile) for vendor, profile in raw.items()}


def get_vendor_profile(vendor: str) -> dict[str, object]:
    profiles = load_vendor_profiles()
    profile = profiles.get(vendor)

    if profile is None:
        return dict(DEFAULT_VENDOR_PROFILE)

    merged = dict(DEFAULT_VENDOR_PROFILE)
    merged.update(profile)
    return merged

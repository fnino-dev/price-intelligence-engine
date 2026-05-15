from __future__ import annotations

from datetime import datetime, timezone

from price_intel.dashboard_html import render_dashboard_html


def test_render_dashboard_contains_required_sections() -> None:
    html = render_dashboard_html(now=datetime(2026, 1, 2, 3, 4, 5, tzinfo=timezone.utc))

    assert "Executive Price Dashboard" in html
    assert "Best Deals" in html
    assert "Alerts" in html
    assert "Historical Intelligence" in html
    assert "Vendor Intelligence" in html
    assert "Community Signals" in html
    assert "Extraction Warnings" in html
    assert "2026-01-02T03:04:05+00:00" in html


def test_render_dashboard_handles_missing_optional_files(monkeypatch) -> None:
    import price_intel.dashboard_html as dashboard_html

    monkeypatch.setattr(dashboard_html, "COMMUNITY_DEALS", dashboard_html.ROOT / "data" / "community" / "missing_deals.json")
    monkeypatch.setattr(dashboard_html, "COMMUNITY_COUPONS", dashboard_html.ROOT / "data" / "community" / "missing_coupons.json")
    monkeypatch.setattr(dashboard_html, "WARNINGS", dashboard_html.ROOT / "data" / "reports" / "missing_warnings.json")

    html = render_dashboard_html(now=datetime(2026, 1, 2, 3, 4, 5, tzinfo=timezone.utc))

    assert "No data available." in html

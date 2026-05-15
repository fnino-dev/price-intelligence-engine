from pathlib import Path

from price_intel import run_daily


def test_run_imports_skips_missing_files(tmp_path: Path):
    missing = tmp_path / "missing.json"

    messages = run_daily.run_imports((missing,))

    assert messages == [f"SKIP missing {missing}"]


def test_merge_import_file_upserts(monkeypatch, tmp_path: Path):
    current_path = tmp_path / "current.json"
    incoming_path = tmp_path / "incoming.json"

    current_path.write_text(
        '[{"vendor":"A","product":"P","category":"protein","protein_type":"whey","weight_kg":1,"price_eur":10}]',
        encoding="utf-8",
    )
    incoming_path.write_text(
        '[{"vendor":"A","product":"P","category":"protein","protein_type":"whey","weight_kg":1,"price_eur":9},'
        '{"vendor":"B","product":"Q","category":"protein","protein_type":"whey","weight_kg":1,"price_eur":8}]',
        encoding="utf-8",
    )

    monkeypatch.setattr(run_daily, "CURRENT_OFFERS_PATH", current_path)

    total, added, updated = run_daily.merge_import_file(incoming_path)

    assert (total, added, updated) == (2, 1, 1)


def test_maybe_generate_alerts_skips_when_module_missing(monkeypatch):
    monkeypatch.setattr(run_daily.importlib_util, "find_spec", lambda _name: None)

    result = run_daily.maybe_generate_alerts()

    assert result == "SKIP alerts module not implemented"

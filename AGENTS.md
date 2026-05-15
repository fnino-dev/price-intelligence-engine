# AGENTS Guide

## Project philosophy
- **Deterministic-first**: prefer repeatable logic and explicit rules over opaque heuristics.
- **Local-first**: this project should run from local files and local workflows by default.
- **Dataset-oriented**: source-of-truth is structured artifacts (`JSON`, `Markdown`, `CSV`) in-repo.
- **Human-readable outputs**: reports and intermediate outputs must be understandable without extra tooling.

## Architecture rules
- Keep the current lightweight Python module architecture in `src/price_intel/`.
- Avoid unnecessary frameworks, services, or orchestration layers.
- Do not introduce databases unless there is a clear, justified requirement.
- Do not default to scraping-heavy architecture; prefer stable imports and curated datasets.

## Coding rules
- Favor small pure functions with deterministic inputs/outputs.
- Keep side effects (I/O, file writes) explicit and isolated.
- Preserve backwards-compatible CLI and dashboard workflows unless a task explicitly requires change.
- Keep generated artifacts plain and inspectable (`.json`, `.md`, `.csv`).

## Data validation rules
- Never trust extracted prices blindly.
- Always validate suspicious prices before using them in reports or decisions.
- Treat blocked pages, CAPTCHA pages, malformed payloads, and partial extraction outputs as invalid until verified.
- If a value cannot be confidently validated, mark it for review instead of silently accepting it.

## Agent workflow
1. Read `README.md` and relevant modules before changing behavior.
2. Scope edits tightly to the requested task; do not modify unrelated files.
3. Keep outputs deterministic and easy to audit.
4. Run validation commands and report results clearly.

## Validation commands
```powershell
$env:PYTHONPATH = "$PWD\src"
pytest
python -m price_intel.cli
python -m price_intel.dashboard
```

## Long-term direction
- Expand coverage by adding reliable datasets and validation rules first.
- Improve scoring/report quality while preserving determinism and auditability.
- Prefer incremental improvements to extraction/import quality over platform complexity.

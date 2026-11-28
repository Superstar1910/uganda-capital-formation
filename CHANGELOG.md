# Change log
## 0.3 (in progress) — 28 November 2026
Evidence and reconciliation work, plus the start of the research publication programme.
- R03 passed: the five hosted pages are byte-identical to `dist/` (`data/provenance/deployment-parity-2026-11-28.csv`).
- R04: added `models/fetch_macro.py`, unmodified raw snapshots (`data/raw/2026-11-28/`) and 1,216 tidy WDI and IMF WEO (Oct 2026) observations (`data/observations/`).
- R05: added `models/macro_reconciliation.py` and `data/provenance/conflicts-evidence-2026-11-28.csv`. Proposed treatments await approval; no scenario defaults or site numbers changed.
- R06: publication manifest, editorial calendar, checklist and the Edition 1 draft package (`publications/`).
- Observatory indicator map and an empty activity register (`data/observatory/`); team operating rhythm and backlog (`implementation/team/`).
- Public site: removed the coverage-audit and inspection pages from `dist/` (moved to `internal/site-archive/`, not deployed); removed audit and reconciliation wording and the conflicts table from public pages; links go to the GitHub repository instead; fixed horizontal overflow on phones.
- Site layout: five-item menu on every page; new Observatory page (`dist/observatory.html`); the 16 caveat boxes merged into one Important information section; key-numbers strip generated from `data/observations/` by `scripts/build_site.py`; edition stamp updated to 0.3.
- New tests for CAGR, the growth decomposition identity and null handling.
## 0.2 — 13 October 2026
Expanded from a landing-page framework to a project-informed national programme. Reviewed project folder sources, June strategy and prior project decisions. Added seven platform concepts, institutional roles, retirement module, Gate 0–5 manual, synergies map, commercial/facility economics, scoped 90/100-day plans, provenance/conflicts and piecewise article scenario. Kept confidential originals outside the downloadable package. All inherited numerical assumptions remain labelled.

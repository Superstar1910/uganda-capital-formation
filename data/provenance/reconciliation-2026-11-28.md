# Release 0.3 — evidence reconciliation baseline

Audit date: 2026-11-28. This is a working audit, not a verified data release.

The main branch contains 20 registered historical artifacts (10 documents, 10 graphics), 12 documented conflicts, seven financing platforms and ten workstreams. Prior synthesis is not proof of source fidelity. A Library metadata search located the June strategy deck, retirement execution paper, original hybrid infrastructure fund deck and requirements text. Full content/version verification remains pending. No confidential originals are included here.

## Release gates

| ID | Task | Status | Acceptance evidence |
|---|---|---|---|
| R01 | Source inventory | In progress — blocked on private originals | Final version, source date, checksum, coverage and publication classification for each artifact. Requires access to the private library; not possible from the public repository |
| R02 | Visual reconciliation | Open — blocked on visual library | Approved image matched to hosted asset and current numeric claims. The external visual library is not in the repository |
| R03 | Deployment parity | **Passed 2026-11-28** | All five hosted pages byte-identical (SHA-256) to `dist/` at main 2dc032a; see `deployment-parity-2026-11-28.csv` |
| R04 | Historical macro data | **Retrieved; awaiting review** | 1,216 WDI and IMF WEO (Oct 2026) observations with units, periods, retrieval dates and sources in `data/observations/`; raw snapshots in `data/raw/2026-11-28/`. UBOS fiscal-year tables still to be added |
| R05 | Numerical conflicts | In progress — evidence attached | `conflicts-evidence-2026-11-28.csv` tests the GDP, CAGR and investment-share conflicts against observations. Proposed treatments need approval; nothing overwritten |
| R06 | Publication manifest | In progress | `publications/manifest.csv` now maps each edition to sources, lever and review status |

## Update — 2026-11-28 (afternoon)

Findings from `models/macro_reconciliation.py` (review required before any number changes on the site):

- The article's USD62bn 2025 baseline is consistent with World Bank WDI calendar-2025 GDP (USD61.99bn). The strategy's ~USD50bn 2023 is a rounding of USD48.77bn. The USD69bn FY2025/26 figure is 3.8% above the IMF WEO value under the 2025 label (USD66.45bn). The fiscal-year mapping is still unverified.
- Reaching USD500bn by 2040 requires 14.9% a year nominal USD growth from 2025 (15 elapsed years). The 2016–2025 pace was 8.7% a year: 4.95% real growth, 4.35% domestic prices and 0.7% a year UGX depreciation. A 2015 start gives 6.7%, but that year's WDI conversion factor is about 13% off the official rate, so 2016 is the preferred start year.
- The IMF WEO projects USD115.8bn by 2031, implying 17.6% a year would then be needed to 2040.
- Gross capital formation was 22.65% of GDP (USD14.0bn) in 2025, against a 24.0% average for 2015–2025.
- The WDI USD GDP series uses an implied conversion factor that departs from the official average rate (−12.7% in 2015). UGX series must not be converted with a different rate without saying so.
- The IMF series for national savings and total investment (NGSD_NGDP, NID_NGDP) returned no Uganda values in this snapshot.

## Quantitative controls

Retain USD50bn/2023, USD62bn/2025 and USD69bn/FY2025-26 as separate inherited scenarios until verified. Calculate nominal USD CAGR from explicit elapsed years. Separate real growth, inflation and FX. The article's 2040 USD200bn GCF versus USD120bn at 24% on the same target GDP path is a conditional investment-share gap, not a verified financing shortfall. Build a separate BAU GDP path in release 0.4. Distinguish stocks, flows, guarantees and refinancing.

## Publication controls

Public research only; confidential originals and unverified credentials stay private. Website inspection without download buttons does not prevent copying public GitHub content. Review via pull request; do not merge numerical revisions before evidence checks. Existing main branch and hosted site remain unchanged by this baseline.

# Observations

- `macro-observations.csv` holds tidy annual observations for Uganda from World Bank WDI (calendar years) and the IMF WEO DataMapper (October 2026 vintage; IMF year labels, reported on a fiscal-year basis). It follows the schema in `data/README.md`. Every row is `retrieved_unreviewed` until a maintainer signs it off.
- `reconciliation-checks.csv` holds the output of `models/macro_reconciliation.py`: baseline checks, required CAGRs, the growth decomposition (real, prices, FX), GCF shares and the IMF reference path.

Rebuild:

```
python models/fetch_macro.py            # WDI (needs network); IMF snapshots via the curl loop in the script docstring
python models/fetch_macro.py --offline  # rebuild from data/raw/<date>/
python models/macro_reconciliation.py
```

Rules: do not splice WDI calendar-year values with IMF/UBOS fiscal-year values. IMF values after 2025 are projections. Missing data stay blank. The WDI USD series uses its own UGX conversion factor; see `reconciliation-checks.csv`, check `3 conversion`.

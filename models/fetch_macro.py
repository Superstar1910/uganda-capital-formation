"""Retrieve Uganda macro observations from primary public APIs (World Bank WDI, IMF WEO DataMapper).

Standard library only. Usage:
    python models/fetch_macro.py            # fetch, snapshot raw JSON, rebuild tidy CSV
    python models/fetch_macro.py --offline  # rebuild tidy CSV from existing raw snapshots

The IMF DataMapper refuses requests from Python's HTTP client, so IMF snapshots are retrieved with curl:
    for c in NGDPD NGDP_RPCH PCPIPCH NID_NGDP NGSD_NGDP GGXWDG_NGDP GGXCNL_NGDP; do
      curl -sS --fail -o data/raw/$(date +%F)/imf_$c.json https://www.imf.org/external/datamapper/api/v1/$c/UGA; done
    curl -sS --fail -o data/raw/$(date +%F)/imf_indicators.json https://www.imf.org/external/datamapper/api/v1/indicators
NID_NGDP and NGSD_NGDP returned no Uganda values in the 2026-11-28 snapshot; they remain absent, not zero.
and then this script is run (it fetches WDI itself and reads whatever IMF snapshots are present).

Raw responses are preserved unmodified under data/raw/<retrieval-date>/ (governance/REFRESH.md step 1).
The tidy file data/observations/macro-observations.csv follows the observation schema in data/README.md.
Missing observations stay null (empty), never zero. IMF values for years after the latest actual are
WEO projections and are labelled as such using the WEO vintage's last-actual year supplied below.
"""
import argparse, csv, datetime as dt, json, os, sys, urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / 'data' / 'raw'
OUT = ROOT / 'data' / 'observations' / 'macro-observations.csv'

# indicator code -> (description, unit, price basis, stock/flow)
WDI = {
    'NY.GDP.MKTP.CD': ('GDP', 'USD', 'current prices, market exchange rate', 'flow'),
    'NY.GDP.MKTP.CN': ('GDP', 'UGX', 'current prices', 'flow'),
    'NY.GDP.MKTP.KD': ('GDP', 'USD', 'constant 2015 prices', 'flow'),
    'NY.GDP.MKTP.KD.ZG': ('Real GDP growth', 'percent', 'constant prices', 'rate'),
    'NY.GDP.DEFL.KD.ZG': ('GDP deflator inflation', 'percent', 'n/a', 'rate'),
    'FP.CPI.TOTL.ZG': ('CPI inflation', 'percent', 'n/a', 'rate'),
    'PA.NUS.FCRF': ('Official exchange rate, period average', 'UGX per USD', 'n/a', 'rate'),
    'NE.GDI.TOTL.ZS': ('Gross capital formation', 'percent of GDP', 'current prices', 'flow'),
    'NE.GDI.TOTL.CD': ('Gross capital formation', 'USD', 'current prices, market exchange rate', 'flow'),
    'NE.GDI.FTOT.ZS': ('Gross fixed capital formation', 'percent of GDP', 'current prices', 'flow'),
    'NY.GDS.TOTL.ZS': ('Gross domestic savings', 'percent of GDP', 'current prices', 'flow'),
    'NY.GNS.ICTR.ZS': ('Gross national savings', 'percent of GDP', 'current prices', 'flow'),
    'BX.KLT.DINV.WD.GD.ZS': ('FDI net inflows', 'percent of GDP', 'current prices', 'flow'),
    'FS.AST.PRVT.GD.ZS': ('Domestic credit to private sector', 'percent of GDP', 'current prices', 'stock'),
    'NE.EXP.GNFS.ZS': ('Exports of goods and services', 'percent of GDP', 'current prices', 'flow'),
}
IMF = {
    'NGDPD': ('GDP', 'USD billions', 'current prices, market exchange rate', 'flow'),
    'NGDP_RPCH': ('Real GDP growth', 'percent', 'constant prices', 'rate'),
    'PCPIPCH': ('CPI inflation, average', 'percent', 'n/a', 'rate'),
    'NID_NGDP': ('Total investment', 'percent of GDP', 'current prices', 'flow'),
    'NGSD_NGDP': ('Gross national savings', 'percent of GDP', 'current prices', 'flow'),
    'GGXWDG_NGDP': ('General government gross debt', 'percent of GDP', 'current prices', 'stock'),
    'GGXCNL_NGDP': ('General government net lending/borrowing', 'percent of GDP', 'current prices', 'flow'),
}
# Uganda in the WEO is reported on a fiscal-year basis (FY July-June, labelled by the year in which it starts
# per IMF country convention); treat the IMF year label as reported and keep it distinct from WDI calendar data.
# Snapshot of 2026-11-28 is the October 2026 WEO (see imf_indicators.json). Years after 2025 are certainly
# projections; 2025 and possibly 2024 may be staff estimates. The exact boundary must be checked against the
# WEO country metadata before any value is labelled an actual.
IMF_LAST_ACTUAL = 2025
IMF_BASIS = 'IMF WEO year label (Uganda reported on fiscal-year basis; verify mapping)'


def get(url):
    req = urllib.request.Request(url, headers={'User-Agent': 'research-data-client/1.0'})
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.read()


def fetch(day):
    d = RAW / day
    d.mkdir(parents=True, exist_ok=True)
    for code in WDI:
        url = f'https://api.worldbank.org/v2/country/UGA/indicator/{code}?format=json&per_page=200'
        (d / f'wdi_{code}.json').write_bytes(get(url))


def tidy(day):
    d = RAW / day
    rows = []
    for code, (name, unit, basis, kind) in WDI.items():
        p = d / f'wdi_{code}.json'
        if not p.exists():
            continue
        meta, data = json.loads(p.read_text())
        for o in data or []:
            rows.append(dict(source='World Bank WDI', indicator=code, metric=name, period=o['date'],
                             period_basis='calendar year', unit=unit, price_basis=basis, stock_or_flow=kind,
                             value='' if o['value'] is None else o['value'], evidence_class='official actual',
                             source_url=f'https://api.worldbank.org/v2/country/UGA/indicator/{code}',
                             retrieval_date=day, last_updated=meta.get('lastupdated', ''),
                             verification_status='retrieved_unreviewed'))
    mp = d / 'imf_indicators.json'
    imf_meta = json.loads(mp.read_text())['indicators'] if mp.exists() else {}
    for code, (name, unit, basis, kind) in IMF.items():
        p = d / f'imf_{code}.json'
        if not p.exists():
            continue
        series = json.loads(p.read_text()).get('values', {}).get(code, {}).get('UGA', {})
        for year, v in sorted(series.items()):
            proj = int(year) > IMF_LAST_ACTUAL
            rows.append(dict(source='IMF WEO DataMapper', indicator=code, metric=name, period=year,
                             period_basis=IMF_BASIS, unit=unit, price_basis=basis, stock_or_flow=kind,
                             value=v, evidence_class='IMF projection' if proj else 'IMF estimate or actual (boundary unverified)',
                             source_url=f'https://www.imf.org/external/datamapper/api/v1/{code}/UGA',
                             retrieval_date=day, last_updated=imf_meta.get(code, {}).get('last-modified', ''),
                             verification_status='retrieved_unreviewed'))
    rows.sort(key=lambda r: (r['source'], r['indicator'], r['period']))
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with OUT.open('w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    return len(rows)


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--offline', action='store_true')
    ap.add_argument('--date', default=dt.date.today().isoformat())
    a = ap.parse_args()
    if not a.offline:
        fetch(a.date)
    print(f'{tidy(a.date)} observations written to {OUT.relative_to(ROOT)}', file=sys.stderr)

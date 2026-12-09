"""Release 0.3 macro reconciliation (gates R04/R05). Standard library only.

Reads data/observations/macro-observations.csv (built by fetch_macro.py) and writes
data/observations/reconciliation-checks.csv. Prints a short report.

Checks:
  1. Inherited GDP baselines (USD50bn/2023, USD62bn/2025, USD69bn FY2025/26) against WDI and IMF observations.
  2. Nominal USD CAGR required to reach USD500bn in 2040, from explicit start years (elapsed years stated).
  3. Decomposition of nominal USD GDP growth into real growth, domestic price change (GDP deflator) and FX:
       (1 + g_usd) = (1 + g_real) * (1 + deflator) / (1 + depreciation)
     The residual measures how far the published series are mutually consistent.
  4. Gross capital formation (GCF) share of GDP: historical average versus scenario investment rates.
  5. IMF-anchored reference path: what the IMF WEO projects, and the growth needed after its horizon.
Nothing here changes scenario defaults; outputs are evidence for review (governance/PUBLICATION.md).
"""
import csv, statistics
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OBS = ROOT / 'data' / 'observations' / 'macro-observations.csv'
OUT = ROOT / 'data' / 'observations' / 'reconciliation-checks.csv'
TARGET, TARGET_YEAR = 500.0, 2040

INHERITED = [  # (label, period, USD bn, where it came from)
    ('Strategy baseline', '2023', 50.0, 'Ten-fold growth strategy: approximately USD50bn in 2023'),
    ('Article baseline', '2025', 62.0, 'September 2026 article'),
    ('Older deck baseline', 'FY2025/26', 69.0, 'Older national programme deck'),
]


def load(path=OBS):
    s = {}
    with open(path) as f:
        for r in csv.DictReader(f):
            if r['value'] != '':
                s.setdefault(r['indicator'], {})[int(r['period'])] = float(r['value'])
    return s


def cagr(start, end, years):
    if start <= 0 or end <= 0 or years <= 0:
        raise ValueError('CAGR needs positive values and elapsed years')
    return (end / start) ** (1 / years) - 1


def decompose(real_pct, deflator_pct, fx_now, fx_prev):
    """Implied USD growth from components; depreciation measured as UGX per USD change."""
    dep = fx_now / fx_prev - 1
    return (1 + real_pct / 100) * (1 + deflator_pct / 100) / (1 + dep) - 1, dep


def run(s):
    rows = []
    add = lambda check, period, metric, value, unit, note: rows.append(
        dict(check=check, period=period, metric=metric, value=round(value, 4) if value is not None else '',
             unit=unit, note=note))
    wdi, imf = s['NY.GDP.MKTP.CD'], s.get('NGDPD', {})
    # 1. baselines
    for label, period, val, src in INHERITED:
        if period.startswith('FY'):
            y = int(period[2:6])  # FY2025/26 -> IMF label 2025 (assumed fiscal-year mapping; verify)
            obs, obs_src = imf.get(y), f'IMF WEO NGDPD year label {y}'
        else:
            y = int(period)
            obs, obs_src = (wdi.get(y) or 0) / 1e9 or None, f'World Bank WDI NY.GDP.MKTP.CD {y}'
        add('1 baseline', period, f'{label} (inherited)', val, 'USD bn', src)
        if obs:
            add('1 baseline', period, f'{label} observed', obs, 'USD bn', obs_src)
            add('1 baseline', period, f'{label} difference', val / obs - 1, 'ratio', 'inherited / observed - 1')
    # 2. required CAGR
    last = max(wdi)
    for y in sorted({2023, 2025, last}):
        if y in wdi:
            n = TARGET_YEAR - y
            add('2 required CAGR', f'{y}-{TARGET_YEAR}', f'Nominal USD CAGR to USD{TARGET:.0f}bn from WDI {y}',
                cagr(wdi[y] / 1e9, TARGET, n), 'ratio per year', f'{n} elapsed years; start {wdi[y]/1e9:.2f}bn')
    hist = [y for y in range(2015, last + 1) if y in wdi and y - 10 in wdi]
    if 2015 in wdi:
        add('2 required CAGR', f'2015-{last}', 'Historical nominal USD CAGR (WDI)',
            cagr(wdi[2015] / 1e9, wdi[last] / 1e9, last - 2015), 'ratio per year', f'{last-2015} elapsed years')
    # Preferred window starts 2016: WDI's implied 2015 conversion factor is ~13% below the official rate,
    # which would understate the decade's USD growth. Both windows are reported.
    a = 2016
    kd, lcu = s['NY.GDP.MKTP.KD'], s['NY.GDP.MKTP.CN']
    if a in wdi and a in kd and a in lcu:
        n = last - a
        usd, real, nom = cagr(wdi[a], wdi[last], n), cagr(kd[a], kd[last], n), cagr(lcu[a], lcu[last], n)
        note = f'{n} elapsed years; preferred window (see 3 conversion)'
        add('2 required CAGR', f'{a}-{last}', 'Historical nominal USD CAGR (WDI)', usd, 'ratio per year', note)
        add('2 required CAGR', f'{a}-{last}', 'Historical real GDP CAGR (WDI)', real, 'ratio per year', note)
        add('2 required CAGR', f'{a}-{last}', 'Historical GDP deflator, compound', (1 + nom) / (1 + real) - 1, 'ratio per year', note)
        add('2 required CAGR', f'{a}-{last}', 'Historical UGX depreciation, compound (implied factor)',
            cagr(lcu[a] / wdi[a], lcu[last] / wdi[last], n), 'ratio per year', note)
    if 2015 in s['NY.GDP.MKTP.KD']:
        kd = s['NY.GDP.MKTP.KD']
        add('2 required CAGR', f'2015-{last}', 'Historical real GDP CAGR (WDI constant 2015 USD)',
            cagr(kd[2015], kd[last], last - 2015), 'ratio per year', 'real, not nominal')
    # 3. decomposition. WDI converts UGX GDP with its own conversion factor (implied = UGX GDP / USD GDP),
    # which is not always the official calendar-year average rate; both are reported.
    real, defl, fx, lcu = s['NY.GDP.MKTP.KD.ZG'], s['NY.GDP.DEFL.KD.ZG'], s['PA.NUS.FCRF'], s['NY.GDP.MKTP.CN']
    conv = {y: lcu[y] / wdi[y] for y in wdi if y in lcu}
    resid = []
    for y in range(2016, last + 1):
        if all(y in d for d in (real, defl, conv)) and y - 1 in conv:
            implied, dep = decompose(real[y], defl[y], conv[y], conv[y - 1])
            actual = wdi[y] / wdi[y - 1] - 1
            resid.append(actual - implied)
            add('3 decomposition', str(y), 'Nominal USD GDP growth (observed)', actual, 'ratio', 'WDI current USD')
            add('3 decomposition', str(y), 'Real growth', real[y] / 100, 'ratio', 'WDI')
            add('3 decomposition', str(y), 'GDP deflator', defl[y] / 100, 'ratio', 'WDI')
            add('3 decomposition', str(y), 'UGX depreciation vs USD (+ = weaker UGX)', dep, 'ratio', 'WDI implied conversion factor')
            add('3 decomposition', str(y), 'Residual (observed - implied)', actual - implied, 'ratio', 'identity check; should be near zero')
    for y in range(2015, last + 1):
        if y in conv and y in fx:
            add('3 conversion', str(y), 'WDI implied UGX per USD', conv[y], 'UGX per USD', 'UGX GDP / USD GDP')
            add('3 conversion', str(y), 'Implied vs official average rate', conv[y] / fx[y] - 1, 'ratio',
                'non-zero: WDI conversion differs from PA.NUS.FCRF; verify basis before converting other series')
    # 4. GCF
    gcf = s['NE.GDI.TOTL.ZS']
    for a, b in [(2015, last), (last - 4, last)]:
        vals = [gcf[y] for y in range(a, b + 1) if y in gcf]
        if vals:
            add('4 GCF share', f'{a}-{b}', 'Average GCF share of GDP (WDI)', statistics.mean(vals) / 100, 'ratio', f'{len(vals)} observations')
    if last in gcf:
        add('4 GCF share', str(last), 'GCF share of GDP (WDI)', gcf[last] / 100, 'ratio', 'latest observation')
        add('4 GCF share', str(last), 'GCF (WDI)', s['NE.GDI.TOTL.CD'][last] / 1e9, 'USD bn', 'flow, current prices')
    # 5. IMF reference path
    if imf:
        h = max(imf)
        add('5 IMF path', str(h), 'IMF WEO GDP at projection horizon', imf[h], 'USD bn', 'projection, not an actual')
        add('5 IMF path', f'{h}-{TARGET_YEAR}', f'Nominal USD CAGR needed after IMF horizon', cagr(imf[h], TARGET, TARGET_YEAR - h), 'ratio per year', f'{TARGET_YEAR-h} elapsed years')
        if 2025 in imf:
            add('5 IMF path', f'2025-{h}', 'IMF projected nominal USD CAGR', cagr(imf[2025], imf[h], h - 2025), 'ratio per year', 'WEO year labels')
    return rows, resid


if __name__ == '__main__':
    rows, resid = run(load())
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with OUT.open('w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    for r in rows:
        if not r['check'].startswith('3'):
            print(f"{r['check']:<16} {r['period']:<11} {r['metric']:<62} {r['value']} {r['unit']}")
    print(f'decomposition residuals: max abs {max(abs(x) for x in resid):.4f} across {len(resid)} years')

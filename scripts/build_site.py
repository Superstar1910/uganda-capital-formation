"""Build generated parts of the public site. Standard library only.

    python scripts/build_site.py

1. Key numbers: computed from data/observations/ and written between the
   <!--keynumbers:start--> and <!--keynumbers:end--> markers in dist/index.html.
2. dist/observatory.html: editions and schedule, from publications/manifest.csv,
   publications/editorial-calendar.csv and publications/site-config.json.
   An edition gets a link only when its manifest row has review_status "published"
   and a published_urls value. Drafts are never linked.
The output is deterministic, so CI can check that dist/ is up to date.
"""
import csv, html, json, re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DIST = ROOT / 'dist'
OBS = ROOT / 'data' / 'observations'
PUB = ROOT / 'publications'
NAV = [('research.html', 'Research'), ('programme.html', 'Programme'), ('index.html#model', 'Model'),
       ('observatory.html', 'Observatory'), ('index.html#collaborate', 'Work with us')]
E = html.escape


def nav(current=''):
    links = ''.join(f'<a href="{h}"{" aria-current=\"page\"" if h == current else ""}>{t}</a>' for h, t in NAV)
    return (f'<header><a class="brand" href="index.html">UGANDA / CAPITAL FORMATION</a>'
            f'<nav aria-label="Main navigation">{links}</nav></header>')


def key_numbers():
    obs = {}
    with open(OBS / 'macro-observations.csv') as f:
        for r in csv.DictReader(f):
            if r['value']:
                obs[(r['indicator'], r['period'])] = float(r['value'])
    chk = {}
    with open(OBS / 'reconciliation-checks.csv') as f:
        for r in csv.DictReader(f):
            chk[(r['period'], r['metric'])] = float(r['value'])
    year = max(int(p) for (i, p) in obs if i == 'NY.GDP.MKTP.CD')
    gdp = obs[('NY.GDP.MKTP.CD', str(year))] / 1e9
    gcf = obs[('NE.GDI.TOTL.ZS', str(year))]
    gcf_usd = obs[('NE.GDI.TOTL.CD', str(year))] / 1e9
    need = chk[(f'{year}-2040', f'Nominal USD CAGR to USD500bn from WDI {year}')]
    hist = chk[(f'2016-{year}', 'Historical nominal USD CAGR (WDI)')]
    real = chk[(f'2016-{year}', 'Historical real GDP CAGR (WDI)')]
    retrieved = sorted({p.name for p in (ROOT / 'data' / 'raw').iterdir() if p.is_dir()})[-1]
    tiles = [
        (f'US${gdp:.1f}bn', f'GDP in {year}'),
        (f'{need*100:.1f}%', f'nominal US$ growth a year needed, {year}–2040, to reach US$500bn'),
        (f'{hist*100:.1f}%', f'nominal US$ growth a year achieved, 2016–{year} ({real*100:.1f}% real)'),
        (f'{gcf:.1f}%', f'of GDP invested in {year} (about US${gcf_usd:.0f}bn)'),
    ]
    body = ''.join(f'<div class="kn"><strong>{v}</strong><span>{E(t)}</span></div>' for v, t in tiles)
    return ('<style>.keynums{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:18px;margin:10px 0 6px}'
            '.kn{border-top:3px solid var(--green);padding:14px 0}.kn strong{display:block;font:34px/1.1 Georgia,serif}'
            '.kn span{font-size:13px;color:var(--muted)}@media(max-width:800px){.keynums{grid-template-columns:repeat(2,minmax(0,1fr))}'
            '.kn strong{font-size:27px}}</style>'
            f'<div class="keynums" aria-label="Key numbers">{body}</div>'
            f'<p class="note">Source: World Bank World Development Indicators, retrieved {retrieved}. '
            'Growth rates are compound annual rates; the target path is an ambition, not a forecast. '
            '<a href="https://github.com/Superstar1910/uganda-capital-formation/tree/main/data/observations">Data and method ↗</a></p>')


def write_keynumbers():
    p = DIST / 'index.html'
    s = p.read_text()
    block = key_numbers()
    new = re.sub(r'(<!--keynumbers:start-->).*?(<!--keynumbers:end-->)', lambda m: m.group(1) + block + m.group(2), s, flags=re.S)
    if new == s and block not in s:
        raise SystemExit('keynumbers markers missing in dist/index.html')
    p.write_text(new)
    return block


def observatory(block):
    cfg = json.loads((PUB / 'site-config.json').read_text())
    with open(PUB / 'manifest.csv') as f:
        man = {r['slug']: r for r in csv.DictReader(f)}
    with open(PUB / 'editorial-calendar.csv') as f:
        cal = list(csv.DictReader(f))
    published = {r['date']: r for r in man.values() if r['review_status'] == 'published' and r['published_urls']}
    weekly = sorted((r for r in cal if r['series'] == 'Weekly flagship'), key=lambda r: r['date'])
    items = []
    for r in weekly:
        pub = published.get(r['date'])
        title = E(r['topic'])
        if pub:
            url = pub['published_urls'].split(';')[0].strip()
            items.append(f'<li><span class="d">{E(r["date"])}</span><a href="{E(url)}">{title}</a><span class="tag">Published</span></li>')
        else:
            items.append(f'<li><span class="d">{E(r["date"])}</span>{title}<span class="tag soon">Upcoming</span></li>')
    sub = cfg.get('substack_url', '').strip()
    if sub:
        cta = f'<a class="btn" href="{E(sub)}">Subscribe on Substack ↗</a>'
    else:
        email = E(cfg.get('contact_email', ''))
        cta = (f'<a class="btn" href="mailto:{email}?subject=Subscribe%20to%20the%20Capital%20Formation%20Observatory">'
               'Subscribe by email ↗</a>')
    linkedin = cfg.get('linkedin_url', '').strip()
    if linkedin:
        cta += f'<a class="btn secondary" href="{E(linkedin)}">Follow on LinkedIn ↗</a>'
    style = re.search(r'<style>.*?</style>', (DIST / 'programme.html').read_text(), re.S).group(0)
    extra = ('<style>.ed{list-style:none;padding:0;margin:0}.ed li{display:flex;gap:18px;align-items:baseline;flex-wrap:wrap;'
             'padding:14px 0;border-bottom:1px solid var(--line)}.ed .d{font-variant-numeric:tabular-nums;color:var(--muted);'
             'font-size:14px;min-width:96px}.ed .tag{margin-left:auto}.ed .tag.soon{background:#e6e9de}'
             '.sched{width:100%;border-collapse:collapse}.sched td{padding:10px 0;border-bottom:1px solid var(--line)}'
             '.actions{display:flex;gap:12px;flex-wrap:wrap;margin:22px 0}</style>')
    sched = ''.join(f'<tr><td>{a}</td><td>{b}</td></tr>' for a, b in [
        ('Every Tuesday', 'Flagship analysis of one investment, institution or idea'),
        ('Fortnightly', 'Explainer within the weekly series'),
        ('Monthly', 'Capital Formation Monitor'),
        ('Quarterly', 'Economic Transformation Review'),
        ('Annually', 'State of Capital Formation report')])
    return f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Observatory | Uganda Capital Formation</title><meta name="description" content="Uganda 2040 | The Capital Formation Observatory: weekly analysis of the investments, institutions and ideas that could build a $500 billion economy.">{style}{extra}</head><body>{nav('observatory.html')}<main>
<section><div class="eyebrow">Uganda 2040 | The Capital Formation Observatory</div><h1>Tracking the investments, institutions and ideas that could build a $500 billion economy.</h1><p class="lead">A weekly, independent and data-led series. Each edition explains what is happening, why it matters, which lever it moves and how we would know it is working.</p><div class="actions">{cta}</div></section>
<section><div class="eyebrow">Key numbers</div><h2>Where Uganda starts.</h2>{block}</section>
<section><div class="eyebrow">Editions</div><h2>The weekly series.</h2><ul class="ed">{''.join(items)}</ul><p class="note">Topics are planned; timely developments may take precedence. Every edition publishes its sources and data.</p></section>
<section><div class="eyebrow">Schedule</div><h2>What we publish.</h2><table class="sched"><tbody>{sched}</tbody></table></section>
<section><div class="eyebrow">Standards</div><h2>How we work.</h2><p>Dated primary sources and transparent assumptions. Announcements are kept separate from commitments, disbursements and productive spending; stocks are kept separate from flows; and guarantees, refinancing and recycled capital are not counted as new investment. Nominal dollar growth is never presented as real growth.</p><p><a href="https://github.com/Superstar1910/uganda-capital-formation">Data, code and editorial standards on GitHub ↗</a></p></section>
</main><footer>Edition 0.3 · November 2026 · Independent research convened by Oakstone Capital. Not an offer or a financing commitment. <a href="index.html#important">Important information</a></footer></body></html>
'''


if __name__ == '__main__':
    block = write_keynumbers()
    (DIST / 'observatory.html').write_text(observatory(block))
    print('built dist/index.html key numbers and dist/observatory.html')

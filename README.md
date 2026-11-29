# Uganda Capital Formation
An open research and implementation framework connecting Uganda’s US$500bn by 2040 ambition to productive investment. Convened by Oakstone Capital. **Edition 0.2 — project-informed programme.** Independent initiative; proposed institutional roles are not appointments, and no government mandate or financing commitment is asserted.

## Explore
Open `dist/index.html` for the scenario laboratory and `dist/programme.html` for programme architecture. No installation required. HTML is portable to a static host. Inspect methods and data in the browser, and leave feedback through GitHub issues or email. The website has no download links or exports.

## Integrated project work
Source register: `data/provenance/project-work-register.csv`. Twenty project-folder artifacts reviewed, plus the earlier June strategy and project decisions. The programme integrates:
- ten national workstreams and seven platform concepts;
- proposed MoFPED policy host, UDB execution anchor, non-regulatory NCFC, contemplated Old Mutual role, Oakstone advisory/PMO and GCIFP product-development lineage;
- preparation, de-risking and anchor-capital engines;
- pension fiduciary/eligibility/liquidity discipline and independent managers;
- Hybrid Infrastructure Fund preparation/investment/bond-recycling architecture;
- ATMS origination, arrears, market infrastructure and mineral-linked investability;
- facility synergies, scoped 90/100-day plans and commercial economics.

## Repository guide
- programme/: blueprint and twenty-chapter content map
- models/: reproducible scenario and economics calculations
- data/: provenance, definitions and source register
- institutions/: existing-facility/synergy map
- institutional-capital/: retirement platform and demand template
- financing-structures/: seven platform notes, risk/recycling and provider templates
- project-preparation/: Gate 0–5 manual, readiness, diligence and data-room templates
- policy-reforms/: arrears and market infrastructure
- implementation/: workstreams, timelines, fiscal/outcome reporting
- commercial/: services and operating sustainability
- benchmarks/: primary-source research agenda
- case-studies/: reusable execution lessons
- governance/: decision rights, publication, conflicts and refresh controls
- publications/archive/: prior article, marked for revalidation
- dist/: static public website (deployed)
- internal/site-archive/: former audit and inspection pages (not deployed)

## Run
`python models/scenario.py` reproduces the strategy illustration. `python models/article_scenario.py` reproduces the September article’s piecewise investment path. `python models/facility_economics.py` demonstrates recoverable-preparation cash flows. See individual model notes. Run `python -m unittest discover -s tests` for meaningful arithmetic/reconciliation checks.

## Limits and publication
Strategy illustration defaults are USD50bn/2023 → USD500bn/2040; rates are scenarios. The article’s USD62bn/2025 baseline and investment ramps are inherited research, not a refreshed actual release. Conflicting versions are preserved in `data/provenance/conflicts.csv`. No current national pipeline, legal opinion or deployable capital total is asserted. Confidential original documents and client data are excluded. Public repository: https://github.com/Superstar1910/uganda-capital-formation.

Code: MIT. New original framework documentation: CC BY 4.0. Archived work, source records, third-party data and branding retain their rights.


## Inspection and feedback
Live site: https://legesi.xyz/uganda-capital-formation/ . Methods and data are in this repository (`methodology/`, `models/`, `data/`). Leave comments/corrections through repository Issues. Website downloads, exports and packaged ZIP have been removed. A public GitHub repository inherently remains cloneable and its visible contents can be copied; this is not technical download prevention.


## Expanded research

Read the [research edition](https://legesi.xyz/uganda-capital-formation/research.html). The coverage audit and the earlier inspection page are internal working material and are no longer published on the site (`internal/site-archive/`). Source section mapping is in `data/provenance/section-coverage.csv`; primary references and verification depth are in `evidence-register.csv`. Full historical annual macro reconciliation and transaction-specific legal diligence remain open. Confidential originals and unverified credentials are excluded.


## Release 0.3 and the Observatory (in progress)
- Macro evidence: `data/observations/` (rebuild with `python models/fetch_macro.py --offline` and `python models/macro_reconciliation.py`).
- Release gates and findings: `data/provenance/reconciliation-2026-11-28.md`.
- Publication programme (*Uganda 2040 | The Capital Formation Observatory*): `publications/README.md`. The Edition 1 draft is in `publications/editions/2026-12-01-what-will-it-take/` and awaits review.
- Observatory and team: `data/observatory/`, `implementation/team/`.

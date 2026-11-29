# Publications — Uganda 2040 | The Capital Formation Observatory

*Tracking the investments, institutions and ideas that could build a $500 billion economy.*

| Path | What it is |
|---|---|
| `editorial-calendar.csv` | Planned editions, draft and review deadlines. Timely developments may take precedence |
| `manifest.csv` | One row per edition: slug, date, topic, lever, sources, review status, approvals, release commit and published URLs (R06) |
| `editions/<slug>/` | Each edition package: `article.md`, `linkedin.md`, `substack.md`, `social.md`, `visual-brief.md`, `sources.csv`, `data.csv` |
| `EDITORIAL_CHECKLIST.md` | Checklist every edition must pass before release |
| `research-book.md`, `archive/` | Existing research edition and archived article |

## Workflow per edition

1. **Draft** by the Thursday before publication, on a branch, with every figure in `sources.csv` (status `draft_for_review`).
2. **Fact-check and numbers**: the numerical reviewer re-runs the models and confirms every figure. Any material numerical change needs approval (programme section 11).
3. **Editorial review** against `EDITORIAL_CHECKLIST.md`; the visual is checked (R02) and its hash recorded.
4. **Approve**: fill in reviewers, approver and release commit in `manifest.csv`; merge the pull request.
5. **Publish** to legesi.xyz, then Substack, LinkedIn and socials. A person with access does this; nothing posts automatically. Record the URLs in `manifest.csv`.
6. **Update the site**: set the edition's `review_status` to `published`, fill in `published_urls`, run `python scripts/build_site.py` and merge. The Observatory page links an edition only after this step. Set `substack_url` and `linkedin_url` in `site-config.json` once the channels exist.

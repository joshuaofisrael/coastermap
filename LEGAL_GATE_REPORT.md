# Legal gate report — coastermap.com

Branch: `legal-gate-2027-01` · Draft PR only · No merge/deploy · Date checked: 1 Jan 2027

This report does **not** claim zero risk or legal compliance. Unresolved items need owner/counsel decisions.

## Issue table

| domain | exact URL | observed issue | priority | current evidence | fix made | test results | unresolved requirement / owner |
|---|---|---|---|---|---|---|---|
| coastermap.com | https://coastermap.com/methodology/ ; sitewide coaster/park/guide pages; `_build/rcdb.json`; `_build/scrape_new.py` | RCDB explicitly identified as source of stats/coords/operating lists; scraper builds a website database. RCDB TOU: “Using the content to construct other databases, websites or applications requires prior written permission.” No written commercial rights found in repo. | P0 | methodology: “Height, drop, speed… come from each coaster's RCDB entry”; expansion-log: “Stats: RCDB (scraped 10 Nov 2026)”; scrape_new.py fetches rcdb.com; TOU quote from https://rcdb.com/tou.htm (fetched 1 Jan 2027) | `LEGAL_HOLD_RCDB=true`; evidence copied to `_legal_hold/rcdb_source/`; scraper disabled; published RCDB-derived stats/intensity/layout/map pins/records/quiz trivia withheld with hold notices; height rules kept from official parks; `license-manifest.csv` | Remediation applied to 1877 HTML files; sample coaster keeps height rule only; tool JSON strips RCDB fields | Written RCDB permission or full independent re-source of every held fact — **counsel / Joshua**. Live site may still show pre-hold content until deploy approval |
| coastermap.com | https://coastermap.com/height-checker/ | Tool titled/described as coasters a child “can ride”; results headings “Can ride”; implied permission/safety | P0 | Live/repo title “Coasters Your Child Can Ride”; site.js headings “Can ride (…)”; FAQ “able to ride” | Retitled to published-rule match; copy states not permission/eligibility/safety; result labels are rule-match only; unknown rules fail closed (not classified); build.py + site.js updated | Local tool JSON: only min/am/ax/mx/mu + identity fields; unknown min count 113 classified fail-closed | Park rule freshness / measurement disputes — **Joshua**; counsel review of consumer wording optional |
| coastermap.com | All pages loading GA4 `G-CWQBJQ6YZY` | Nonessential GA4 fetched on every page without consent; privacy said Cloudflare-only / “sets no cookies for analytics” while GA4 present; AdSense discussed but creatives removed | P0/P1 | Unconditional gtag.js in HTML head; privacy Analytics section omitted GA4 | Consent banner (Accept/Reject equal); Consent Mode v2 denied defaults; gtag.js only after Accept; GPC→reject; Cookie settings withdraw; page_location stripped to origin+path; privacy updated 1 Jan 2027; AdSense remains unloaded | Consent Playwright: see Test results below | Google-certified CMP before personalised EEA/UK/CH ads — **Joshua**. CF beacon kept (no-cookie analytics per product/policy claim) — confirm with counsel if desired |
| coastermap.com | https://coastermap.com/quiz/ | Quiz/trivia used RCDB intensity classes and structure heights | P0 | quiz copy: “stats from RCDB”; trivia “Heights are from RCDB” | Quiz/trivia held; points users to height checker | Form replaced with hold notice; site.js disables quiz/trivia handlers | Rebuild quiz from non-RCDB signals only if desired — **Joshua** |
| coastermap.com | https://coastermap.com/map/ and in-page park/coaster maps | Pins used RCDB coordinates | P0 | methodology Maps + RCDB positions; leaflet data embeds lat/lon from scrape | Map pin blocks replaced with hold notice; leaflet includes commented out on held pages | Map page shows hold; coaster sample has no live map data script | Independent geodata if maps return — **Joshua** |
| coastermap.com | Guides: tallest/fastest/longest/steepest/most-intense/inversions/world-records/manufacturers/etc. | Rankings and maker pages built from RCDB stats/company pages | P0 | guides.py / explainers cite RCDB; pages list RCDB-derived leaders | Hold notices + ranking/table withhold on keyed slugs | Sample tallest guide shows hold | Re-source from parks/makers or keep held — **Joshua** |
| coastermap.com | https://coastermap.com/privacy/ https://coastermap.com/terms/ https://coastermap.com/disclaimer/ https://coastermap.com/copyright/ https://coastermap.com/contact/ https://coastermap.com/ad-disclosure/ https://coastermap.com/image-policy/ https://coastermap.com/credits/ | Legal-page inventory / accuracy vs behaviour | P1 | Pages present with LLC operator named; contact form; DMCA instructions; image policy says no ride photos | Privacy aligned to consent+GA4; disclaimer height-checker clarification; credits/methodology RCDB hold notes | Link check on legal URLs: see tests | Terms still mention linking to RCDB; limitation caps — **counsel**. FormSubmit/signup Worker DPAs — **Joshua** |
| coastermap.com | Accessibility (home, height-checker, privacy) | Need WCAG 2.2 AA target via automation + note limits | P1 | Prior unknown | axe-core scan on three pages | See Test results — automated only | Manual SR/keyboard pass + remediations — **qualified a11y review** |
| coastermap.com | logo.png, og.png, favicon.svg | Third-party image risk | monitor | image-policy/credits claim original; no ride photos found | Manifested; no photos held | File inventory: only logo/og/favicon + leaflet assets | Confirm originality of logo/og — **Joshua** |
| coastermap.com | Height CSV + height-band guides | Independently sourced park rules — adequate to keep under hold | no finding (kept) | CSV rows cite official_source_url; methodology height section | Left live; checker uses these only | CSV 1373 rows | Bulk factual scraping of park sites still has residual rights/ToS risk — **counsel** |
| coastermap.com | Live vs repo | Live Cloudflare/GitHub Pages may match repo for static pages | monitor | Live height-checker still pre-hold wording when fetched 1 Jan 2027 | Repo-side fix only; **do not deploy** per brief | Live still shows “can ride” until approved deploy | Port/deploy after approval — **Joshua** |

## Test results (branch local build on http://127.0.0.1:8765)

### Consent (Playwright, fresh contexts)
| Context | first load tracking | after Reject | after withdraw | after Accept |
|---|---|---|---|---|
| Local en-US / America/New_York | 0 gtag/GA/ad requests; banner visible | 0 | 0 | gtag.js + GA collect (expected) |
| Local de-DE / Europe/Berlin (EEA-like; **geo-IP not simulated**) | 0; banner visible | 0 | 0 | gtag.js + GA collect |
| Local + Sec-GPC:1 + `navigator.globalPrivacyControl=true` (header alone does not set the API in this Chromium) | 0; auto-rejected, banner hidden | 0 | 0 | explicit Accept can load GA |
| Live https://coastermap.com (pre-deploy) | **gtag + collect on first load** (no banner) | n/a | n/a | still ungated |

Equal Accept/Reject controls present locally; Cookie settings link injected in footer; `cm_cookie_consent` stored; Accept collect `dl=` uses origin+path without query string in smoke run.

### Height checker smoke
- Result headings use “Matches published … rule”; no “Can ride (” heading.
- States rule-match only / not permission or safety; unknown rules fail closed.
- Embedded JSON fields: `n,p,ps,u,min,am,ax,mx,mu` only.

### axe-core (home, /height-checker/, /privacy/)
- 0 violations reported with banner and after Reject (automated only; not a WCAG conformance claim).

### Link check (changed/legal/key pages)
- All sampled URLs returned HTTP 200 (including consent.js, legal-hold.json, height CSV, Raptor page, quiz/map holds).

### `python3 _build/check.py`
- `files 1877 issues 0` (title-length warnings may still print; not counted as issues).

## What remains unverified

- No counsel opinion; no RCDB written license located.
- No Google-certified CMP; personalised EEA ads must stay off.
- Signup Worker / FormSubmit processing agreements and retention not inspected beyond static references.
- Automated a11y only; no guarantee of WCAG conformance.
- Geo-IP for EEA consent UX cannot be simulated; locale/timezone contexts used instead.
- Whether every prose sentence on every coaster page is fully free of residual RCDB numbers after regex hold (spot-checked; FAQ/stat sections suppressed).

## Reversibility

- `_legal_hold/README.md` + `assets/legal-hold.json` + `_build/legal_config.py`
- Source JSON/scripts preserved under `_legal_hold/rcdb_source/`
- `_build/apply_legal_gate.py` documents the HTML transform; full rebuild path updated in `build.py`

# Legal gate report — coastermap.com

Branch: `legal-gate-2027-01` · Draft PR only · No merge/deploy  
Policy revision: **1 Jan 2027 owner facts policy** (public facts stay with credit; takedown only clear rule-2 material)

This report does **not** claim zero risk or legal compliance.

## Owner policy (binding for this revision)

1. Public facts stay up (names, stats, dates, heights, speeds, locations, etc.), restated in our layout/words with source credit/link. Do **not** remove factual pages/datasets just because facts also appear elsewhere.
2. Take down only clearly owned/protected material: copied photos/images, word-for-word article text/descriptions, distinctive written analysis/ratings text, or data under terms that **explicitly** prohibit the reuse relied on (cite the clause).
3. Sitewide corrections/takedown contact (contact form OK).

## What stays (restored / kept)

| Content | Why it stays |
|---|---|
| Coaster/park pages with height, speed, length, inversions, opening dates, manufacturers, map coordinates | Public facts restated in our tables/prose with RCDB and/or park source links |
| Height CSV + height-band guides | Official park-published height rules with source URLs |
| Quiz / trivia using intensity classes and structure heights | Factual/classificatory inputs with source credit in copy; not a photo or word-for-word article lift |
| Tallest/fastest/records/manufacturer guides | Factual rankings/lists with RCDB credit |
| Original editorial “what riding is like” / seat guidance | Our own words (not source article text) |
| Logo / favicon / og / SVG tiles | First-party graphics; no ride photos |
| Leaflet + OSM tiles | Licensed/attributed map stack |

## What comes down / stays restricted (rule 2 or harm prevention)

| Content | Why |
|---|---|
| Ride photos / park logos | None were published; image policy forbids unlicensed photos — **no deletion needed** |
| Word-for-word RCDB/park article prose | Not found as a wholesale copy in repo; if identified later, remove via takedown path |
| Height checker “can ride” / permission-or-safety framing | **Harm prevention** (original P0), not an IP takedown: tool reports published-rule **matches** only and fails closed on unknown rules |
| Ungated GA4 before consent | Privacy: GA4 loads only after Accept; privacy policy updated to match |
| Personalised AdSense in EEA without certified CMP | Still not loaded; unresolved for Joshua |

### RCDB TOU clause (residual; facts still published under owner policy)

From https://rcdb.com/tou.htm (checked 1 Jan 2027): content copyright © Duane Marden; **“Using the content to construct other databases, websites or applications requires prior written permission.”**  
Under the 1 Jan 2027 owner facts policy this is recorded for **counsel/Joshua**, not used to blank factual pages. Evidence archive: `_legal_hold/rcdb_source/`. `LEGAL_HOLD_RCDB=false`.

## Issue table (updated)

| domain | exact URL | observed issue | priority | current evidence | fix made | test results | unresolved / owner |
|---|---|---|---|---|---|---|---|
| coastermap.com | RCDB-sourced factual pages | Prior revision blanked facts broadly | P0 (policy) | Prior hold notices on ~1795 pages | **Restored** factual HTML from `main`; hold flag off | Raptor stats live again; 0 RCDB hold notices | Residual RCDB website-construction TOU — **counsel** |
| coastermap.com | `/height-checker/` | Permission/safety framing | P0 harm | Prior “Can ride” UI | Rule-match only; fail closed | Smoke pass | — |
| coastermap.com | all pages GA4 | Tracking before consent; privacy mismatch | P0/P1 | Live still ungated until deploy | Consent banner; privacy 1 Jan 2027 | Local 0 tracking before/after reject | Certified CMP — **Joshua** |
| coastermap.com | sitewide | Need corrections/takedown contact | P1 | Contact existed; no clear takedown pitch | “Corrections and takedown requests” on pages | Present on published index pages | Monitor responses — **Joshua** |
| coastermap.com | photos / verbatim text | Rule-2 protected material | monitor | image-policy: no ride photos | No rule-2 asset removed (none found published) | Inventory | Report disputed items via contact |

## Net diff size (vs `origin/main`)

Measured on this revision working tree:

- Prior facts-hold commit vs main was a large deletion/rewrite of coaster/park/guide bodies.
- After restore + narrow remediations: remaining delta is primarily consent script injection + corrections section on ~1.8k HTML pages, height-checker/privacy/disclaimer copy, `assets/consent.js` / style / site.js, `_legal_hold/` evidence archive, and report CSVs — **not** blanked factual coaster bodies.
- `git diff --shortstat origin/main` (this tip): **1895 files changed, 108576 insertions(+), 18817 deletions(-)** — large insertion share includes `_legal_hold/rcdb_source/` evidence copies of scrape JSON plus per-page consent/takedown script tags; factual coaster bodies are restored (not blanked).
- `git diff --shortstat` vs prior hold commit: **1888 files, +29635 / -18235** (net restore of withheld factual HTML).

## Tests (post policy revision)

Local smoke (http://127.0.0.1:8765):

- First-load tracking requests: **0**; consent banner visible; corrections heading present.
- Height checker: rule-match labels; no “Can ride (” heading.
- Raptor page: `#stats-h` present; **0** “RCDB-derived data on hold” notices.
- `python3 _build/check.py`: **issues 0**.

Full Playwright suite: re-run `_build/legal_tests/consent_and_a11y.mjs` before push; update `results.json`.

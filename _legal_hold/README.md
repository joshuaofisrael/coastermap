# Legal hold: RCDB-derived source material (reversible)

**Status:** `LEGAL_HOLD_RCDB=true` (see `_build/legal_config.py` and `assets/legal-hold.json`).

## Why

RCDB Terms of Use (https://rcdb.com/tou.htm, checked 1 Jan 2027) state that content is copyright Duane Marden / the Roller Coaster DataBase, and that **using the content to construct other databases, websites or applications requires prior written permission**. No written commercial permission for Coaster Map was found in this repository or site legal pages.

Scraping and republication evidence preserved here:

- `rcdb_source/rcdb.json` — scraped operating lists, stats, coordinates (noted in README / expansion-log as scraped 10 Nov 2026)
- `rcdb_source/rcdb_details.json` — parsed element lists / trains / restraints from cached RCDB pages
- `rcdb_source/scrape_new.py` — RCDB fetch/merge script
- `rcdb_source/details.py` — RCDB detail parser

Working copies may still exist under `_build/` so a future rights-cleared rebuild can resume without data loss. **Published HTML must not display RCDB-derived stats, intensity classes, map coordinates, layout/element lists, or record tables while this hold is active.**

## What stays live (independently sourced)

- Official park height rules and the height-requirements CSV (`assets/official-coaster-height-requirements.csv`)
- Height checker logic that only compares an entered height to a published park rule (no permission/safety claim)
- Height-band guides that are driven by those official rules
- Original site writing, logo/SVG graphics, Leaflet/OSM maps without RCDB pin coordinates

## How to reverse

1. Obtain written permission covering website/database reuse, or replace every held fact with an independently sourced primary citation.
2. Set `LEGAL_HOLD_RCDB=false` in `_build/legal_config.py` and `assets/legal-hold.json`.
3. Restore `_build/rcdb.json` / `rcdb_details.json` from this folder if needed.
4. Rebuild (`python3 _build/build.py`) and re-verify attributions.

Do not treat attribution or a generic image policy as permission.

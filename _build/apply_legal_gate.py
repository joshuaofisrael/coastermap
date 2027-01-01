#!/usr/bin/env python3
"""Apply legal-gate remediation to published HTML (reversible; preserves source under _legal_hold/).

Run from repo root: python3 _build/apply_legal_gate.py
"""
from __future__ import annotations

import json
import os
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
HOLD_NOTICE = (
    '<aside class="legal-hold" role="note">'
    "<h2>RCDB-derived data on hold</h2>"
    "<p>Ride statistics, intensity classes, layout/element lists, opening dates from RCDB, "
    "map coordinates and record tables that were compiled from the "
    '<a href="https://rcdb.com/" rel="nofollow noopener">Roller Coaster DataBase</a> '
    "are temporarily withheld. RCDB Terms of Use require prior written permission to use "
    "that content to construct other websites or databases, and no written commercial "
    "permission was found for Coaster Map.</p>"
    "<p>Published height requirements below continue to come from official park pages only. "
    'See <a href="/methodology/">sources and methods</a> and the reversible hold notes in '
    "<code>_legal_hold/</code>.</p>"
    "</aside>"
)
MAP_HOLD = (
    '<aside class="legal-hold" role="note">'
    "<h2>Coaster map pins on hold</h2>"
    "<p>Interactive pins that used RCDB map coordinates are withheld while the RCDB rights "
    "hold is active. Park height guides and the height checker remain available.</p>"
    '<p><a href="/height-checker/">Open the height checker</a> · '
    '<a href="/parks/">Browse parks by official height rules</a></p>'
    "</aside>"
)
RCDB_GUIDE_HOLD_SLUGS = {
    "tallest-roller-coasters",
    "fastest-roller-coasters",
    "longest-roller-coasters",
    "steepest-roller-coasters",
    "most-intense-roller-coasters",
    "roller-coasters-with-the-most-inversions",
    "world-record-roller-coasters",
    "theme-parks-with-the-most-roller-coasters",
    "best-first-roller-coasters",  # intensity/RCDB stats driven
}
# Manufacturer pages also cite RCDB company pages / ride lists.
MAKER_PREFIXES = (
    "bolliger-mabillard",
    "intamin",
    "vekoma",
    "mack-rides",
    "arrow-dynamics",
    "premier-rides",
    "rocky-mountain-construction",
    "gerstlauer",
    "roller-coaster-manufacturers",
)

OLD_GA = re.compile(
    r"<!-- Google tag \(gtag\.js\) -->\s*"
    r'<script async src="https://www\.googletagmanager\.com/gtag/js\?id=G-CWQBJQ6YZY"></script>\s*'
    r"<script>\s*"
    r"window\.dataLayer = window\.dataLayer \|\| \[\];\s*"
    r"function gtag\(\)\{dataLayer\.push\(arguments\);\}\s*"
    r"gtag\('js', new Date\(\)\);\s*"
    r"gtag\('config', 'G-CWQBJQ6YZY'\);\s*"
    r"</script>",
    re.S,
)
CONSENT_SNIPPET = (
    '<link rel="stylesheet" href="/assets/style.css?v=4">'
)  # unused placeholder; we bump style query separately

FOOTER_OLD = (
    "mapped and explained with height requirements and stats from official park pages "
    "and the Roller Coaster DataBase."
)
FOOTER_NEW = (
    "mapped and explained with height requirements from official park pages. "
    "RCDB-derived stats are on legal hold pending written permission."
)

SECTION_IDS_HOLD = (
    "feel-h",
    "spec-h",
    "stats-h",
    "int-h",
    "cmpx-h",
)


def replace_section_by_heading_id(html: str, heading_id: str, replacement: str) -> str:
    """Replace the <section> that contains h2/h3 id=heading_id."""
    # Find the section start that contains this id nearby
    pat = re.compile(
        rf'(<section\b[^>]*>)(.*?<h[23][^>]*\bid="{re.escape(heading_id)}"[^>]*>.*?)(</section>)',
        re.S,
    )

    def repl(m):
        return replacement

    new, n = pat.subn(repl, html, count=1)
    return new if n else html


def suppress_map_blocks(html: str) -> str:
    html = re.sub(
        r'<div id="map"[^>]*class="map"[^>]*>.*?</div>\s*'
        r'<script type="application/json" id="map-data">.*?</script>',
        MAP_HOLD,
        html,
        flags=re.S,
    )
    html = re.sub(
        r'<div id="[^"]+"[^>]*class="map"[^>]*>.*?</div>\s*'
        r'<script type="application/json" id="[^"]+-data">.*?</script>',
        MAP_HOLD,
        html,
        flags=re.S,
        count=3,
    )
    # Leaflet includes unused while coords held
    html = html.replace(
        '<link rel="stylesheet" href="/assets/leaflet.css">',
        "<!-- leaflet held with RCDB coords -->",
    )
    html = html.replace(
        '<script src="/assets/leaflet.js" defer></script>',
        "<!-- leaflet held with RCDB coords -->",
    )
    return html


def scrub_coaster_answer_and_lead(html: str) -> str:
    """Keep height requirement; drop RCDB speed/height/inversions/opened from answer + lead."""

    def fix_answer(m):
        inner = m.group(1)
        # Keep only height-requirement strong tag / companion / max clauses before first ';'
        # that are height related
        parts = [p.strip() for p in re.split(r";\s*", inner)]
        keep = []
        for p in parts:
            low = p.lower()
            if "height requirement" in low or "with a companion" in low or "maximum" in low or "with an adult" in low:
                keep.append(p)
        if not keep:
            keep = [
                "Published height rule: see Sources. "
                "RCDB-derived stats are withheld."
            ]
        text = "; ".join(keep)
        if not text.endswith("."):
            text += "."
        return f'<p class="answer">{text}</p>'

    html = re.sub(r'<p class="answer">(.*?)</p>', fix_answer, html, count=1, flags=re.S)

    # Soften lead paragraph that dumps RCDB dimensions: keep first sentence if it names type/park,
    # append hold note; remove dimension sentences.
    def fix_lead_para(p: str) -> str:
        if "ft tall" in p or "mph" in p or "ft of track" in p or "opened on" in p.lower():
            text = re.sub(r"<[^>]+>", "", p)
            first = text.split(". ")[0].strip()
            if re.search(r"\b\d+\s*(ft|mph)\b", first):
                return (
                    '<p>This page keeps the park\'s published height rule. '
                    "RCDB-derived ride statistics and layout details are on legal hold.</p>"
                )
            return (
                f"<p>{first}. RCDB-derived dimensions and opening history on this page "
                "are on legal hold pending written permission.</p>"
            )
        return p

    # Only the first prose <p> after answer
    html = re.sub(
        r'(<p class="answer">.*?</p>\s*)(<p>.*?</p>)',
        lambda m: m.group(1) + fix_lead_para(m.group(2)),
        html,
        count=1,
        flags=re.S,
    )
    return html


def hold_coaster_page(html: str) -> str:
    if 'class="legal-hold"' in html and "RCDB-derived data on hold" in html:
        # still scrub answer if needed
        pass
    else:
        # Insert hold notice after byline or h1
        html = re.sub(
            r'(<article class="coaster">.*?(?:</p>\s*){1,3})',
            lambda m: m.group(1) + HOLD_NOTICE,
            html,
            count=1,
            flags=re.S,
        )
    for hid in SECTION_IDS_HOLD:
        html = replace_section_by_heading_id(
            html,
            hid,
            f'<section class="legal-hold-suppressed" aria-hidden="true" data-held="{hid}"></section>',
        )
    # Intensity/who/best seat often share a grid with stats — suppress remaining intensity block if present
    html = re.sub(
        r'<section aria-labelledby="int-h">.*?</section>',
        '<section class="legal-hold-suppressed" aria-hidden="true" data-held="int-h"></section>',
        html,
        count=1,
        flags=re.S,
    )
    html = suppress_map_blocks(html)
    html = scrub_coaster_answer_and_lead(html)
    # Sources: remove RCDB list items
    html = re.sub(
        r"<li>[^<]*<a href=\"https://rcdb\.com/[^\"]+\"[^>]*>.*?</li>",
        "",
        html,
        flags=re.S,
    )
    html = re.sub(
        r"<li>Note: the park's ride page lists.*?RCDB.*?</li>",
        "",
        html,
        flags=re.S,
    )
    # FAQ details that cite RCDB numbers / intensity
    def faq_filter(m):
        block = m.group(0)
        low = block.lower()
        if "rcdb" in low or "ft tall" in low or "mph" in low or "how intense" in low or "scary" in low:
            return ""
        return block

    html = re.sub(r"<details>.*?</details>", faq_filter, html, flags=re.S)
    # Title/desc soft rewrite for coaster pages
    html = re.sub(
        r"(<title>)(.*?)(</title>)",
        lambda m: m.group(1)
        + re.sub(r"Stats?(?: &amp; Best Seat)?", "Height Rule", m.group(2))
        + m.group(3),
        html,
        count=1,
    )
    html = re.sub(
        r'content="([^"]*top speed[^"]*)"',
        lambda m: 'content="'
        + re.sub(r",?\s*top speed[^.,]*", "", m.group(1))
        .replace(" ft tall", "")
        .replace("How intense it is, best seat and who it suits.", "Official height rule only while RCDB stats are on hold.")
        + '"',
        html,
        count=3,
    )
    # Before you ride links to "can ride"
    html = html.replace(
        "shows every coaster they can ride",
        "compares published height rules (not permission or safety to ride)",
    )
    return html


def hold_park_page(html: str) -> str:
    if "RCDB-derived data on hold" not in html:
        html = re.sub(
            r"(<article[^>]*>|<h1[^>]*>.*?</h1>)",
            lambda m: m.group(0) + HOLD_NOTICE,
            html,
            count=1,
            flags=re.S,
        )
    # Lead sentence citing RCDB operating list
    html = re.sub(
        r" listed on RCDB as of [^.<]+",
        " in our height-rule coverage",
        html,
    )
    html = re.sub(
        r" The tallest is .*?(?=( The lowest|</p>))",
        "",
        html,
        count=1,
        flags=re.S,
    )
    # Intensity ranking sections
    html = re.sub(
        r"<section[^>]*>\s*<h2[^>]*>[^<]*by intensity.*?</section>",
        "",
        html,
        flags=re.S | re.I,
    )
    html = suppress_map_blocks(html)
    # Tables with Height / Top speed / Inversions / Intensity columns: blank RCDB cells
    html = re.sub(
        r'(<td data-v="[^"]*">)(\d+(?:\.\d+)?\s*(?:ft|mph))(</td>)',
        r"\1on hold\3",
        html,
    )
    html = re.sub(
        r"(n/a means RCDB lists no figure\.)",
        "RCDB-derived height/speed/inversion/intensity cells are on legal hold.",
        html,
    )
    html = re.sub(
        r"<li>[^<]*<a href=\"https://rcdb\.com/[^\"]+\"[^>]*>.*?</li>",
        "",
        html,
        flags=re.S,
    )
    return html


def slim_tool_json(html: str) -> str:
    """Strip RCDB fields from embedded coaster-data JSON; keep official height fields."""

    def repl(m):
        raw = m.group(1)
        try:
            data = json.loads(raw)
        except Exception:
            return m.group(0)
        slim = []
        for c in data:
            slim.append(
                {
                    "n": c.get("n"),
                    "p": c.get("p"),
                    "ps": c.get("ps"),
                    "u": c.get("u"),
                    "min": c.get("min"),
                    "am": c.get("am"),
                    "ax": c.get("ax"),
                    "mx": c.get("mx"),
                    "mu": c.get("mu"),
                    # Fail closed: no RCDB intensity/stat fields
                }
            )
        return (
            '<script type="application/json" id="coaster-data">'
            + json.dumps(slim, ensure_ascii=False)
            + "</script>"
        )

    return re.sub(
        r'<script type="application/json" id="coaster-data">(.*?)</script>',
        repl,
        html,
        count=1,
        flags=re.S,
    )


def fix_height_checker_page(html: str) -> str:
    html = slim_tool_json(html)
    html = html.replace(
        "<title>Ride Height Checker: Coasters Your Child Can Ride | Coaster Map</title>",
        "<title>Ride Height Checker: Published Height Rule Match | Coaster Map</title>",
    )
    html = re.sub(
        r'content="Enter your child&#x27;s height[^"]*"',
        'content="Enter a height and see which coasters\' published park height rules it matches. Not permission or safety to ride. Fail closed when a rule is unverified."',
        html,
    )
    html = re.sub(
        r'content="Enter your child\'s height[^"]*"',
        'content="Enter a height and see which coasters\' published park height rules it matches. Not permission or safety to ride. Fail closed when a rule is unverified."',
        html,
    )
    html = re.sub(
        r"<h1>Ride height checker: which coasters can my child ride\?</h1>",
        "<h1>Ride height checker: match a published park height rule</h1>",
        html,
    )
    html = re.sub(
        r'<p class="answer">Enter your child\'s height and pick a park\. We\'ll list every coaster they are tall enough for, the ones they can ride with a companion, and the ones to save for next year\.',
        '<p class="answer">Enter a height and pick a park. We report only whether that height matches each coaster\'s published park height rule (ride-alone, companion range, or maximum). This is not permission, eligibility, or safety advice.',
        html,
    )
    # entity-encoded apostrophes variant
    html = re.sub(
        r'<p class="answer">Enter your child&#x27;s height and pick a park\. We&#x27;ll list every coaster they are tall enough for, the ones they can ride with a companion, and the ones to save for next year\.',
        '<p class="answer">Enter a height and pick a park. We report only whether that height matches each coaster&#x27;s published park height rule (ride-alone, companion range, or maximum). This is not permission, eligibility, or safety advice.',
        html,
    )
    html = html.replace(
        "<strong>Always confirm at the ride.</strong> Parks measure at the entrance, rules change, and a ride can refuse anyone for safety reasons. Coasters with no verified requirement are listed separately so you can ask the park.",
        "<strong>Rule match only.</strong> Parks measure at the entrance and may refuse any rider. Coasters without a verified published rule are not classified (fail closed)—we do not guess.",
    )
    html = html.replace(
        "Our checker uses only those official numbers.",
        "Our checker uses only those official numbers and never claims you may or may not ride.",
    )
    # FAQ tweak
    html = html.replace(
        "so a rider exactly at the line is shown as able to ride in either unit.",
        "so a height exactly at the published line is shown as matching the rule in either unit.",
    )
    return html


def fix_quiz_page(html: str) -> str:
    html = slim_tool_json(html)
    if "RCDB-derived data on hold" not in html:
        html = re.sub(
            r"(<h1>.*?</h1>)",
            r"\1" + HOLD_NOTICE,
            html,
            count=1,
            flags=re.S,
        )
    html = re.sub(
        r'<p class="answer">Answer four quick questions.*?</p>',
        '<p class="answer">The quiz\'s RCDB intensity and trivia-height matching is on legal hold. '
        "Use the height checker to compare a height against published park rules only.</p>",
        html,
        count=1,
        flags=re.S,
    )
    # Disable forms visually via hold wrap
    html = re.sub(
        r'<form id="qz".*?</form>',
        '<p class="note">Quiz matching is disabled while RCDB-derived intensity data is held. '
        '<a href="/height-checker/">Use the height checker</a>.</p>',
        html,
        count=1,
        flags=re.S,
    )
    html = re.sub(
        r'<h2 id="tg-h">.*?<div id="tg".*?</div>',
        '<h2 id="tg-h">Coaster trivia</h2><p class="note">Trivia that used RCDB structure heights is on legal hold.</p>',
        html,
        count=1,
        flags=re.S,
    )
    return html


def hold_guide_if_needed(path: Path, html: str) -> str:
    slug = path.parent.name
    if slug in RCDB_GUIDE_HOLD_SLUGS or any(slug.startswith(p) for p in MAKER_PREFIXES) or slug.startswith("what-is-a-") and "rcdb" in html.lower():
        if "RCDB-derived data on hold" not in html:
            html = re.sub(
                r"(<article[^>]*>|<h1[^>]*>.*?</h1>)",
                lambda m: m.group(0) + HOLD_NOTICE,
                html,
                count=1,
                flags=re.S,
            )
        # Hide primary article lists/tables that are RCDB rankings
        html = re.sub(
            r"<ol>.*?</ol>",
            "<p class=\"note\">Ranking list withheld under RCDB legal hold.</p>",
            html,
            count=1,
            flags=re.S,
        )
        html = re.sub(
            r'<div class="tablewrap">.*?</div>',
            "<p class=\"note\">Stats table withheld under RCDB legal hold.</p>",
            html,
            count=2,
            flags=re.S,
        )
    # Type explainers that embed RCDB example stats — soft hold note if heavy RCDB
    if "guides/" in str(path) and html.lower().count("rcdb") >= 3 and "RCDB-derived data on hold" not in html:
        if slug.startswith("what-is-") or slug in {
            "roller-coaster-types",
            "best-seat-on-a-roller-coaster",
        }:
            html = re.sub(
                r"(<h1[^>]*>.*?</h1>)",
                r"\1" + HOLD_NOTICE,
                html,
                count=1,
                flags=re.S,
            )
    return html


def patch_consent_and_assets(html: str) -> str:
    html = OLD_GA.sub(
        "<!-- GA4 gated by /assets/consent.js (denied until Accept) -->",
        html,
    )
    html = html.replace('/assets/style.css?v=3', '/assets/style.css?v=4')
    html = html.replace('/assets/site.js?v=3', '/assets/site.js?v=4')
    if 'src="/assets/consent.js' not in html:
        html = html.replace(
            '<script src="/assets/site.js?v=4" defer></script>',
            '<script src="/assets/consent.js?v=1" defer></script><script src="/assets/site.js?v=4" defer></script>',
        )
    if FOOTER_OLD in html:
        html = html.replace(FOOTER_OLD, FOOTER_NEW)
    return html


def patch_methodology(html: str) -> str:
    html = re.sub(
        r"<h2>Ride stats and positions</h2><p>.*?</p>",
        "<h2>Ride stats and positions</h2><p><strong>On legal hold.</strong> "
        "Height, drop, speed, length, inversions, drop angle, g-force, opening date, manufacturer, "
        "model, type and map coordinates previously compiled from "
        '<a href="https://rcdb.com/" rel="nofollow noopener">RCDB</a> are withheld because RCDB '
        "Terms of Use require prior written permission to construct other websites or databases, "
        "and no written commercial permission was found. Independently sourced official park height "
        "rules remain published. Evidence of the prior scrape is preserved under <code>_legal_hold/</code>.</p>",
        html,
        count=1,
        flags=re.S,
    )
    html = re.sub(
        r"<h2>Intensity, who it suits and best seat</h2><p>.*?</p>",
        "<h2>Intensity, who it suits and best seat</h2><p><strong>On legal hold.</strong> "
        "Intensity labels and derived “who it suits” text that depended on RCDB classes or stats "
        "are withheld. Seat advice that is general style guidance without RCDB numbers may return "
        "after review; it is not a park rule and is not safety advice.</p>",
        html,
        count=1,
        flags=re.S,
    )
    return html


def patch_privacy(html: str) -> str:
    html = html.replace("Last updated 16 Nov 2026.", "Last updated 1 Jan 2027.")
    # Replace analytics section to match behavior
    html = re.sub(
        r"<h2>Analytics</h2><p>.*?</p>",
        "<h2>Analytics</h2><p>We use Cloudflare Web Analytics to count page views. It does not use "
        "cookies or local storage and does not track you across sites; it records basic, aggregated "
        "information such as the page visited, referrer, browser type and country. Separately, "
        "optional Google Analytics 4 (measurement ID G-CWQBJQ6YZY) loads <strong>only after you "
        "Accept</strong> cookies/analytics. Until you accept—or if you Reject, withdraw via Cookie "
        "settings, or send Global Privacy Control—we keep Consent Mode defaults denied "
        "(ad_storage, analytics_storage, ad_user_data, ad_personalization) and do not fetch the "
        "gtag.js script. When Analytics runs, page_location is limited to origin + path (query "
        "strings and personal fields are stripped).</p>",
        html,
        count=1,
        flags=re.S,
    )
    html = re.sub(
        r"<h2>Advertising</h2><p>.*?</p>\s*<p>.*?</p>",
        "<h2>Advertising</h2><p>AdSense creatives are not currently loaded on Coaster Map "
        "(ads.txt may remain for inventory readiness). If advertising returns, nonessential ad "
        "requests will require the same Accept choice. Serving personalised ads in the EEA/UK/CH "
        "would require a Google-certified CMP; none is installed today, so that remains an open "
        "owner item before personalised ads.</p>",
        html,
        count=1,
        flags=re.S,
    )
    html = re.sub(
        r"<h2>Cookies and similar technologies</h2><p>.*?</p>",
        "<h2>Cookies and similar technologies</h2><p>Coaster Map stores your Accept/Reject choice "
        "in local storage key <code>cm_cookie_consent</code> so we can honour it. Google Analytics "
        "may set cookies only after Accept. Cloudflare Web Analytics does not use cookies. The "
        "trivia streak key is disabled while RCDB trivia is held. Equal Accept and Reject controls "
        "appear in the consent banner; Cookie settings in the footer withdraws consent. Global "
        "Privacy Control is treated as Reject.</p>",
        html,
        count=1,
        flags=re.S,
    )
    return html


def patch_credits_about(html: str) -> str:
    html = html.replace(
        '<li>Ride statistics and coordinates: facts compiled from the <a href="https://rcdb.com/" rel="nofollow noopener">Roller Coaster DataBase</a>, linked on every coaster page.</li>',
        '<li>Ride statistics and coordinates previously compiled from the <a href="https://rcdb.com/" rel="nofollow noopener">Roller Coaster DataBase</a> are on legal hold (RCDB TOU requires prior written permission for website/database reuse; none found). Evidence retained under <code>_legal_hold/</code>.</li>',
    )
    html = html.replace(
        "Ride statistics, opening dates, manufacturers and map positions come from the Roller Coaster DataBase (RCDB).",
        "Ride statistics, opening dates, manufacturers and map positions previously taken from the Roller Coaster DataBase (RCDB) are on legal hold pending written permission.",
    )
    return html


def patch_home(html: str) -> str:
    if "RCDB-derived data on hold" not in html:
        html = re.sub(
            r'(<section class="hero">.*?<h1>.*?</h1>)',
            r"\1" + HOLD_NOTICE,
            html,
            count=1,
            flags=re.S,
        )
    html = html.replace(
        "with height rules from official park pages and stats from the Roller Coaster DataBase.",
        "with height rules from official park pages. RCDB-derived stats are on legal hold.",
    )
    html = html.replace(
        'Check what my child can ride',
        "Match a published height rule",
    )
    # Hold tallest/fastest home modules
    html = re.sub(
        r"<section><h2>Tallest coasters</h2><ol>.*?</ol></section>",
        "<section><h2>Tallest coasters</h2><p class=\"note\">Withheld under RCDB legal hold.</p></section>",
        html,
        count=1,
        flags=re.S,
    )
    html = re.sub(
        r"<section><h2>Fastest coasters</h2><ol>.*?</ol></section>",
        "<section><h2>Fastest coasters</h2><p class=\"note\">Withheld under RCDB legal hold.</p></section>",
        html,
        count=1,
        flags=re.S,
    )
    html = html.replace(
        "and every stat links to its RCDB entry.",
        "RCDB stats links are withheld under the legal hold.",
    )
    return html


def patch_map_page(html: str) -> str:
    html = suppress_map_blocks(html)
    if "Coaster map pins on hold" not in html:
        html = re.sub(
            r"(<h1>.*?</h1>)",
            r"\1" + MAP_HOLD,
            html,
            count=1,
            flags=re.S,
        )
    return html


def patch_coasters_index(html: str) -> str:
    if "RCDB-derived data on hold" not in html:
        html = re.sub(
            r"(<h1>.*?</h1>)",
            r"\1" + HOLD_NOTICE,
            html,
            count=1,
            flags=re.S,
        )
    html = re.sub(
        r'(<td data-v="[^"]*">)(\d+(?:\.\d+)?\s*(?:ft|mph))(</td>)',
        r"\1on hold\3",
        html,
    )
    html = re.sub(
        r"(n/a means RCDB lists no figure\.)",
        "RCDB-derived height/speed/inversion/intensity cells are on legal hold.",
        html,
    )
    return html


def process_file(path: Path) -> bool:
    raw = path.read_text(encoding="utf-8")
    html = raw
    rel = path.relative_to(ROOT).as_posix()

    html = patch_consent_and_assets(html)

    if rel == "index.html":
        html = patch_home(html)
    elif rel == "height-checker/index.html":
        html = fix_height_checker_page(html)
    elif rel == "quiz/index.html":
        html = fix_quiz_page(html)
    elif rel == "map/index.html":
        html = patch_map_page(html)
    elif rel == "coasters/index.html":
        html = patch_coasters_index(html)
    elif rel == "methodology/index.html":
        html = patch_methodology(html)
    elif rel == "privacy/index.html":
        html = patch_privacy(html)
    elif rel in {"credits/index.html", "about/index.html"}:
        html = patch_credits_about(html)
    elif rel.startswith("guides/"):
        html = hold_guide_if_needed(path, html)
    elif rel.startswith("parks/"):
        parts = Path(rel).parts
        # parks/<slug>/index.html or parks/<slug>/<coaster>/index.html
        if len(parts) == 3:
            html = hold_park_page(html)
        elif len(parts) == 4:
            html = hold_coaster_page(html)

    if html != raw:
        path.write_text(html, encoding="utf-8")
        return True
    return False


def main():
    changed = 0
    for path in sorted(ROOT.rglob("index.html")):
        if "/.git/" in path.as_posix():
            continue
        if process_file(path):
            changed += 1
    # also 404
    p404 = ROOT / "404.html"
    if p404.exists():
        t = p404.read_text(encoding="utf-8")
        nt = patch_consent_and_assets(t)
        if nt != t:
            p404.write_text(nt, encoding="utf-8")
            changed += 1
    print(f"updated {changed} files")


if __name__ == "__main__":
    main()

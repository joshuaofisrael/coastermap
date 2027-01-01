#!/usr/bin/env python3
"""Legal-gate HTML pass (owner policy 1 Jan 2027).

Public facts stay (names, stats, dates, heights, speeds, locations) with source credit.
This script does NOT withhold factual RCDB-sourced pages/datasets.

Applies only:
  - consent gating for nonessential analytics
  - height-checker harm wording (rule match only; fail closed)
  - corrections / takedown contact language
  - privacy text matching consent behaviour
"""
from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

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

TAKEDOWN_HTML = (
    '<section class="corrections" aria-labelledby="corrections-h">'
    '<h2 id="corrections-h">Corrections and takedown requests</h2>'
    "<p>If you believe something on Coaster Map is wrong, out of date, or that we have used "
    "material we should not (for example a photo, word-for-word text, or distinctive analysis), "
    'please use our <a href="/contact/">contact form</a>. We review these requests and remove '
    "or correct disputed content promptly when appropriate. Operator details are on our "
    '<a href="/about/">about</a> and <a href="/copyright/">copyright</a> pages.</p>'
    "</section>"
)


def patch_consent_and_assets(html: str) -> str:
    html = OLD_GA.sub("<!-- GA4 gated by consent.js (denied until Accept) -->", html)
    html = html.replace(
        "<!-- GA4 gated by /assets/consent.js (denied until Accept) -->",
        "<!-- GA4 gated by consent.js (denied until Accept) -->",
    )
    html = html.replace("/assets/style.css?v=3", "/assets/style.css?v=4")
    html = re.sub(r'<script src="/assets/consent\.js[^"]*" defer></script>\s*', "", html)
    html = re.sub(
        r'<script src="/assets/site\.js[^"]*" defer></script>',
        '<script src="/assets/consent.js?v=1" defer></script>'
        '<script src="/assets/site.js?v=4" defer></script>',
        html,
        count=1,
    )
    return html


def ensure_takedown(html: str) -> str:
    if "Corrections and takedown requests" in html:
        return html
    if '<section class="signup"' in html:
        return html.replace('<section class="signup"', TAKEDOWN_HTML + '<section class="signup"', 1)
    if '<footer class="site">' in html:
        return html.replace('<footer class="site">', TAKEDOWN_HTML + '<footer class="site">', 1)
    return html


def fix_height_checker_page(html: str) -> str:
    html = html.replace(
        "<title>Ride Height Checker: Coasters Your Child Can Ride | Coaster Map</title>",
        "<title>Ride Height Checker: Published Height Rule Match | Coaster Map</title>",
    )
    html = html.replace(
        'content="Ride Height Checker: Coasters Your Child Can Ride | Coaster Map"',
        'content="Ride Height Checker: Published Height Rule Match | Coaster Map"',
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
    html = html.replace(
        "<h1>Ride height checker: which coasters can my child ride?</h1>",
        "<h1>Ride height checker: match a published park height rule</h1>",
    )
    html = re.sub(
        r'<p class="answer">Enter your child\'s height and pick a park\. We\'ll list every coaster they are tall enough for, the ones they can ride with a companion, and the ones to save for next year\.',
        '<p class="answer">Enter a height and pick a park. We report only whether that height matches each coaster\'s published park height rule (ride-alone, companion range, or maximum). This is not permission, eligibility, or safety advice.',
        html,
    )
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
    html = html.replace(
        "so a rider exactly at the line is shown as able to ride in either unit.",
        "so a height exactly at the published line is shown as matching the rule in either unit.",
    )
    return html


def patch_privacy(html: str) -> str:
    html = html.replace("Last updated 16 Nov 2026.", "Last updated 1 Jan 2027.")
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
        "trivia game may store a best streak in local storage on your device. Equal Accept and "
        "Reject controls appear in the consent banner; Cookie settings in the footer withdraws "
        "consent. Global Privacy Control is treated as Reject.</p>",
        html,
        count=1,
        flags=re.S,
    )
    return html


def patch_disclaimer(html: str) -> str:
    old = (
        'Nothing on this site is safety, medical or professional advice. Descriptions of intensity, '
        '"who it suits" and seat suggestions are general opinions to help planning.'
    )
    new = (
        "Nothing on this site is safety, medical or professional advice. The height checker reports "
        "only whether an entered height matches a published park height rule; it is not permission, "
        "eligibility, or safety to ride. Descriptions of intensity, “who it suits” and seat "
        "suggestions are general opinions to help planning."
    )
    return html.replace(old, new)


def process_file(path: Path) -> bool:
    raw = path.read_text(encoding="utf-8")
    html = raw
    rel = path.relative_to(ROOT).as_posix()

    html = patch_consent_and_assets(html)

    if rel == "height-checker/index.html":
        html = fix_height_checker_page(html)
    elif rel == "privacy/index.html":
        html = patch_privacy(html)
    elif rel == "disclaimer/index.html":
        html = patch_disclaimer(html)

    if rel.endswith(".html"):
        html = ensure_takedown(html)

    if html != raw:
        path.write_text(html, encoding="utf-8")
        return True
    return False


def main():
    changed = 0
    for path in sorted(ROOT.rglob("*.html")):
        s = path.as_posix()
        if "/.git/" in s or "/node_modules/" in s or "/_legal_hold/" in s:
            continue
        if process_file(path):
            changed += 1
    print(f"updated {changed} files")


if __name__ == "__main__":
    main()

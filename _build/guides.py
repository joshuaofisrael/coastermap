# Evergreen guide pages built only from verified site data. Exec'd inside build.py's namespace.
GUIDES = []  # (path, title, blurb, group)
REGION_PARKS = {}
REGION = {"US": "North America", "CA": "North America", "DE": "Europe", "GB": "Europe", "ES": "Europe", "NL": "Europe", "SE": "Europe", "JP": "Asia", "CN": "Asia", "HK": "Asia", "FR": "Europe", "PL": "Europe", "IT": "Europe", "BE": "Europe", "AE": "Middle East", "SG": "Asia", "AU": "Oceania", "MX": "North America", "DK": "Europe", "FI": "Europe", "SA": "Middle East", "NO": "Europe", "BR": "South America", "KR": "Asia", "TW": "Asia", "CL": "South America", "IE": "Europe", "CO": "South America", "CR": "North America", "TR": "Asia", "IN": "Asia", "PH": "Asia", "ID": "Asia", "AT": "Europe", "CH": "Europe", "NZ": "Oceania", "ZA": "Africa", "AR": "South America", "TH": "Asia", "VN": "Asia", "QA": "Middle East", "IL": "Middle East", "HR": "Europe", "AM": "Asia", "RU": "Europe"}
def pk(c): return park_of(c)
def mtr(v): return f"{round(v * 0.3048):,} m"
def kmh(v): return f"{round(v * 1.609)} km/h"
def ftm(v): return f"{ft(v)} ({mtr(v)})" if v else "n/a"
def mphk(v): return f"{mph(v)} ({kmh(v)})" if v else "n/a"
def byline(d=None): return f'<p class="byline">By the {BRAND} editorial team · Last verified {d or CHECKED} · <a href="/methodology/">How we verify</a></p>'
def clink(c, park=True): return f'<a href="{coaster_path(c)}">{E(c["name"])}</a>' + (f' <span class="muted">({E(pk(c)["name"])})</span>' if park else "")
def hreq(c): return hs(c["hr"]) if c["hr"] else "not verified"
def article_ld(path, title, desc, published=None, modified=None):
    pub = published or TODAY; mod = modified or pub
    return {"@context": "https://schema.org", "@type": "Article", "headline": title.split(" | ")[0], "description": desc, "url": url(path),
            "datePublished": pub, "dateModified": mod,
            "author": {"@type": "Organization", "name": f"{BRAND} editorial team", "url": url("/about/")}, "publisher": {"@type": "Organization", "name": BRAND, "url": BASE_URL, "logo": {"@type": "ImageObject", "url": url("/logo.png")}}}
def itemlist_ld(name, cs):
    return {"@context": "https://schema.org", "@type": "ItemList", "name": name, "numberOfItems": len(cs),
            "itemListElement": [{"@type": "ListItem", "position": i + 1, "url": url(coaster_path(c)), "name": c["name"]} for i, c in enumerate(cs)]}
def guide(path, title, desc, h1, body_html, faqs, group, blurb, cs_for_list=None, related=(), modified=None, published=None, verified=None):
    if len(title) > 70: raise SystemExit("title too long: " + title)
    mod = modified or TODAY; pub = published or TODAY
    rel_items = []
    for item in related:
        u, t = item[0], item[1]
        lab = item[2] if len(item) > 2 else None
        rel_items.append((u, t, lab) if lab else (u, t))
    body = (f'<article class="guide"><h1>{E(h1)}</h1>{byline(verified)}{body_html}{faq_html(faqs)}'
            + (related_reads(rel_items, heading="Related guides", hid="rel-h") if rel_items else "")
            + f'<section class="sources"><h2>How this guide is built</h2><p>Everything on this page is generated from the facts on Coaster Map: height requirements from each park\'s official page and ride statistics from the <a href="https://rcdb.com/" rel="nofollow noopener" target="_blank">Roller Coaster DataBase</a>, last verified {verified or CHECKED}. It covers the {len(PARKS)} parks we document, not every coaster in the world. Each coaster page links its sources. See <a href="/methodology/">sources and methods</a>.</p></section></article>')
    ld = [article_ld(path, title, desc, published=pub, modified=mod), faq_ld(faqs)] + ([itemlist_ld(h1, cs_for_list)] if cs_for_list else [])
    write(path, page(path, title, desc, body, ld, [("/", "Home"), ("/guides/", "Guides"), (path, h1)], modified=mod))
    GUIDES.append((path, h1, blurb, group))

# ---------- height guides ----------
HEIGHTS = (36, 42, 48, 54)
GUIDE_HEIGHTS = (36, 40, 42, 44, 46, 48, 54)  # 44 in added 19 Nov 2026; 46 in added 21 Nov 2026. HEIGHTS (park bands) unchanged
def _alone_at(H):
    return [c for c in ALL if c["hr"] and hin(c["hr"]) <= H + 1e-9 and not (c["hr"].get("max") and hin(c["hr"], "max") < H)]
def height_guides():
    for H in GUIDE_HEIGHTS:
        path = f"/guides/roller-coasters-for-{H}-inch-kids/"
        alone = _alone_at(H)
        comp = [c for c in ALL if c["hr"] and c["hr"].get("acc_min") and hin(c["hr"], "acc_min") <= H + 1e-9 < hin(c["hr"]) + 1e-9 and hin(c["hr"]) > H + 1e-9]
        soon = sorted([c for c in ALL if c["hr"] and H + 1e-9 < hin(c["hr"]) <= H + 2 + 1e-9 and c not in comp], key=lambda c: hin(c["hr"]))
        byp = {}
        for c in alone: byp.setdefault(c["park"], []).append(c)
        park_rows = sorted(((p, byp[p["slug"]]) for p in PARKS if p["slug"] in byp), key=lambda x: (-len(x[1]), x[0]["name"]))
        top_tbl = "".join(f'<tr><th scope="row"><a href="/parks/{p["slug"]}/">{E(p["name"])}</a></th><td>{len(cs)}</td></tr>' for p, cs in park_rows[:20])
        sec = ""
        for p, cs in ((p, sorted(cs, key=lambda c: -(c["height"] or 0))) for p, cs in park_rows):
            sec += f'<h3><a href="/parks/{p["slug"]}/">{E(p["name"])}</a> ({len(cs)})</h3><ul>' + "".join(f'<li>{clink(c, False)}: minimum {hshort(c["hr"])}' + (f' (maximum {hshort(c["hr"], "max")})' if c["hr"].get("max") else "") + '</li>' for c in cs) + "</ul>"
        compl = "".join(f'<li>{clink(c)}: {rngs(c["hr"])} with a companion, {hs(c["hr"])} alone</li>' for c in sorted(comp, key=lambda c: (pk(c)["name"], c["name"])))
        soonl = "".join(f'<li>{clink(c)}: {hs(c["hr"])}</li>' for c in soon[:30])
        biggest = max(alone, key=lambda c: c["height"] or 0, default=None)
        fastest = max(alone, key=lambda c: c["speed"] or 0, default=None)
        parks_n = len(byp)
        cmH = round(H * 2.54)
        nrule = sum(1 for c in ALL if c["hr"])
        # Compare steps that matter next to this height
        compare_hs = sorted(x for x in GUIDE_HEIGHTS if abs(x - H) <= 6)
        cmp_rows = ""
        prev = None
        for x in compare_hs:
            n = len(_alone_at(x))
            gained = "" if prev is None else f"+{n - prev} from {compare_hs[compare_hs.index(x) - 1]} in"
            cmp_rows += f'<tr><th scope="row">{x} in ({round(x * 2.54)} cm)</th><td>{n}</td><td>{E(gained) if gained else "this page" if x == H else ""}</td></tr>'
            prev = n
        intro = f'''<p class="answer">A child who is <strong>{H} inches ({cmH} cm)</strong> tall meets the ride-alone height on <strong>{len(alone)} of the {nrule} coasters</strong> with a verified height rule on Coaster Map, across {parks_n} parks. A further {len(comp)} can be ridden with a companion. The lists below are grouped by park.</p>
<p>Height rules are set by each park and the ride's manufacturer, based on how the restraint fits and the forces on the ride, not on age or bravery. A child exactly at the posted minimum can ride; a child even slightly under it will be turned away at the measuring post, so it is worth measuring at home in the shoes they will wear. Parks outside North America publish their rules in centimetres. We compare against the official centimetre figure, which is why a ride listed at 107 cm does not appear on the 42-inch list (42 inches is 106.7 cm).</p>'''
        if biggest: intro += f'<p>At {H} inches the tallest coaster on the list is {clink(biggest)} at {ftm(biggest["height"])}' + (f', and the fastest is {clink(fastest)} at {mphk(fastest["speed"])}.' if fastest and fastest is not biggest else '.') + '</p>'
        exact_in = [c for c in alone if c["hr"] and not metric(c["hr"]) and c["hr"]["min"] == H]
        if H == 44:
            disney44 = [c for c in exact_in if "Disney" in pk(c)["group"] or pk(c)["slug"] in ("magic-kingdom", "disneys-animal-kingdom", "epcot", "disneys-hollywood-studios", "disneyland", "disney-california-adventure", "hong-kong-disneyland", "tokyo-disneyland", "tokyo-disneysea", "disneyland-paris", "walt-disney-studios-park")]
            intro += ('<p>Forty-four inches is a common official ride-alone line in its own right, not just a midpoint between the 42 and 48 inch guides. '
                      f'On Coaster Map, {len(exact_in)} coasters publish an exact 44 in minimum'
                      + (f', including {andlist(clink(c) for c in disney44[:4])}' if disney44 else "")
                      + '. A 42-inch rider is still short of those posts; a 44-inch rider clears them.</p>')
        if H == 46:
            wood = sorted([c for c in exact_in if c["name"] == "Woodstock Express"], key=lambda c: pk(c)["name"])
            wdates = sorted({c["checked"] for c in wood})
            wwhen = wdates[0] if len(wdates) == 1 else "the date on each coaster page"
            sting = next((c for c in exact_in if c["name"] == "Texas Stingray"), None)
            cedar = next((c for c in ALL if c["park"] == "cedar-point" and c["name"] == "Woodstock Express" and c["hr"]), None)
            cleared = sorted([c for c in alone if metric(c["hr"]) and hin(c["hr"]) > 44 + 1e-9], key=lambda c: (c["hr"]["min"], pk(c)["name"], c["name"]))
            short117 = sorted([c for c in ALL if c["hr"] and metric(c["hr"]) and c["hr"]["min"] == 117], key=lambda c: (pk(c)["name"], c["name"]))
            banded = [c for c in exact_in if c["hr"].get("acc_min") is not None]
            floors = {}
            for c in banded: floors.setdefault(c["hr"]["acc_min"], []).append(c)
            floor_bits = andlist(f'{len(floors[k])} with a floor of {k} in' for k in sorted(floors))
            sting_bits = []
            if sting and sting["height"]: sting_bits.append(f'{ftm(sting["height"])} tall')
            if sting and sting["speed"]: sting_bits.append(mphk(sting["speed"]))
            intro += ('<p>Forty-six inches is a posted ride-alone line, not a rounded guess between the '
                      '<a href="/guides/roller-coasters-for-44-inch-kids/">44-inch guide</a> and the '
                      '<a href="/guides/roller-coasters-for-48-inch-kids/">48-inch guide</a>. '
                      f'On Coaster Map, {len(exact_in)} coasters publish an exact 46 in minimum. '
                      + (f'They include {andlist(clink(c) for c in wood)}, from the parks\' official ride pages, checked {wwhen}. ' if wood else "")
                      + (f'The tallest of that exact-46 set with a listed height is {clink(sting, False)} at {E(pk(sting)["name"])}'
                         + (f', {", ".join(sting_bits)} on RCDB' if sting_bits else "")
                         + f'. Its 46 in minimum is from the SeaWorld San Antonio rides page, checked {sting["checked"]}. ' if sting else "")
                      + (f'The same name is not the same rule: {clink(cedar)} is posted at {hshort(cedar["hr"])} (checked {cedar["checked"]}), so it is not on this list. ' if cedar and hin(cedar["hr"]) > 46 else "")
                      + '</p>')
            intro += (f'<p>The heading rounds 46 inches to {cmH} cm. Forty-six times 2.54 is 116.84 cm, so a child who is exactly 46.0 inches is about 116.8 cm. '
                      f'That child clears a park line of 112 cm or 115 cm. '
                      + (f'{andlist(clink(c) for c in cleared)} {"is" if len(cleared) == 1 else "are"} on this list for that reason. ' if cleared else "")
                      + (f'The same child does not clear a line posted as 117 cm, so {andlist(clink(c) for c in short117)} {"stays" if len(short117) == 1 else "stay"} just out of reach. ' if short117 else "")
                      + f'The <a href="/height-checker/">height checker</a> compares each park\'s own unit, which matters if your child is between 46 and 48 inches. '
                      + (f'{len(banded)} of the exact 46 in coasters also publish a companion range below that line ({floor_bits}). At 46 in the companion is no longer required. Under it, the child still needs one. See <a href="/guides/roller-coasters-kids-can-ride-with-an-adult/">coasters kids can ride with an adult</a>.</p>' if banded else '</p>'))
        near = sorted((x for x in GUIDE_HEIGHTS if x != H), key=lambda x: (abs(x - H), x)) if H == 46 else [x for x in GUIDE_HEIGHTS if x != H]
        mid_rel = related_reads([
            (f"/guides/roller-coasters-for-{x}-inch-kids/", f"Coasters for {x}-inch kids", f'{x}"')
            for x in near
        ][:2] + [
            ("/height-checker/", "Ride height checker", "Check"),
            ("/guides/roller-coasters-kids-can-ride-with-an-adult/", "Ride with a companion", "With"),
        ], heading="Compare nearby heights", hid=f"mid-{H}-h")
        body = intro + check_another_box(current=H) + mid_rel
        body += (f'<section aria-labelledby="cmp-h"><h2 id="cmp-h">How the list grows from nearby heights</h2>'
                 f'<p>Ride-alone counts on Coaster Map at heights around {H} inches (official centimetre rules converted for comparison):</p>'
                 f'<div class="tablewrap"><table class="list"><thead><tr><th scope="col">Rider height</th><th scope="col">Ride-alone coasters</th><th scope="col">Change</th></tr></thead><tbody>{cmp_rows}</tbody></table></div></section>')
        if H == 44:
            n46 = len(_alone_at(46)); n48 = len(_alone_at(48))
            body += (f'<section aria-labelledby="next-h"><h2 id="next-h">What changes at 46 and 48 inches</h2>'
                     f'<p>Growing two more inches to 46 in unlocks {n46 - len(alone)} further ride-alone coasters on our list (family woodies and mid-size steel rides such as several Woodstock Express clones and Texas Stingray). '
                     f'That set is written out, park by park, on the <a href="/guides/roller-coasters-for-46-inch-kids/">46-inch guide</a>. '
                     f'Reaching the common 48 in (122 cm) line is the bigger jump: {n48 - len(alone)} more ride-alone coasters than at 44 in, because many thrill coasters set their alone minimum at 48 in or 122 cm. '
                     f'See the <a href="/guides/roller-coasters-for-48-inch-kids/">48-inch guide</a> for that full park-by-park list, or use the <a href="/height-checker/">height checker</a> for an exact height.</p></section>')
        if H == 46:
            n44 = len(_alone_at(44)); n48 = len(_alone_at(48))
            body += (f'<section aria-labelledby="next-h"><h2 id="next-h">What changes from 44 inches, and what waits for 48</h2>'
                     f'<p>The step from the <a href="/guides/roller-coasters-for-44-inch-kids/">44-inch guide</a> to this one adds {len(alone) - n44} ride-alone coasters. '
                     f'The step from here to 48 in (122 cm) adds {n48 - len(alone)}, because a large share of thrill coasters are posted at 48 in or at 120 or 122 cm. '
                     f'A 46-inch child is tall enough for the exact 46 in wood and family rides above, and still short of that 48 in group. '
                     f'The <a href="/guides/roller-coasters-for-48-inch-kids/">48-inch guide</a> lists them. For a height that is not one of these steps, use the <a href="/height-checker/">height checker</a>.</p></section>')
        if top_tbl:
            body += f'<section aria-labelledby="park-h"><h2 id="park-h">Parks with the most ride-alone options at {H} inches</h2><div class="tablewrap"><table class="list"><thead><tr><th scope="col">Park</th><th scope="col">Ride-alone coasters</th></tr></thead><tbody>{top_tbl}</tbody></table></div></section>'
        body += f'<section aria-labelledby="alone-h"><h2 id="alone-h">Coasters a {H}-inch rider can ride alone</h2>{sec or "<p>None of the coasters we cover allow riders this short to ride alone.</p>"}</section>'
        if compl: body += f'<section aria-labelledby="comp-h"><h2 id="comp-h">Coasters a {H}-inch rider can ride with a companion</h2><p>These rides let shorter children ride if an older companion rides with them. The companion\'s minimum age differs by park and is given on each coaster page.</p><ul>{compl}</ul></section>'
        if soonl: body += f'<section aria-labelledby="soon-h"><h2 id="soon-h">Just out of reach: up to 2 inches more</h2><p>Coasters whose ride-alone minimum is just above {H} inches (up to {H + 2} in, about {round((H + 2) * 2.54)} cm):</p><ul>{soonl}</ul></section>'
        body += f'<p>For a personal list by exact height, park and unit, use the <a href="/height-checker/">ride height checker</a>, or download the <a href="{HEIGHTS_CSV}">official heights CSV</a>.</p>'
        if H == 42:
            body += '<p>If your group has more than one height, or you are choosing between parks such as Universal and Disney for a 42-inch child, use the <a href="/tools/family-park-planner/">family park planner</a>.</p>'
        faqs = [(f"How many roller coasters can a {H}-inch child ride?", f"On Coaster Map, a {H}-inch ({cmH} cm) rider meets the ride-alone minimum on {len(alone)} coasters and can ride {len(comp)} more with a companion, based on official park rules last verified {CHECKED}."),
                ("Do kids get measured with shoes on?", "Yes, parks measure guests as they arrive at the ride, normally in the shoes they are wearing. Thick soles or hairstyles that add height may be checked, and staff have the final say."),
                ("Can a child ride if they are just under the height?", "No. The posted minimum is a safety limit tied to how the restraint fits, so ride staff do not make exceptions. Some family coasters offer a lower limit when riding with a companion; those are listed separately above.")]
        if H == 44:
            faqs.append(("Is 44 inches different from 42 or 48 inches for roller coasters?", f"Yes. A 44-inch rider clears {len(alone) - len(_alone_at(42))} more ride-alone coasters on Coaster Map than at 42 inches, including rides whose official minimum is exactly 44 in, but is still short of the {len(_alone_at(48)) - len(alone)} further coasters that open at the common 48 in line."))
        if H == 46:
            faqs.append(("Is 46 inches a real roller coaster height, or just between 44 and 48?", f"It is a real posted minimum. {len(exact_in)} coasters on Coaster Map set the ride-alone line at exactly 46 inches. A 46-inch rider can ride {len(alone) - len(_alone_at(44))} more coasters alone than at 44 inches, and is still short of the {len(_alone_at(48)) - len(alone)} further coasters that open at 48 inches or the matching centimetre line."))
            faqs.append(("Does 46 inches equal 117 cm at the measuring post?", "The series label rounds 46 times 2.54 (116.84 cm) to 117 cm. A child who is exactly 46.0 inches is about 116.8 cm, so a park that posts 117 cm can still turn them away. The lists follow each park's own figure."))
        if biggest: faqs.append((f"What is the biggest coaster a {H}-inch child can ride?", f"By height, {biggest['name']} at {pk(biggest)['name']}, which is {ft(biggest['height'])} tall (RCDB) with a ride-alone minimum of {hshort(biggest['hr'])}."))
        title = f"Roller Coasters a {H}-Inch ({cmH} cm) Child Can Ride | {BRAND}"
        desc = f"Every coaster a {H}-inch ({cmH} cm) child can ride alone or with a companion at {parks_n} theme parks, from official height rules."
        if H == 46:
            rel = [(f"/guides/roller-coasters-for-{x}-inch-kids/", f"Coasters for {x}-inch kids", f'{x}"') for x in near[2:4]]
            rel += [("/guides/best-first-roller-coasters/", "Best first roller coasters", "1st"),
                    ("/guides/roller-coaster-height-requirements-explained/", "Height requirements explained", "How")]
        else:
            rel = [(f"/guides/roller-coasters-for-{x}-inch-kids/", f"Coasters for {x}-inch kids", f'{x}"') for x in near][:3]
            rel += [("/guides/roller-coasters-kids-can-ride-with-an-adult/", "Coasters kids can ride with an adult", "With"),
                    ("/height-checker/", "Ride height checker", "Check"),
                    ("/guides/best-first-roller-coasters/", "Best first roller coasters", "1st")]
        pub = "2026-11-21" if H == 46 else (BATCH if H == 44 else TODAY)
        # Nearby comparison tables change where 46 in falls inside the window. A new series link alone does not move lastmod.
        mod = "2026-12-23" if H == 42 else ("2026-11-21" if H in (40, 44, 46, 48) else BATCH)
        guide(path, title, desc, f"Roller coasters a {H}-inch ({cmH} cm) child can ride", body, faqs, "By height", f"What a {H}-inch ({cmH} cm) rider can ride, park by park.", alone[:100] if len(alone) <= 100 else None, rel, modified=mod, published=pub)

# ---------- record rankings ----------
RANK = [
 ("tallest", "height", "Tallest", "height", lambda c: ftm(c["height"]), "Height is the coaster's highest point above the ground, as listed on RCDB. A coaster with a drop into a trench or tunnel can have a longer drop than its height.", "tall"),
 ("fastest", "speed", "Fastest", "top speed", lambda c: mphk(c["speed"]), "Top speed is the maximum speed listed on RCDB, usually reached at the bottom of the first drop or the end of a launch.", "fast"),
 ("longest", "length", "Longest", "track length", lambda c: ftm(c["length"]), "Track length is the length of the circuit listed on RCDB. Long coasters are not always the longest rides; launches, brakes and lift speeds change the ride time.", "long"),
 ("most-inversions", "inversions", "Most inversions on", "inversions", lambda c: str(c["inversions"]), "An inversion is any point where riders turn upside down, such as a loop, corkscrew, cobra roll or zero-g roll. The count is from RCDB.", "inv"),
 ("steepest", "angle", "Steepest", "drop angle", lambda c: f'{c["angle"]}°', "Drop angle is the steepest angle of descent listed on RCDB. Anything over 90 degrees is a beyond-vertical drop that curls back under the hill.", "steep"),
]
def ranking_guides():
    for slug, key, word, label, fmt, expl, _ in RANK:
        cs = sorted([c for c in ALL if c[key]], key=lambda c: (-c[key], c["name"]))
        top = cs[:25]
        path = f"/guides/{slug}-roller-coasters/" if slug != "most-inversions" else "/guides/roller-coasters-with-the-most-inversions/"
        rows = "".join(f'<tr><td>{i + 1}</td><th scope="row"><a href="{coaster_path(c)}">{E(c["name"])}</a></th><td>{E(pk(c)["name"])}</td><td>{E(fmt(c))}</td><td>{E(hreq(c))}</td></tr>' for i, c in enumerate(top))
        reg = ""
        for r in ("North America", "South America", "Europe", "Asia", "Middle East", "Africa", "Oceania"):
            rc = [c for c in cs if REGION.get(pk(c)["country"]) == r]
            if rc: reg += f'<li>{r}: {clink(rc[0])}, {E(fmt(rc[0]))}</li>'
        lead = top[0]
        H1 = f"{word} roller coasters" if slug != "most-inversions" else "Roller coasters with the most inversions"
        body = f'''<p class="answer">The {"coaster with the most inversions" if slug == "most-inversions" else word.lower() + " roller coaster"} on Coaster Map is <strong>{clink(lead)}</strong> at <strong>{E(fmt(lead))}</strong>. Below are the top {len(top)} of the {len(cs)} coasters we cover that have a {label} figure on RCDB, with each ride's height requirement so you can see who can ride.</p>
<p>{expl} Records change slowly, but they do change when a park opens a new ride or a record holder closes, so check the date at the top of this guide.</p>
<section aria-labelledby="top-h"><h2 id="top-h">Top {len(top)} by {label}</h2><div class="tablewrap"><table class="list"><thead><tr><th scope="col">Rank</th><th scope="col">Coaster</th><th scope="col">Park</th><th scope="col">{E(label.capitalize())}</th><th scope="col">Height requirement</th></tr></thead><tbody>{rows}</tbody></table></div></section>
<section aria-labelledby="reg-h"><h2 id="reg-h">Leader by region</h2><ul>{reg}</ul></section>'''
        tall_kid = min((c for c in top if c["hr"]), key=lambda c: hin(c["hr"]), default=None)
        faqs = [(f"What is the {word.lower()} roller coaster on Coaster Map?" if slug != "most-inversions" else "Which roller coaster has the most inversions on Coaster Map?", f"{lead['name']} at {pk(lead)['name']}, with a {label} of {fmt(lead)} according to RCDB, last verified {CHECKED}.")]
        if tall_kid: faqs.append((f"Which of these coasters has the lowest height requirement?", f"Of the top {len(top)}, {tall_kid['name']} at {pk(tall_kid)['name']} has the lowest ride-alone minimum, {hs(tall_kid['hr'])}."))
        faqs.append(("Is this every coaster in the world?", f"No. It ranks the {len(cs)} coasters with a {label} figure at the {len(PARKS)} parks Coaster Map covers. RCDB lists records for every coaster worldwide."))
        TT = H1.replace("roller coasters", "Roller Coasters").replace("with the most inversions", "With the Most Inversions")
        title = f"{TT}: Top {len(top)} Ranked | {BRAND}" if len(f"{TT}: Top {len(top)} Ranked | {BRAND}") <= 70 else f"{TT} | {BRAND}"
        desc = f"The {len(top)} {H1.lower()} at {len(PARKS)} major theme parks, ranked by {label} from RCDB, with height requirements for each."
        rel = [(f"/guides/{s}-roller-coasters/" if s != "most-inversions" else "/guides/roller-coasters-with-the-most-inversions/", (f"{w} roller coasters" if s != "most-inversions" else "Most inversions")) for s, _, w, *_ in RANK if s != slug] + [("/guides/most-intense-roller-coasters/", "Most intense roller coasters")]
        guide(path, title, desc, H1, body, faqs, "Records", f"Top {len(top)} by {label}.", top, rel)

def intense_guide():
    cs = sorted([c for c in ALL if c["gforce"]], key=lambda c: (-c["gforce"], -(c["speed"] or 0)))[:25]
    ext = [c for c in ALL if c["scale"] == "Extreme"]
    rows = "".join(f'<tr><td>{i + 1}</td><th scope="row"><a href="{coaster_path(c)}">{E(c["name"])}</a></th><td>{E(pk(c)["name"])}</td><td>{c["gforce"]} g</td><td>{E(mphk(c["speed"]))}</td><td>{c["inversions"] if c["inversions"] is not None else "n/a"}</td><td>{E(hreq(c))}</td></tr>' for i, c in enumerate(cs))
    steep = sorted([c for c in ALL if c["angle"] and c["angle"] > 90], key=lambda c: -c["angle"])
    body = f'''<p class="answer">"Scary" means different things to different riders, so this guide uses measurable signs of intensity. By the peak g-force RCDB lists, the most intense coaster on Coaster Map is <strong>{clink(cs[0])}</strong> at <strong>{cs[0]["gforce"]} g</strong>. RCDB classes {len(ext)} of the {len(ALL)} coasters we cover as "extreme".</p>
<p>G-force measures how hard the ride pushes you into your seat; 1 g is what you feel standing still. Sustained forces of 4 g or more are what make some riders grey out briefly in the bottom of a loop. Other things that make a ride feel intense are not captured by one number: a beyond-vertical drop, long stretches of airtime that lift you out of the seat, riding in the dark, or having your legs dangle with nothing underneath. Many of the most frightening rides for first-timers are not the fastest; anticipation, height and the unknown do most of the work.</p>
<section aria-labelledby="g-h"><h2 id="g-h">Highest g-forces</h2><div class="tablewrap"><table class="list"><thead><tr><th scope="col">Rank</th><th scope="col">Coaster</th><th scope="col">Park</th><th scope="col">Peak g-force</th><th scope="col">Top speed</th><th scope="col">Inversions</th><th scope="col">Height requirement</th></tr></thead><tbody>{rows}</tbody></table></div><p class="note">Only coasters with a g-force figure on RCDB are ranked.</p></section>'''
    if steep: body += '<section aria-labelledby="st-h"><h2 id="st-h">Beyond-vertical drops</h2><p>These coasters drop at more than 90 degrees, so the track curls back under the top of the hill:</p><ul>' + "".join(f'<li>{clink(c)}: {c["angle"]}°</li>' for c in steep) + "</ul></section>"
    body += '<section aria-labelledby="tip-h"><h2 id="tip-h">How to work up to the big ones</h2><p>Most riders build up in steps: a family coaster with no inversions, then a coaster with one or two smooth inversions, then a hypercoaster with airtime, then launches and the highest g-forces. Riding in the middle of the train softens both the drop and the airtime; the back row is the most intense on most drops and the front gives the best view. Our <a href="/guides/best-first-roller-coasters/">first coasters guide</a> lists gentle starting points at every park.</p></section>'
    faqs = [("What is the most intense roller coaster on Coaster Map?", f"By RCDB's listed peak g-force, {cs[0]['name']} at {pk(cs[0])['name']}, at {cs[0]['gforce']} g."),
            ("What makes a roller coaster scary?", "Height, steep or beyond-vertical drops, strong g-forces, airtime that lifts you from the seat, darkness and open-feeling seats such as wing, floorless and inverted coasters. Speed alone matters less than most people expect."),
            ("Where is the most intense seat?", "On most coasters the back row feels the strongest over the first drop and airtime hills, because the train pulls the rear cars over the crest at speed. The front row gives the clearest view. The middle is the gentlest.")]
    guide("/guides/most-intense-roller-coasters/", f"Most Intense Roller Coasters by G-Force | {BRAND}", f"The most intense roller coasters at {len(PARKS)} major theme parks, ranked by peak g-force from RCDB, with beyond-vertical drops and height rules.", "Most intense roller coasters", body, faqs, "Records", "Ranked by peak g-force, plus beyond-vertical drops.", cs, [("/guides/tallest-roller-coasters/", "Tallest roller coasters"), ("/guides/fastest-roller-coasters/", "Fastest roller coasters"), ("/guides/steepest-roller-coasters/", "Steepest roller coasters"), ("/guides/best-first-roller-coasters/", "Best first roller coasters")])

def first_timer_guide():
    sec = ""; picks_all = []; no_pick = []; fallback = []
    for p in PARKS:
        cands = [c for c in p["coasters"] if c["hr"] and c["inversions"] == 0 and c["scale"] in ("Kiddie", "Family")]
        cands.sort(key=lambda c: (hin(c["hr"]), c["speed"] or 0))
        picks = cands[:2]
        kind = "family"
        if not picks:
            cands = [c for c in p["coasters"] if c["hr"] and c["inversions"] == 0]
            cands.sort(key=lambda c: (c["speed"] or 99, hin(c["hr"])))
            picks = cands[:1]
            kind = "fallback"
        if picks:
            picks_all += picks
            if kind == "fallback": fallback.append((p, picks[0]))
            sec += f'<h3><a href="/parks/{p["slug"]}/">{E(p["name"])}</a></h3><ul>' + "".join(f'<li>{clink(c, False)}: {hshort(c["hr"])} minimum, ' + (f'{mphk(c["speed"])}, ' if c["speed"] else "") + 'no inversions</li>' for c in picks) + "</ul>"
        else:
            no_pick.append(p)
    def n_at(H):
        return sum(1 for c in picks_all if c["hr"] and hin(c["hr"]) <= H + 1e-9 and not (c["hr"].get("max") and hin(c["hr"], "max") < H))
    band_rows = "".join(f'<tr><th scope="row"><a href="/guides/roller-coasters-for-{H}-inch-kids/">{H} in ({round(H * 2.54)} cm)</a></th><td>{n_at(H)} of {len(picks_all)}</td></tr>' for H in (36, 42, 44, 46, 48))
    steep = sorted(fallback, key=lambda t: (-hin(t[1]["hr"]), t[0]["name"]))[:3]
    steep_txt = andlist(f'{clink(c)} at {hshort(c["hr"])} ({E(c["scale"] or "unclassed")} on RCDB)' for _, c in steep) if steep else ""
    missing = andlist(f'<a href="/parks/{p["slug"]}/">{E(p["name"])}</a>' for p in no_pick) if no_pick else ""
    mid = related_reads([
        ("/guides/roller-coasters-for-46-inch-kids/", "Coasters for 46-inch kids", "46\""),
        ("/guides/roller-coasters-for-42-inch-kids/", "Coasters for 42-inch kids", "42\""),
        ("/guides/how-to-not-be-scared-of-roller-coasters/", "How to not be scared", "Nerves"),
        ("/height-checker/", "Ride height checker", "Check"),
    ], heading="Compare a height or a next step", hid="mid-first-h")
    body = f'''<p class="answer">The best first roller coaster is a family coaster with <strong>no inversions, a low height requirement and a modest top speed</strong>. Below we pick up to two at each park, chosen only from stored facts: no inversions on RCDB, RCDB's kiddie or family class where one exists, then the lowest official height requirement. The list was rebuilt on 21 Nov 2026 from those stored facts. It names {len(picks_all)} rides at {len(PARKS) - len(no_pick)} of the {len(PARKS)} parks. {n_at(46)} of the picks can be ridden alone at 46 inches (117 cm).</p>
<p>Each coaster page still shows the date its own height rule was read from the park. Rebuilding this list did not re-fetch every park page. Heights that were re-checked on a later day, such as SeaWorld San Antonio on 17 Nov 2026 and Knott's Berry Farm on 20 Nov 2026, already carry that date on the ride page.</p>
<h2>What makes a good first coaster</h2><p>First-time and nervous riders usually do best on rides that build confidence: a short lift, gentle curves and small drops, a lap bar rather than an over-the-shoulder restraint, and no inversions. Mine train and family coasters are designed for exactly this. Watching the ride from the queue for a few cycles helps, as does picking a ride with a short queue so the wait does not build anticipation. The <a href="/guides/what-is-a-family-roller-coaster/">family roller coaster</a> explainer says what that class means, and <a href="/guides/how-to-not-be-scared-of-roller-coasters/">how to not be scared of roller coasters</a> is the longer version of the tips below.</p>
<h2>Tips for nervous riders</h2><ul><li>Sit in the middle of the train, where drops and airtime feel softest. The <a href="/guides/best-seat-on-a-roller-coaster/">best seat guide</a> explains why.</li><li>Keep your head back against the headrest and hold the lap bar or grab handles, and breathe out on the drops.</li><li>Ride during the day; dark sections and night rides feel faster.</li><li>Step up gradually: a family coaster, then one with a single smooth inversion, then bigger rides.</li><li>If you change your mind in the queue, tell a team member; many coasters have an exit before the boarding platform.</li></ul>
{check_another_box()}
{mid}
<section aria-labelledby="fit-h"><h2 id="fit-h">How many of these picks a child can ride alone</h2><p>Counts below are this starter list only, not every coaster on Coaster Map. A ride is counted when its official ride-alone minimum is at or under the height, and any maximum is not under it. The full lists, including thrill coasters, are the height guides.</p>
<div class="tablewrap"><table class="list"><thead><tr><th scope="col">Rider height</th><th scope="col">Starter picks they can ride alone</th></tr></thead><tbody>{band_rows}</tbody></table></div>
<p>The step from 46 to 48 inches is the large one on this list, because many family coasters are posted at 48 in or 122 cm. For every coaster at 46 inches, not just the gentle ones, use the <a href="/guides/roller-coasters-for-46-inch-kids/">46-inch guide</a>.</p></section>
<section aria-labelledby="limit-h"><h2 id="limit-h">Parks with no gentle starter</h2><p>{len(fallback)} parks have no kiddie or family coaster that both has a verified height and no inversions. For those, the pick is the no-inversion coaster with the lowest RCDB top speed, then the lowest official height. A ride with no speed figure is sorted as 99 mph, so any listed speed under that is preferred. The highest ride-alone minimums in that fallback group include {steep_txt}. They are honest starters for that park, not gentle rides.</p>
<p>{len(no_pick)} {"park has" if len(no_pick) == 1 else "parks have"} no coaster that both has a verified height rule and no inversions, so {"it is" if len(no_pick) == 1 else "they are"} left off this list rather than guessed: {missing}.</p></section>
<section aria-labelledby="picks-h"><h2 id="picks-h">First coaster picks at each park</h2>{sec}</section>'''
    faqs = [("What is a good first roller coaster for a child?", "A family coaster with no inversions and a height requirement your child clearly meets. Each park's pick above meets those criteria, using official height rules."),
            ("Are roller coasters with no inversions less scary?", "Usually, yes. Going upside down is the step many first-timers fear most, though a coaster can still be intense through height, speed or airtime without any inversions."),
            ("Which seat is least scary?", "The middle of the train. The front gives a full view of the drop and the back is whipped over hills fastest, so the middle feels the gentlest on most coasters."),
            ("Can a 46-inch child ride these first coasters?", f"{n_at(46)} of the {len(picks_all)} starter picks have a ride-alone minimum of 46 inches or lower. The rest need more height. The 46-inch guide lists every coaster on Coaster Map at that height, not only these starters.")]
    desc = f"Gentle first roller coasters at {len(PARKS)} parks: no inversions, official height rules and RCDB speeds. {n_at(46)} starter picks fit a 46-inch child."
    guide("/guides/best-first-roller-coasters/", f"Best First Roller Coasters for Kids and Nervous Riders | {BRAND}"[:200], desc, "Best first roller coasters for kids and nervous riders", body, faqs, "For families", "Gentle starter coasters at every park, plus tips.", None, [
        ("/guides/roller-coasters-for-48-inch-kids/", "Coasters for 48-inch kids", "48\""),
        ("/guides/what-is-a-family-roller-coaster/", "What is a family roller coaster?", "Family"),
        ("/guides/roller-coasters-kids-can-ride-with-an-adult/", "Ride with a companion", "With"),
        ("/guides/most-intense-roller-coasters/", "Most intense roller coasters", "Intense"),
    ], modified="2026-11-21", published=TODAY, verified="21 Nov 2026")

# ---------- regions ----------
STATES = {"FL": "Florida", "CA": "California", "PA": "Pennsylvania", "TX": "Texas", "MO": "Missouri", "OH": "Ohio", "VA": "Virginia", "NY": "New York", "GA": "Georgia", "IN": "Indiana", "NJ": "New Jersey", "MN": "Minnesota", "IA": "Iowa", "CT": "Connecticut", "IL": "Illinois", "CO": "Colorado", "KY": "Kentucky"}
COUNTRIES = {"GB": "the United Kingdom", "DE": "Germany", "ES": "Spain", "JP": "Japan", "FR": "France", "CA": "Canada", "AU": "Australia", "NL": "the Netherlands", "MX": "Mexico", "SE": "Sweden", "IT": "Italy", "DK": "Denmark", "BE": "Belgium", "BR": "Brazil", "CN": "China", "FI": "Finland", "KR": "South Korea", "CO": "Colombia", "TR": "Turkey", "PH": "the Philippines", "TW": "Taiwan", "VN": "Vietnam", "PL": "Poland", "AE": "the United Arab Emirates", "IL": "Israel", "RU": "Russia"}
def region_guides():
    groups = [(f"roller-coasters-in-{n.lower().replace(' ', '-')}", n, [p for p in PARKS if p["country"] == "US" and p["state"] == s]) for s, n in STATES.items()]
    groups += [(f"roller-coasters-in-{n.replace('the ', '').lower().replace(' ', '-')}", n, [p for p in PARKS if p["country"] == k]) for k, n in COUNTRIES.items()]
    for slug, name, ps in groups:
        if len(ps) < 2: continue
        cs = [c for p in ps for c in p["coasters"]]
        tall = max((c for c in cs if c["height"]), key=lambda c: c["height"]); fast = max((c for c in cs if c["speed"]), key=lambda c: c["speed"])
        low = min((c for c in cs if c["hr"]), key=lambda c: hin(c["hr"]), default=None)
        most = max(ps, key=lambda p: len(p["coasters"]))
        inv = max((c for c in cs if c["inversions"]), key=lambda c: c["inversions"], default=None)
        wood = [c for c in cs if c["material"] == "Wood"]
        Name = name[0].upper() + name[1:]
        plist = "".join(f'<li><a href="/parks/{p["slug"]}/">{E(p["name"])}</a> ({E(p["loc"])}): {len(p["coasters"])} coaster{"s" if len(p["coasters"]) != 1 else ""}</li>' for p in sorted(ps, key=lambda p: -len(p["coasters"])))
        body = f'''<p class="answer">Coaster Map covers <strong>{len(cs)} roller coasters at {len(ps)} parks in {E(name)}</strong>. The tallest is {clink(tall)} at {ftm(tall["height"])} and the fastest is {clink(fast)} at {mphk(fast["speed"])}.''' + (f' The lowest height requirement is {hs(low["hr"])}, on {clink(low)}.' if low else "") + f'''</p>
<p>{E(most["name"])} has the most coasters of the {E(name)} parks we cover, with {len(most["coasters"])}.''' + (f' The coaster with the most inversions is {clink(inv)}, with {inv["inversions"]}.' if inv else "") + (f' {len(wood)} of the coasters are wooden.' if wood else " None of them are wooden.") + f''' Use the park guides for maps, the full height lists and where to sit on each ride.</p>
<section aria-labelledby="pl-h"><h2 id="pl-h">Theme parks in {E(name)} on Coaster Map</h2><ul>{plist}</ul></section>
<section aria-labelledby="all-h"><h2 id="all-h">Every coaster we cover in {E(name)}</h2>{coaster_table(sorted(cs, key=lambda c: -(c["height"] or 0)), show_park=True)}</section>'''
        faqs = [(f"How many roller coasters are in {name}?", f"Coaster Map covers {len(cs)} operating roller coasters at {len(ps)} major parks in {name}, from RCDB's operating lists last verified {CHECKED}. Smaller parks and fairs add more."),
                (f"What is the tallest roller coaster in {name}?", f"Of the parks we cover, {tall['name']} at {pk(tall)['name']}, at {ft(tall['height'])} tall (RCDB)."),
                (f"What is the fastest roller coaster in {name}?", f"Of the parks we cover, {fast['name']} at {pk(fast)['name']}, with a top speed of {mph(fast['speed'])} (RCDB)."),
                (f"Which park in {name} has the most roller coasters?", f"Of the parks we cover, {most['name']}, with {len(most['coasters'])} operating coasters.")]
        path = f"/guides/{slug}/"
        title = f"Roller Coasters in {Name}: Parks, Heights & Records | {BRAND}"
        if len(title) > 70: title = f"Roller Coasters in {Name} | {BRAND}"
        rel = [(f"/guides/{s}/", f"Roller coasters in {n}") for s, n, pp in groups if s != slug and len(pp) >= 2][:6]
        REGION_PARKS[path] = {p["slug"] for p in ps}
        guide(path, title, f"All {len(cs)} roller coasters at {len(ps)} major theme parks in {name}, with the tallest, fastest and lowest height requirements.", f"Roller coasters in {name}", body, faqs, "By place", f"{len(cs)} coasters at {len(ps)} parks.", None, rel)

# ---------- coaster types / glossary ----------
def launched(c): return bool(c["model"] and re.search(r"Launch|Accelerator|Impulse|Sky Rocket|Catapult", c["model"]))
TYPES = [
 ("what-is-a-wooden-roller-coaster", "wooden roller coaster", lambda c: c["material"] == "Wood",
  "A wooden roller coaster runs on a track built from layers of laminated wood, with steel running plates for the wheels, usually on a wooden or steel support structure. Wooden coasters were the first kind of modern coaster and many classics from the 1920s still operate.",
  "Wooden track flexes slightly, so wooden coasters feel looser and louder than steel: lateral jolts in the turns, a rattling roar and sudden pops of airtime over the hills. Riders love them for that wild, out-of-control feeling; others find them rough.",
  "Most wooden coasters suit riders who like airtime more than inversions. Very few wooden coasters go upside down."),
 ("what-is-a-hybrid-roller-coaster", "hybrid roller coaster", lambda c: "Hybrid" in c["tags"],
  "A hybrid roller coaster combines a wooden-style structure with steel track, or replaces an old wooden track with a steel rail system such as I-Box or Topper track. RCDB tags these rides as hybrid.",
  "Hybrids keep the out-of-control feel and airtime of a wooden coaster but run far smoother, which lets designers add steep drops, overbanked turns and even inversions that a traditional wooden track could not handle.",
  "If you enjoy airtime but find classic wooden coasters too rough, a hybrid is a good next step."),
 ("what-is-a-launch-coaster", "launch coaster", launched,
  "A launch coaster starts with a burst of speed instead of a slow lift hill. Hydraulic, pneumatic or electromagnetic (LSM or LIM) systems accelerate the train along a straight section of track, sometimes from a standstill to highway speed in a couple of seconds. Our examples are coasters whose RCDB model name identifies a launch system.",
  "The launch pushes you back into the seat and takes away the slow build-up of a lift hill. Some launch coasters have several launches, launch backwards, or launch straight up a vertical tower and drop back down.",
  "Many riders find the launch less scary than a big lift hill because it is over so quickly; others find the sudden acceleration the most intense part of any ride."),
 ("what-is-a-hypercoaster", "hypercoaster", lambda c: c["height"] and c["height"] >= 200,
  "A hypercoaster is a roller coaster with a height or drop of at least 200 feet (about 61 m). Coasters between 300 and 399 feet are often called giga coasters, and those 400 feet or taller strata coasters. Hypercoasters are built for speed and airtime rather than inversions. Our examples are coasters at least 200 feet tall on RCDB.",
  "Expect a long, tall lift or launch, a huge first drop and a series of hills that lift you out of your seat. Most use lap bars so the airtime feels stronger.",
  "Hypercoasters are big but often smooth; riders who are fine with height and speed but not inversions often love them."),
 ("what-is-an-inverted-roller-coaster", "inverted roller coaster", lambda c: "Inverted" in c["tags"],
  "On an inverted roller coaster the train runs below the track, with the seats hanging from the wheel carriers and riders' feet dangling freely. RCDB tags these as inverted. They usually include several loops, rolls and corkscrews.",
  "With nothing below your feet the ride feels more exposed and the inversions swing you around the track rather than over it. Ride positions on the outside of each row feel the most open.",
  "Inverted coasters suit riders already comfortable going upside down. Family inverted coasters without inversions also exist."),
 ("what-is-a-wing-coaster", "wing coaster", lambda c: "Wing" in c["tags"],
  "On a wing coaster the seats sit on either side of the track, like the wings of a plane, with nothing above or below the riders. RCDB tags these as wing coasters.",
  "Wing seats give a feeling of flying beside the track, and the slow rolls and near-miss elements, such as passing close to a building or rock, make the most of it. The outer seats feel the most exposed.",
  "Wing coasters usually feel smooth and graceful rather than violent, though most still go upside down."),
 ("what-is-a-flying-roller-coaster", "flying roller coaster", lambda c: "Flying" in c["tags"],
  "A flying roller coaster holds riders lying face down, parallel to the track, like Superman flying. Riders board sitting up and the seats tilt forward before the lift. RCDB tags these as flying.",
  "Lying face down gives a strong sensation of flying through the turns, and a pretzel loop (diving down into a loop while lying on your back or front) can bring some of the strongest g-forces on any ride.",
  "Flying coasters suit riders who are comfortable with inversions and the unusual position; the harness and vest hold you firmly."),
 ("what-is-a-dive-coaster", "dive coaster", lambda c: bool(c["model"] and "Dive" in c["model"]),
  "A dive coaster has wide trains with few rows that pause at the top of a vertical or near-vertical drop, holding riders over the edge for a few seconds before releasing them. Our examples are coasters with a dive coaster model on RCDB.",
  "The hold at the edge is the defining moment: riders look straight down before the drop. After that, dive coasters are usually smooth, with big turns and an immelmann or two.",
  "Riders who dread the first drop find the pause the hardest part; once past it, dive coasters are gentle on the body."),
 ("what-is-a-spinning-roller-coaster", "spinning roller coaster", lambda c: "Spinning Cars" in c["tags"],
  "On a spinning roller coaster each car can rotate freely on its own axis as it travels along the track, so riders spin depending on the weight in the car and the forces in each turn. RCDB tags these as having spinning cars.",
  "No two rides feel quite the same: a car loaded unevenly spins more. Spinning coasters are usually compact with tight turns and small drops.",
  "They suit families and riders who enjoy spinning rides; those who get motion sick should be cautious."),
 ("what-is-a-wild-mouse-coaster", "wild mouse coaster", lambda c: "Wild Mouse" in c["tags"],
  "A wild mouse coaster uses small, single cars on a compact track with sharp, unbanked hairpin turns and short steep drops. RCDB tags these rides as wild mouse.",
  "Because the cars hang out over the track before turning, riders feel as though the car will run off the edge at each corner. The drops are short but sudden.",
  "A classic family-to-thrill step up: no inversions, but more jolting than most family coasters."),
 ("what-is-a-family-roller-coaster", "family roller coaster", lambda c: c["scale"] == "Family",
  "A family roller coaster is designed so children and adults can ride together: a lower height requirement, moderate speeds and drops, and usually no inversions. RCDB classes each coaster on a scale of kiddie, family, thrill or extreme; our examples are those RCDB classes as family.",
  "Family coasters range from gentle mine trains to fast launches with small inversions, so check the stats and height rule on each ride's page.",
  "They are the best place for a first coaster and for mixed groups."),
 ("what-is-a-shuttle-roller-coaster", "shuttle roller coaster", lambda c: "Shuttle" in c["tags"],
  "A shuttle roller coaster does not complete a full circuit. The train runs forwards through the course and then back through it in reverse, as on a Boomerang, or launches up a tower and falls back. RCDB tags these as shuttle coasters.",
  "Riding the same elements backwards is disorienting because you cannot see what is coming. Shuttle coasters are usually short but intense.",
  "Riders who dislike surprises may prefer a conventional circuit coaster."),
]
def type_guides():
    for slug, name, test, d1, d2, d3 in TYPES:
        cs = [c for c in ALL if test(c)]
        if len(cs) < 3: continue
        hrs = [c for c in cs if c["hr"]]
        lo = min(hrs, key=lambda c: hin(c["hr"]), default=None); hi = max(hrs, key=lambda c: hin(c["hr"]), default=None)
        tall = max((c for c in cs if c["height"]), key=lambda c: c["height"], default=None); fast = max((c for c in cs if c["speed"]), key=lambda c: c["speed"], default=None)
        art = "an" if name[0] in "aeiou" else "a"
        body = f'''<p class="answer">{E(d1)}</p>
<h2>What it feels like</h2><p>{E(d2)}</p><h2>Who it suits</h2><p>{E(d3)}</p>
<h2>{E(name.capitalize())}s by the numbers</h2><p>Coaster Map covers <strong>{len(cs)} {E(name)}s</strong> at {len({c["park"] for c in cs})} parks.''' + (f' Height requirements range from {hs(lo["hr"])} on {clink(lo)} to {hs(hi["hr"])} on {clink(hi)}.' if lo and hi and lo is not hi else "") + (f' The tallest is {clink(tall)} at {ftm(tall["height"])}' if tall else "") + (f' and the fastest is {clink(fast)} at {mphk(fast["speed"])}.' if fast else ".") + f'''</p>
<section aria-labelledby="ex-h"><h2 id="ex-h">Every {E(name)} on Coaster Map</h2>{coaster_table(sorted(cs, key=lambda c: -(c["height"] or 0)), show_park=True)}</section>'''
        faqs = [(f"What is {art} {name}?", d1), (f"What does {art} {name} feel like?", d2)]
        if lo: faqs.append((f"What is the lowest height requirement for {art} {name}?", f"Of the {name}s we cover, {lo['name']} at {pk(lo)['name']} has the lowest ride-alone minimum, {hs(lo['hr'])}."))
        title = f"What Is {art} {name.title()}? Explained, With Examples | {BRAND}"
        if len(title) > 70: title = f"What Is {art} {name.title()}? | {BRAND}"
        rel = [(f"/guides/{s}/", f"What is {('an' if n[0] in 'aeiou' else 'a')} {n}?") for s, n, *_ in TYPES if s != slug][:8] + [("/guides/roller-coaster-types/", "All roller coaster types")]
        guide(f"/guides/{slug}/", title, f"What {art} {name} is, what it feels like and who it suits, with all {len(cs)} examples on Coaster Map and their height rules.", f"What is {art} {name}?", body, faqs, "Coaster types", f"{len(cs)} examples, with height rules.", None, rel)

def types_hub():
    items = [(u, t, b) for u, t, b, g in GUIDES if g == "Coaster types"]
    mid = related_reads([
        ("/guides/what-is-a-wooden-roller-coaster/", "What is a wooden roller coaster?", "Wood"),
        ("/guides/what-is-a-launch-coaster/", "What is a launch coaster?", "Launch"),
        ("/guides/what-is-an-inverted-roller-coaster/", "What is an inverted roller coaster?", "Invert"),
        ("/guides/what-is-a-hypercoaster/", "What is a hypercoaster?", "Hyper"),
    ], heading="Keep reading", hid="mid-types-h")
    body = '<p class="answer">Roller coasters are grouped by what the track is made of, how the train gets its speed, and how riders sit. This page links our plain-English explainer for each type, with every example we cover and its height requirement.</p>' + mid + '<h2>Track material</h2><p>Wooden coasters run on laminated wood track and feel loose and lively; steel coasters run on tubular or box steel track and allow smooth inversions; hybrids mix the two.</p><h2>How the ride starts</h2><p>Most coasters use a chain or cable lift hill. Launch coasters fire the train along the track instead, and shuttle coasters run the course forwards and then backwards.</p><h2>How you sit</h2><p>Sit-down coasters are the most common. On inverted coasters you hang below the track, on wing coasters you sit beside it, on flying coasters you lie face down, and on spinning coasters your car rotates.</p><h2>Explainers</h2><ul>' + "".join(f'<li><a href="{u}">{E(t)}</a>: {E(b)}</li>' for u, t, b in items) + "</ul>"
    faqs = [("What are the main types of roller coaster?", "By material: wooden, steel and hybrid. By how they start: lift hill, launch or shuttle. By seating: sit-down, inverted, wing, flying, floorless, stand-up, dive and spinning. Size classes include hyper (200 ft or more), giga (300 ft or more) and strata (400 ft or more) coasters."),
            ("Which type of roller coaster is the least intense?", "Family coasters and mine trains, which usually have no inversions and low height requirements.")]
    guide("/guides/roller-coaster-types/", f"Roller Coaster Types Explained: A Plain-English Guide | {BRAND}", "Wooden, hybrid, launch, hyper, inverted, wing, flying, dive, spinning, wild mouse, family and shuttle coasters explained, with examples.", "Roller coaster types explained", body, faqs, "Coaster types hub", "Every type, explained.", None, [
        ("/guides/what-is-a-flying-roller-coaster/", "What is a flying roller coaster?", "Fly"),
        ("/guides/what-is-a-spinning-roller-coaster/", "What is a spinning roller coaster?", "Spin"),
        ("/guides/roller-coaster-glossary/", "Roller coaster glossary", "Terms"),
        ("/guides/roller-coaster-manufacturers/", "Roller coaster manufacturers", "Makers"),
    ], modified="2026-11-20")

def guides_hub():
    order = ["Questions", "By height", "For families", "Records", "By place", "Coaster types hub", "Coaster types", "Manufacturers"]
    names = {"Questions": "Rider questions answered", "Manufacturers": "Roller coaster manufacturers", "By height": "Height requirement guides", "For families": "For families and first-timers", "Records": "Records and rankings", "By place": "Roller coasters by state and country", "Coaster types hub": "Roller coaster types", "Coaster types": "Type explainers"}
    sec = ""
    for g in order:
        items = [x for x in GUIDES if x[3] == g]
        extra = '<li><a href="/tools/family-park-planner/">Family park planner</a>: Compare 2 to 4 parks for riders of different heights, with companion rules and split-group lists.</li>' if g == "For families" else ""
        if items or extra: sec += f'<section><h2>{names[g]}</h2><ul>' + "".join(f'<li><a href="{u}">{E(t)}</a>: {E(b)}</li>' for u, t, b, _ in items) + extra + "</ul></section>"
    body = f'<h1>Roller coaster guides</h1>{byline()}<p class="answer">Answers to the questions people ask before a park day: what a child of a given height can ride, which coasters are the tallest, fastest and most intense, where to start if you are nervous, and what each type of coaster is like. Every guide is built from the official height rules and RCDB statistics on Coaster Map, so each fact links back to its source.</p>{sec}'
    write("/guides/", page("/guides/", f"Roller Coaster Guides: Heights, Records & Types | {BRAND}", "Evergreen roller coaster guides: height requirements by child height, tallest and fastest coasters, first-timer picks, coasters by state, coaster types, how coasters work and who builds them.", body, None, [("/", "Home"), ("/guides/", "Guides")], modified="2026-12-23"))

def type_links(c):
    out = []
    for slug, name, test, *_ in TYPES:
        if any(s == f"/guides/{slug}/" for s, *_ in GUIDES) and test(c): out.append((f"/guides/{slug}/", f"What is {('an' if name[0] in 'aeiou' else 'a')} {name}?"))
    return out

# ---------- parks with the most coasters (batch 15) ----------
def most_coasters_guide():
    def alone_at(c, H): return bool(c["hr"]) and hin(c["hr"]) <= H + 1e-9 and not (c["hr"].get("max") and hin(c["hr"], "max") < H)
    ps = sorted(PARKS, key=lambda p: (-len(p["coasters"]), p["name"]))
    top = ps[:30]; n1 = len(top[0]["coasters"]); leaders = [p for p in ps if len(p["coasters"]) == n1]
    total = sum(len(p["coasters"]) for p in PARKS)
    rows = ""
    rank = 0; prev = None
    for i, p in enumerate(top):
        k = len(p["coasters"])
        if k != prev: rank = i + 1; prev = k
        tall = max((c for c in p["coasters"] if c["height"]), key=lambda c: c["height"], default=None)
        k48 = sum(1 for c in p["coasters"] if alone_at(c, 48))
        rows += (f'<tr><td>{rank}</td><td><a href="/parks/{p["slug"]}/">{E(p["name"])}</a><br><span class="muted">{E(p["loc"])}</span></td><td>{k}</td>'
                 f'<td>{clink(tall, False) + " (" + ft(tall["height"]) + ")" if tall else "n/a"}</td><td>{k48}</td></tr>')
    table = f'<div class="tablewrap"><table><thead><tr><th scope="col">Rank</th><th scope="col">Park</th><th scope="col">Coasters</th><th scope="col">Tallest by listed height</th><th scope="col">Ride alone at 48 in (122 cm)</th></tr></thead><tbody>{rows}</tbody></table></div>'
    regs = {}
    for p in ps: regs.setdefault(REGION.get(p["country"], "Other"), []).append(p)
    regl = ""
    for r in ["North America", "Europe", "Asia", "Middle East", "Oceania", "South America", "Africa"]:
        if r not in regs: continue
        best = regs[r]; k = len(best[0]["coasters"]); tied = [p for p in best if len(p["coasters"]) == k]
        regl += f'<li><strong>{E(r)}</strong>: ' + " and ".join(f'<a href="/parks/{p["slug"]}/">{E(p["name"])}</a>' for p in tied) + f' ({k} coasters{" each" if len(tied) > 1 else ""}), out of {len(best)} park{"s" if len(best) != 1 else ""} we cover there</li>'
    byc = {}
    for p in ps: byc.setdefault(p["country"], []).append(p)
    cl = ""
    for cc, pl in sorted(byc.items(), key=lambda kv: (-len(kv[1][0]["coasters"]), kv[1][0]["name"])):
        if len(pl) < 2: continue
        b = pl[0]; cname = COUNTRIES.get(cc, "the United States" if cc == "US" else cc)
        cl += f'<li>{E(cname[0].upper() + cname[1:])}: <a href="/parks/{b["slug"]}/">{E(b["name"])}</a> ({len(b["coasters"])} of the {sum(len(x["coasters"]) for x in pl)} coasters at the {len(pl)} parks we cover)</li>'
    lead = " and ".join(E(p["name"]) for p in leaders)
    k48_top = max(top, key=lambda p: sum(1 for c in p["coasters"] if alone_at(c, 48)))
    k48n = sum(1 for c in k48_top["coasters"] if alone_at(c, 48))
    body = (f'<p class="answer">Of the {len(PARKS)} theme parks on Coaster Map, <strong>{lead}</strong> {"have" if len(leaders) > 1 else "has"} the most operating roller coasters, with <strong>{n1}</strong>{" each" if len(leaders) > 1 else ""}, going by RCDB\'s list of operating coasters at each park. '
            f'The table ranks the 30 parks with the most coasters and shows how many of each park\'s coasters a 48-inch (122 cm) child can ride alone under the park\'s official height rules.</p>'
            f'<p>Counts include kiddie and family coasters as well as the big thrill rides, because RCDB lists every roller coaster a park operates. A park with many small coasters can therefore outrank one with fewer, bigger rides. Of the top 30, {E(k48_top["name"])} has the most coasters a 48-inch rider can ride alone ({k48n}); the park pages list every coaster with its height rule.</p>'
            f'<section aria-labelledby="top-h"><h2 id="top-h">The 30 parks with the most roller coasters on Coaster Map</h2>{table}<p class="muted">Parks with the same number of coasters share a rank. "Ride alone at 48 in" counts coasters whose official ride-alone minimum is 48 inches (122 cm) or less, excluding rides with a maximum below that height. "Tallest by listed height" uses the structure height RCDB gives for each coaster; coasters without a listed height (such as some rides built into the ground) are left out of that column.</p></section>'
            f'<section aria-labelledby="reg-h"><h2 id="reg-h">The park with the most coasters in each region</h2><ul>{regl}</ul></section>'
            f'<section aria-labelledby="cty-h"><h2 id="cty-h">The park with the most coasters in each country</h2><p>For each country where we cover two or more parks:</p><ul>{cl}</ul></section>')
    eu = regs.get("Europe", [None])[0]; asia = regs.get("Asia", [None])[0]
    faqs = [("Which theme park has the most roller coasters?", f"Of the {len(PARKS)} parks Coaster Map covers, {' and '.join(p['name'] for p in leaders)} {'have' if len(leaders) > 1 else 'has'} the most, with {n1} operating roller coasters{' each' if len(leaders) > 1 else ''} on RCDB's list, last verified {CHECKED}."),
            ("Do kiddie coasters count?", "Yes. RCDB lists every roller coaster a park operates, from kiddie coasters to giga coasters, and the counts here follow RCDB. Water coasters and alpine coasters count where RCDB lists them as roller coasters.")]
    if eu: faqs.append(("Which park in Europe has the most roller coasters?", f"Of the European parks we cover, {eu['name']}, with {len(eu['coasters'])} operating coasters."))
    if asia: faqs.append(("Which park in Asia has the most roller coasters?", f"Of the Asian parks we cover, {asia['name']}, with {len(asia['coasters'])} operating coasters."))
    faqs.append(("How many roller coasters does Coaster Map cover?", f"{total:,} operating roller coasters at {len(PARKS)} theme parks, each with its own page, RCDB statistics and the park's official height rule where the park publishes one."))
    title = f"Theme Parks With the Most Roller Coasters | {BRAND}"
    guide("/guides/theme-parks-with-the-most-roller-coasters/", title, f"The theme parks with the most roller coasters, ranked from RCDB's operating lists, with the leader in each region and country and kid-friendly counts.",
          "Theme parks with the most roller coasters", body, faqs, "Records", "Ranked by number of coasters, with leaders by region.", None,
          [("/guides/tallest-roller-coasters/", "Tallest roller coasters"), ("/guides/fastest-roller-coasters/", "Fastest roller coasters"), ("/guides/world-record-roller-coasters/", "World-record roller coasters"), ("/guides/roller-coasters-for-48-inch-kids/", "Coasters for 48-inch kids")])

# ---------- companion (ride with an adult) guide (batch 16) ----------
def companion_guide():
    cs = [c for c in ALL if c["hr"] and c["hr"].get("acc_min") and c["hr"].get("acc_max")]
    byp = {}
    for c in cs: byp.setdefault(c["park"], []).append(c)
    low = sorted(cs, key=lambda c: (hin(c["hr"], "acc_min"), pk(c)["name"], c["name"]))
    gap = sorted(cs, key=lambda c: (-(hin(c["hr"]) - hin(c["hr"], "acc_min")), pk(c)["name"], c["name"]))
    tall = max((c for c in cs if c["height"]), key=lambda c: c["height"], default=None)
    fast = max((c for c in cs if c["speed"]), key=lambda c: c["speed"], default=None)
    inv = [c for c in cs if c["inversions"]]
    nrule = sum(1 for c in ALL if c["hr"])
    def accs(h): return f'{h["acc_min"]} cm' if metric(h) else f'{h["acc_min"]} in'
    rows = "".join(f'<tr><td>{i + 1}</td><th scope="row"><a href="{coaster_path(c)}">{E(c["name"])}</a></th><td>{E(pk(c)["name"])}</td><td>{E(accs(c["hr"]))}</td><td>{E(hshort(c["hr"]))}</td></tr>' for i, c in enumerate(low[:25]))
    sec = ""
    for p in sorted(PARKS, key=lambda p: p["name"]):
        pc = sorted(byp.get(p["slug"], []), key=lambda c: (hin(c["hr"], "acc_min"), c["name"]))
        if pc: sec += f'<h3><a href="/parks/{p["slug"]}/">{E(p["name"])}</a> ({len(pc)})</h3><ul>' + "".join(f'<li>{clink(c, False)}: {rngs(c["hr"])} with a companion, {hshort(c["hr"])} alone</li>' for c in pc) + "</ul>"
    g0 = gap[0]; l0 = low[0]
    edge46 = [c for c in cs if not metric(c["hr"]) and c["hr"].get("acc_max") == 46 and c["hr"]["min"] <= 46]
    mid = related_reads([
        ("/guides/roller-coasters-for-46-inch-kids/", "Coasters for 46-inch kids", "46\""),
        ("/guides/roller-coasters-for-42-inch-kids/", "Coasters for 42-inch kids", "42\""),
        ("/height-checker/", "Ride height checker", "Check"),
        ("/guides/best-first-roller-coasters/", "Best first roller coasters", "1st"),
    ], heading="Compare a height", hid="mid-comp-h")
    body = (f'<p class="answer"><strong>{len(cs)} of the {nrule} coasters</strong> with a verified height rule on Coaster Map let a shorter child ride if a companion rides with them, at {len(byp)} of the {len(PARKS)} parks we cover. '
            f'The lowest companion minimum is <strong>{E(accs(l0["hr"]))}</strong>, on {clink(l0)}. Each listing below shows the companion range and the height needed to ride alone, straight from the park\'s official rule.</p>'
            '<p>A companion rule means two heights apply to one ride: a ride-alone minimum, and a lower minimum for a child who rides next to an older companion. Below the lower figure a child cannot ride at all. '
            'Who counts as a companion is set by each park: some ask for an adult, others for a rider of a minimum age, such as 14 or 16, or a "responsible person", and a few count only a fare-paying companion. Where the park states its companion or age rule, we quote it on the coaster page. '
            'Parks outside North America publish these rules in centimetres, so the lists use each park\'s own unit.</p>'
            f'<p>The widest gap between the two heights is on {clink(g0)}: {rngs(g0["hr"])} with a companion and {E(hshort(g0["hr"]))} alone.'
            + (f' The tallest coaster with a companion option is {clink(tall)} at {ftm(tall["height"])}' if tall else "")
            + (f', and the fastest is {clink(fast)} at {mphk(fast["speed"])}.' if fast and fast is not tall else ".")
            + f' {len(inv)} of these coasters go upside down.</p>'
            + (f'<p>On {len(edge46)} of these rides the companion range ends at 46 in and the ride-alone minimum is 46 in or lower, so a child of exactly 46 inches rides alone. Under that line they still need the companion. Those rides are also on the <a href="/guides/roller-coasters-for-46-inch-kids/">46-inch guide</a>.</p>' if edge46 else "")
            + check_another_box() + mid
            + f'<section aria-labelledby="low-h"><h2 id="low-h">Lowest companion minimums</h2><div class="tablewrap"><table class="list"><thead><tr><th scope="col">Rank</th><th scope="col">Coaster</th><th scope="col">Park</th><th scope="col">With a companion from</th><th scope="col">Alone from</th></tr></thead><tbody>{rows}</tbody></table></div><p class="note">Ranked by the companion minimum converted to inches; a park\'s rule is always applied in its own unit.</p></section>'
            + f'<section aria-labelledby="park-h"><h2 id="park-h">Every coaster with a companion option, by park</h2>{sec}</section>'
            '<p>To see what a particular child can ride, alone or with you, enter their height in the <a href="/height-checker/">ride height checker</a>. To compare parks for several riders at once, use the <a href="/tools/family-park-planner/">family park planner</a>.</p>')
    faqs = [("Can a child ride a roller coaster with an adult if they are under the height requirement?", f"Only where the park publishes a companion rule. On Coaster Map {len(cs)} coasters have one; on the rest, the posted minimum applies to every rider and a companion makes no difference."),
            ("What is the lowest height to ride a roller coaster with an adult?", f"Among the coasters we cover, {l0['name']} at {pk(l0)['name']} has the lowest companion minimum, {accs(l0['hr'])}, according to the park's official rule."),
            ("Who can be the companion?", "Each park sets its own rule. Many require an adult; others accept a rider of a minimum age, such as 14 or 16, or a fare-paying companion. Coaster pages quote the park's wording where it publishes one.")]
    guide("/guides/roller-coasters-kids-can-ride-with-an-adult/", f"Roller Coasters Kids Can Ride With an Adult | {BRAND}",
          f"All {len(cs)} roller coasters where a shorter child can ride with a companion, with the companion and ride-alone heights from official park rules.",
          "Roller coasters shorter kids can ride with an adult", body, faqs, "By height", "Companion height rules at every park.", None,
          [("/guides/roller-coasters-for-42-inch-kids/", "Coasters for 42-inch kids", "42\""), ("/guides/roller-coasters-for-46-inch-kids/", "Coasters for 46-inch kids", "46\""), ("/guides/roller-coaster-height-requirements-explained/", "Height requirements explained", "How"), ("/height-checker/", "Ride height checker", "Check")], modified="2026-12-23", published=TODAY)

def build_guides():
    height_guides(); companion_guide(); ranking_guides(); intense_guide(); first_timer_guide(); region_guides(); most_coasters_guide(); type_guides(); types_hub(); build_explainers(); guides_hub()

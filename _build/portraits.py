# Unique park notes and fuller region readings, built only from PARKS / RCDB fields.
# Exec'd inside build.py after the other modules, so helpers exist at call time.
# Top set: prominent parks first, then the richest remaining lineups, capped at 50.

ICONIC = [
    "cedar-point", "six-flags-magic-mountain", "magic-kingdom", "epic-universe", "islands-of-adventure",
    "universal-studios-florida", "busch-gardens-tampa-bay", "busch-gardens-williamsburg", "epcot",
    "hollywood-studios", "animal-kingdom", "seaworld-orlando", "kings-island", "hersheypark",
    "knotts-berry-farm", "dollywood", "disneyland", "disney-california-adventure", "europa-park",
    "phantasialand", "alton-towers", "thorpe-park", "blackpool-pleasure-beach", "portaventura-park",
    "efteling", "liseberg", "fuji-q-highland", "tokyo-disneyland", "tokyo-disneysea", "shanghai-disneyland",
    "knoebels", "holiday-world", "kennywood", "silver-dollar-city", "nagashima-spa-land", "energylandia",
    "canadas-wonderland", "carowinds", "kings-dominion", "six-flags-great-adventure", "six-flags-great-america",
    "six-flags-over-texas", "parc-asterix", "heide-park", "disneyland-paris", "universal-studios-japan",
    "hong-kong-disneyland", "universal-studios-hollywood",
]

def _richness(p):
    cs = p["coasters"]
    return (len(cs) * 5
            + sum(1 for c in cs if c["hr"]) * 3
            + sum(1 for c in cs if c["height"])
            + sum(1 for c in cs if c["speed"])
            + sum(1 for c in cs if c["inversions"] is not None)
            + sum(1 for c in cs if c["make"])
            + sum(1 for c in cs if c["opened"])
            + sum(1 for c in cs if c["gforce"])
            + sum(1 for c in cs if c["length"]))

def _select_top():
    by = {p["slug"]: p for p in PARKS}
    missing = [s for s in ICONIC if s not in by]
    if missing:
        raise SystemExit("unknown park in ICONIC: " + ", ".join(missing))
    chosen, seen = [], set()
    def add(p):
        if p["slug"] in seen:
            return
        seen.add(p["slug"])
        chosen.append(p)
    for s in ICONIC:
        add(by[s])
    for p in sorted(PARKS, key=lambda q: (-_richness(q), q["name"])):
        if len(chosen) >= 50:
            break
        add(p)
    return chosen

TOP_PARKS = _select_top()
TOP_SLUGS = {p["slug"] for p in TOP_PARKS}

def alink(c):
    return f'<a href="{coaster_path(c)}">{E(c["name"])}</a>'

def plen(v):
    if isinstance(v, float) and v == int(v):
        v = int(v)
    return f"{v:,} ft" if isinstance(v, int) else f"{v} ft"

def clean_former(c):
    out = []
    for x in c.get("former") or []:
        if any(ch in x for ch in "()"):
            continue
        if " to " in x.lower():
            continue
        if not x.strip(" -"):
            continue
        out.append(x)
    return out[:3]

def _country_label(p):
    if p["country"] == "US":
        return "the United States"
    return COUNTRIES.get(p["country"], p["country"])

def ride_paragraph(c):
    kind = []
    if c["material"]:
        kind.append(c["material"].lower())
    if c["design"] and c["design"] not in (None, "", "Sit Down"):
        kind.append(c["design"].lower())
    if c["scale"]:
        kind.append(c["scale"].lower())
    label = (" ".join(kind) + " coaster") if kind else "coaster"
    line = f"{alink(c)} is a {label}"
    if c["make"]:
        line += f' built by {E(c["make"])}'
        model = c["model"] or ""
        if model and model not in GENERIC_MODELS and "Custom" not in model:
            line += f", model {E(model)}"
    bits = [line + "."]
    if year(c):
        bits.append(f"It opened in {year(c)}.")
    figs = []
    if c["height"]:
        figs.append(ft(c["height"]) + " tall")
    if c["drop"]:
        figs.append("a drop of " + ft(c["drop"]))
    if c["speed"]:
        figs.append(mph(c["speed"]))
    if c["length"]:
        figs.append(plen(c["length"]) + " of track")
    if c["inversions"]:
        ninv = int(c["inversions"]) if float(c["inversions"]) == int(c["inversions"]) else c["inversions"]
        figs.append(pl(ninv, "inversion"))
    elif c["inversions"] == 0:
        figs.append("no inversions")
    if c["angle"]:
        figs.append(f'a steepest angle of {c["angle"]}°')
    if c["gforce"]:
        figs.append(f'{c["gforce"]} g')
    if figs:
        bits.append("RCDB lists " + andlist(figs) + ".")
    if c["hr"]:
        rule = f"The park's published ride alone minimum is {hs(c['hr'])}."
        if c["hr"].get("acc_min"):
            rule += f" With a companion the range is {rngs(c['hr'])}."
        if c["hr"].get("max"):
            rule += f" The maximum is {hs(c['hr'], 'max')}."
        if c["hr"].get("note"):
            rule += " The park also states: " + E(c["hr"]["note"]) + "."
        bits.append(rule)
    else:
        bits.append("No height rule is verified on an official source, so this ride is left out of the height lists below.")
    former = clean_former(c)
    if former:
        bits.append("It has also been called " + andlist(E(x) for x in former) + ".")
    return "<p>" + " ".join(bits) + "</p>"

def intro_p(p):
    cs = p["coasters"]
    s = f'{E(p["name"])} in {E(p["loc"])} has {pl(len(cs), "operating roller coaster")} on {BRAND}.'
    if p.get("former"):
        s += f' It was formerly known as {E(p["former"])}.'
        if p.get("former_note"):
            note = p["former_note"].strip()
            if not note.endswith("."):
                note += "."
            s += " " + E(note)
    s += " The reading below uses only those coasters, the official height rules where we have verified them, and the statistics RCDB publishes. It is not a review, a queue time or a reason to skip the park's own sign at the ride."
    return f"<p>{s}</p>"

def class_paragraph(p):
    cs = p["coasters"]
    buckets = []
    for label in ("Kiddie", "Family", "Thrill", "Extreme"):
        group = [c for c in cs if c["scale"] == label]
        if not group:
            continue
        shown = andlist(alink(c) for c in group[:6])
        more = f", and {len(group) - 6} more" if len(group) > 6 else ""
        buckets.append(f'{pl(len(group), label.lower() + " coaster")} ({shown}{more})')
    if not buckets and not any(c["material"] for c in cs):
        return ""
    s = ""
    if buckets:
        s = "By RCDB class, the lineup is " + andlist(buckets) + "."
    missing = [c for c in cs if not c["scale"]]
    if missing:
        s += " RCDB lists no class for " + andlist(alink(c) for c in missing) + "."
    wood = [c for c in cs if c["material"] == "Wood"]
    steel = [c for c in cs if c["material"] == "Steel"]
    mats = []
    if steel:
        mats.append(pl(len(steel), "is steel", "are steel"))
    if wood:
        mats.append(pl(len(wood), "is listed as wood", "are listed as wood"))
    if mats:
        s += " " + andlist(mats).capitalize() + "."
        if wood:
            s += " The wooden " + ("coaster is " if len(wood) == 1 else "coasters are ") + andlist(alink(c) for c in wood[:8])
            if len(wood) > 8:
                s += f", and {len(wood) - 8} more"
            s += "."
    hyb = [c for c in cs if "Hybrid" in c["tags"]]
    if hyb:
        s += " RCDB tags " + andlist(alink(c) for c in hyb[:6]) + " as hybrid."
    lau = [c for c in cs if launched(c)]
    if lau:
        s += " A launch shows up in the model name for " + andlist(alink(c) for c in lau[:6])
        if len(lau) > 6:
            s += f", and {len(lau) - 6} more"
        s += "."
    inv = [c for c in cs if c["inversions"]]
    none = [c for c in cs if c["inversions"] == 0]
    inv_bits = []
    if inv:
        inv_bits.append(pl(len(inv), "goes upside down", "go upside down"))
    if none:
        inv_bits.append(pl(len(none), "has no inversions", "have no inversions"))
    if inv_bits:
        s += " " + andlist(inv_bits).capitalize() + "."
    return f"<p>{s.strip()}</p>" if s.strip() else ""

def height_paragraph(p):
    cs = p["coasters"]
    ver = [c for c in cs if c["hr"]]
    if not ver:
        return "<p>None of the coasters here has a height rule we could verify on an official source. The lists below say so. The height checker will not fill that gap with a guess.</p>"
    lo = min(ver, key=lambda c: hin(c["hr"]))
    hi = max(ver, key=lambda c: hin(c["hr"]))
    if len(ver) == 1 or abs(hin(lo["hr"]) - hin(hi["hr"])) < 1e-9:
        s = f'The verified ride alone minimum is {hs(lo["hr"])}, on {alink(lo)}.'
    else:
        s = f'Verified ride alone minimums run from {hs(lo["hr"])} on {alink(lo)} to {hs(hi["hr"])} on {alink(hi)}.'
    if metric_park(p) and len(ver) > 1:
        bits = []
        for X in cm_lines(p):
            a = [c for c in cs if can_cm(c, X)]
            if not a:
                continue
            shown = andlist(alink(c) for c in a[:5])
            more = f", and {len(a) - 5} more" if len(a) > 5 else ""
            bits.append(f"at {X} cm, {pl(len(a), 'coaster')} ({shown}{more})")
        if bits:
            s += " On the park's own centimetre lines: " + "; ".join(bits[:5]) + "."
    elif len(ver) > 1:
        for H in (42, 48, 54):
            ok = [c for c in cs if can(c, H)]
            s += f" At {H} in ({cm(H)} cm), {len(ok)} of {len(ver)} verified coasters can be ridden alone"
            if ok and len(ok) <= 5:
                s += " (" + andlist(alink(c) for c in ok) + ")"
            s += "."
    acc = [c for c in ver if c["hr"].get("acc_min")]
    if acc:
        s += " " + pl(len(acc), "coaster") + " " + ("have" if len(acc) != 1 else "has") + " a companion range: " + andlist(alink(c) for c in acc[:6])
        if len(acc) > 6:
            s += f", and {len(acc) - 6} more"
        s += "."
    mx = [c for c in ver if c["hr"].get("max")]
    if mx:
        s += " A maximum height applies to " + andlist(f'{alink(c)} ({hs(c["hr"], "max")})' for c in mx[:6]) + "."
    return f"<p>{s}</p>"

def makers_paragraph(p):
    mk = {}
    for c in p["coasters"]:
        if c["make"]:
            mk.setdefault(c["make"], []).append(c)
    if not mk:
        return ""
    parts = []
    for name, group in sorted(mk.items(), key=lambda kv: (-len(kv[1]), kv[0]))[:8]:
        shown = andlist(alink(c) for c in group[:4])
        more = f" and {len(group) - 4} more" if len(group) > 4 else ""
        parts.append(f"{E(name)} ({len(group)}: {shown}{more})")
    extra = ""
    if len(mk) > 8:
        extra = f" {len(mk) - 8} other builders also appear."
    return "<p>Builders named by RCDB: " + "; ".join(parts) + "." + extra + "</p>"

def rank_paragraph(p):
    n = len(p["coasters"])
    higher = sum(1 for q in PARKS if len(q["coasters"]) > n)
    tied = [q for q in PARKS if q is not p and len(q["coasters"]) == n]
    place = higher + 1
    if tied:
        names = andlist(f'<a href="/parks/{q["slug"]}/">{E(q["name"])}</a>' for q in sorted(tied, key=lambda q: q["name"])[:4])
        more = f" and {len(tied) - 4} more" if len(tied) > 4 else ""
        s = f'By number of operating coasters, {E(p["name"])} is tied for number {place} of {len(PARKS)} parks on {BRAND}, with {names}{more}.'
    else:
        s = f'By number of operating coasters, {E(p["name"])} is number {place} of {len(PARKS)} parks on {BRAND}.'
    same = [q for q in PARKS if q["country"] == p["country"]]
    ch = sum(1 for q in same if len(q["coasters"]) > n)
    s += f' In {_country_label(p)} it is number {ch + 1} of the {len(same)} parks we cover there.'
    if p["country"] == "US" and p.get("state"):
        st = [q for q in PARKS if q["state"] == p["state"] and q["country"] == "US"]
        if len(st) > 1:
            sh = sum(1 for q in st if len(q["coasters"]) > n)
            s += f' Among parks we cover in {STATES.get(p["state"], p["state"])}, it is number {sh + 1} of {len(st)}.'
    return f"<p>{s}</p>"

def gaps_paragraph(p):
    cs = p["coasters"]
    nohr = [c for c in cs if not c["hr"]]
    noh = [c for c in cs if not c["height"]]
    bits = []
    if nohr:
        bits.append("no verified height rule for " + andlist(alink(c) for c in nohr))
    if noh:
        shown = andlist(alink(c) for c in noh[:8])
        more = f" and {len(noh) - 8} more" if len(noh) > 8 else ""
        bits.append("no listed structure height for " + shown + more)
    if not bits:
        return "<p>Every coaster listed here has both a verified height rule and a structure height on RCDB. That is not true of every park on the site. Where you see a figure, it came from one of those two sources.</p>"
    return "<p>What is missing, on purpose: " + andlist(bits) + ". An empty cell is not a zero. It means the source did not give a figure we were willing to print.</p>"

def howto_p(p):
    cs = sorted(p["coasters"], key=iscore)
    gentlest, hardest = cs[0], cs[-1]
    tall = max((c for c in cs if c["height"]), key=lambda c: c["height"], default=None)
    s = f"If you use this page to plan, start with {alink(gentlest)}, the gentlest coaster here by our intensity order"
    if gentlest["hr"]:
        s += f', which asks for {hs(gentlest["hr"])} to ride alone'
    s += f". The most intense on that same order is {alink(hardest)}"
    if hardest["hr"]:
        s += f' ({hs(hardest["hr"])} to ride alone)'
    s += "."
    if tall and tall is not hardest:
        s += f" The tallest listed structure is {alink(tall)} at {ft(tall['height'])}."
    elif tall and len(cs) == 1:
        s += f" That ride is also the tallest listed structure here, at {ft(tall['height'])}."
    s += " Trust the height table for a yes or no. This reading only turns those facts into sentences."
    return f"<p>{s}</p>"

def _peers(p):
    group = [q for q in PARKS if q["group"] == p["group"] and q is not p]
    if 1 <= len(group) <= 6:
        return sorted(group, key=lambda q: q["name"])
    state = [q for q in PARKS if q is not p and q["country"] == p["country"] and q.get("state") and q["state"] == p["state"]]
    if state:
        return sorted(state, key=lambda q: (-len(q["coasters"]), q["name"]))[:4]
    if group:
        group = sorted(group, key=lambda q: (-len(q["coasters"]), q["name"]))
        pick = [group[0]]
        if group[-1] is not group[0]:
            pick.append(group[-1])
        return pick
    country = [q for q in PARKS if q is not p and q["country"] == p["country"]]
    return sorted(country, key=lambda q: (-len(q["coasters"]), q["name"]))[:3]

def peer_block(p):
    others = _peers(p)
    if not others:
        return ""
    ver = [c for c in p["coasters"] if c["hr"]]
    ref = max(ver, key=lambda c: hin(c["hr"])) if ver else None
    out = ["<h3>Other parks you can compare directly</h3>",
           f'<p>{E(p["name"])} has a short coaster list, so the useful next step is the other parks a family might pair with it. The comparison uses the same height rules and the same intensity order as the rest of {BRAND}.</p>']
    for q in others[:5]:
        qc = q["coasters"]
        line = f'<a href="/parks/{q["slug"]}/">{E(q["name"])}</a> in {E(q["loc"])} has {pl(len(qc), "coaster")} on this site.'
        if qc:
            g = min(qc, key=iscore)
            h = max(qc, key=iscore)
            if g is h:
                line += f" Its coaster is {alink(g)}."
            else:
                line += f" The gentlest there by our order is {alink(g)}"
                if g["hr"]:
                    line += f' ({hs(g["hr"])} to ride alone)'
                line += f", and the most intense is {alink(h)}"
                if h["hr"]:
                    line += f' ({hs(h["hr"])} to ride alone)'
                line += "."
        if ref:
            href = hin(ref["hr"])
            ok = [c for c in qc if c["hr"] and can(c, href)]
            no = [c for c in qc if c["hr"] and not can(c, href)]
            line += f' A rider tall enough for the {hs(ref["hr"])} minimum on {alink(ref)} meets the ride alone minimum on {len(ok)} of {len(qc)} coasters there'
            if ok:
                shown = andlist(alink(c) for c in ok[:8])
                more = f", and {len(ok) - 8} more" if len(ok) > 8 else ""
                line += f" ({shown}{more})"
            line += "."
            if no:
                shown = andlist(alink(c) for c in sorted(no, key=lambda c: hin(c["hr"]))[:6])
                more = f" and {len(no) - 6} more" if len(no) > 6 else ""
                line += f" Still too short, on the published minimum, for {shown}{more}."
        out.append(f"<p>{line}</p>")
    return "".join(out)

def ends_paragraph(p):
    cs = sorted(p["coasters"], key=iscore)
    if len(cs) < 2:
        return ""
    mid = cs[len(cs) // 2]
    dated = [c for c in cs if c["opened"]]
    s = f"The gentlest coaster by our order is {alink(cs[0])} and the most intense is {alink(cs[-1])}."
    if mid not in (cs[0], cs[-1]):
        s += f" A middle step on that order is {alink(mid)}."
    if len(dated) >= 2:
        old = min(dated, key=lambda c: c["opened"])
        new = max(dated, key=lambda c: c["opened"])
        if old is not new:
            s += f" The earliest opening year on the list is {year(old)}, for {alink(old)}, and the latest is {year(new)}, for {alink(new)}."
    return f"<p>{s}</p>"

def portrait_html(p):
    cs = p["coasters"]
    blocks = [f'<section aria-labelledby="port-h"><h2 id="port-h">Reading the lineup at {E(p["name"])}</h2>', intro_p(p)]
    if p["slug"] in TOP_SLUGS:
        blocks += [class_paragraph(p), height_paragraph(p), makers_paragraph(p)]
        blocks.append("<h3>Each coaster, from gentlest to most intense</h3>")
        blocks.append("<p>The order is our intensity order. RCDB class comes first, then height, speed, inversions and launches. It is a way to read the list. It is not a score for how good a ride is, and it is not the park's own rating unless a table says so.</p>")
        for c in sorted(cs, key=iscore):
            blocks.append(ride_paragraph(c))
        blocks += [rank_paragraph(p), gaps_paragraph(p)]
        if len(cs) <= 5:
            blocks.append(peer_block(p))
        blocks.append(howto_p(p))
    else:
        blocks += [class_paragraph(p), height_paragraph(p), makers_paragraph(p), rank_paragraph(p), gaps_paragraph(p)]
        if len(cs) <= 4:
            blocks.append("<h3>What each coaster contributes</h3>")
            for c in sorted(cs, key=iscore):
                blocks.append(ride_paragraph(c))
            blocks.append(peer_block(p))
        else:
            blocks.append(ends_paragraph(p))
    blocks.append('<p class="note">Written only from the coasters, height rules and RCDB statistics on this page. See <a href="/editorial-policy/">how we write park notes</a>.</p></section>')
    return "".join(x for x in blocks if x)

def region_reading(name, ps, cs):
    ps, cs = list(ps), list(cs)
    chunks = [f'<section aria-labelledby="read-h"><h2 id="read-h">Reading the coasters in {E(name)}</h2>']
    buckets = []
    for label in ("Kiddie", "Family", "Thrill", "Extreme"):
        group = [c for c in cs if c["scale"] == label]
        if group:
            buckets.append(pl(len(group), label.lower() + " coaster"))
    wood = [c for c in cs if c["material"] == "Wood"]
    lau = [c for c in cs if launched(c)]
    inv = [c for c in cs if c["inversions"]]
    s = f"Taken together, the {len(ps)} parks below list {pl(len(cs), 'operating roller coaster')}."
    if buckets:
        s += " RCDB classes them as " + andlist(buckets) + "."
    mix = []
    if wood:
        mix.append(pl(len(wood), "is wooden", "are wooden"))
    if lau:
        mix.append(pl(len(lau), "has a launch in the model name", "have a launch in the model name"))
    if inv:
        mix.append(pl(len(inv), "goes upside down", "go upside down"))
    if mix:
        s += " " + andlist(mix).capitalize() + "."
    chunks.append(f"<p>{s}</p>")
    ver = [c for c in cs if c["hr"]]
    if ver:
        lo = min(ver, key=lambda c: hin(c["hr"]))
        hi = max(ver, key=lambda c: hin(c["hr"]))
        s = f'The lowest verified ride alone minimum in this set is {hs(lo["hr"])} on {alink(lo)}, and the highest is {hs(hi["hr"])} on {alink(hi)}.'
        for H in (42, 48, 54):
            ok = [c for c in cs if can(c, H)]
            s += f" A rider of {H} in ({cm(H)} cm) meets the ride alone minimum on {len(ok)} of the {len(cs)} coasters."
        chunks.append(f"<p>{s}</p>")
    lines = []
    for p in sorted(ps, key=lambda q: (-len(q["coasters"]), q["name"])):
        pc = p["coasters"]
        tall = max((c for c in pc if c["height"]), key=lambda c: c["height"], default=None)
        gent = min(pc, key=iscore)
        line = f'<a href="/parks/{p["slug"]}/">{E(p["name"])}</a> ({E(p["loc"])}) lists {pl(len(pc), "coaster")}'
        if tall:
            line += f", with {alink(tall)} the tallest at {ft(tall['height'])}"
        line += f". The gentlest by our order is {alink(gent)}"
        if gent["hr"]:
            line += f' ({hs(gent["hr"])} to ride alone)'
        line += "."
        lines.append(f"<li>{line}</li>")
    chunks.append("<ul>" + "".join(lines) + "</ul>")
    if len(cs) <= 16:
        sentences = []
        for c in sorted(cs, key=lambda c: (park_of(c)["name"].lower(), iscore(c))):
            bit = f'{alink(c)} at {E(park_of(c)["name"])} is '
            bit += ("a " + c["scale"].lower() + " coaster") if c["scale"] else "without an RCDB class"
            extra = []
            if c["height"]:
                extra.append(ft(c["height"]) + " tall")
            if c["speed"]:
                extra.append(mph(c["speed"]))
            if c["inversions"]:
                ninv = int(c["inversions"]) if float(c["inversions"]) == int(c["inversions"]) else c["inversions"]
                extra.append(pl(ninv, "inversion"))
            elif c["inversions"] == 0:
                extra.append("no inversions")
            if year(c):
                extra.append("opened " + year(c))
            if extra:
                bit += ", " + andlist(extra)
            if c["hr"]:
                bit += f', ride alone from {hs(c["hr"])}'
            else:
                bit += ", with no verified height rule"
            sentences.append(f"<li>{bit}.</li>")
        chunks.append("<h3>Each coaster in this set</h3><ul>" + "".join(sentences) + "</ul>")
    dated = [c for c in cs if c["opened"]]
    if len(dated) >= 2:
        old = min(dated, key=lambda c: c["opened"])
        new = max(dated, key=lambda c: c["opened"])
        if old is not new:
            chunks.append(f"<p>The earliest opening year among these coasters is {year(old)}, for {alink(old)}. The latest is {year(new)}, for {alink(new)}.</p>")
    mk = {}
    for c in cs:
        if c["make"]:
            mk[c["make"]] = mk.get(c["make"], 0) + 1
    if mk:
        name, k = max(mk.items(), key=lambda kv: (kv[1], kv[0]))
        if k >= 2:
            chunks.append(f"<p>The builder that appears most often in this set is {E(name)}, on {k} of the coasters. That is a count of credits in our list, not a judgement of the company.</p>")
    chunks.append(f"<p>This is not a complete census of {E(name)}. It is every operating coaster at the parks {BRAND} covers there. Smaller parks and traveling rides sit outside the list. For a yes or no on a height, use the coaster page, which links the official source, or the <a href=\"/height-checker/\">ride height checker</a>.</p></section>")
    return "".join(chunks)

# Original planning guides. Facts and counts come from PARKS. Explanations are the site's own.
# Exec'd inside build.py. build_longform() runs before the guides hub.

CONTENT_DATE = "2026-12-07"

def _words(fragment):
    text = re.sub(r"<[^>]+>", " ", fragment)
    text = html.unescape(text)
    return len(text.split())

def _article_words(path):
    fp = os.path.join(ROOT, path.strip("/"), "index.html")
    raw = open(fp, encoding="utf-8").read()
    m = re.search(r"<article\b.*?</article>", raw, re.S)
    text = re.sub(r"<[^>]+>", " ", m.group(0) if m else raw)
    text = html.unescape(text)
    return len(text.split())

def _park_link(p):
    return f'<a href="/parks/{p["slug"]}/">{E(p["name"])}</a>'

def _require(path, minimum=1200):
    n = _article_words(path)
    LONGFORM_WORDS.append((path, n))
    if n < minimum:
        raise SystemExit(f"{path} has {n} words, need {minimum}")

def _class_rows():
    rows = []
    for label in ("Kiddie", "Family", "Thrill", "Extreme"):
        cs = [c for c in ALL if c["scale"] == label]
        if not cs:
            continue
        hs_ = sorted(c["height"] for c in cs if c["height"])
        ss = sorted(c["speed"] for c in cs if c["speed"])
        hrs = sorted(hin(c["hr"]) for c in cs if c["hr"])
        inv = sum(1 for c in cs if c["inversions"])
        med = lambda xs: xs[len(xs) // 2] if xs else None
        rows.append((label, cs, med(hs_), med(ss), med(hrs), inv))
    return rows

def plan_day_guide():
    ruled = [c for c in ALL if c["hr"]]
    comp = [c for c in ruled if c["hr"].get("acc_min")]
    capped = [c for c in ruled if c["hr"].get("max")]
    metric_n = sum(1 for c in ruled if metric(c["hr"]))
    inch_n = len(ruled) - metric_n
    # richest inch park as the worked example
    def inch_rules(p):
        return [c for c in p["coasters"] if c["hr"] and not metric(c["hr"])]
    park = max(PARKS, key=lambda p: (len(inch_rules(p)), len(p["coasters"]), p["name"]))
    steps = []
    prev = []
    for H in (36, 42, 48, 54):
        ok = [c for c in park["coasters"] if can(c, H)]
        new = [c for c in ok if c not in prev]
        steps.append((H, ok, new))
        prev = ok
    step_html = ""
    for i, (H, ok, new) in enumerate(steps):
        bit = f"<p>At {H} in ({cm(H)} cm) the ride alone list at {_park_link(park)} has {len(ok)} coasters."
        if new:
            shown = andlist(alink(c) for c in new[:8])
            more = f", plus {len(new) - 8} more" if len(new) > 8 else ""
            if i == 0:
                bit += f" The rides are {shown}{more}."
            else:
                bit += f" Compared with {steps[i - 1][0]} in, the rides that join the list are {shown}{more}."
        else:
            bit += " Nothing new opens compared with the height below."
        still = [c for c in park["coasters"] if c["hr"] and not can(c, H) and not can_acc(c, H)]
        if still:
            nxt = min(still, key=lambda c: hin(c["hr"]))
            bit += f" The nearest ride still out of reach is {alink(nxt)} at {hs(nxt['hr'])}."
        bit += "</p>"
        step_html += bit
    # a metric park with several rules
    metric_parks = [p for p in PARKS if metric_park(p) and sum(1 for c in p["coasters"] if c["hr"]) >= 6]
    mp = max(metric_parks, key=lambda p: len(p["coasters"])) if metric_parks else None
    metric_html = ""
    if mp:
        lines = cm_lines(mp)[:5]
        bits = []
        for X in lines:
            a = [c for c in mp["coasters"] if can_cm(c, X)]
            bits.append(f"{X} cm opens {len(a)}")
        metric_html = (f"<p>The same method works where the park writes centimetres. {_park_link(mp)} publishes rules in centimetres. "
                       f"Moving up its own lines, {andlist(bits)}. The height checker compares your child with the centimetre figure, not with a rounded inch, so a child who is exactly on a line is tall enough.</p>")
    body = f'''<p class="answer">Plan the day from the height rules first. A roller coaster page can tell you the height, the speed and the number of inversions, but none of that matters if the person you are with is not allowed to board. Coaster Map treats the park's published minimum as the fact, and everything else as a way to choose among the rides that minimum allows.</p>
<p>A height rule is a rule of the park, measured by the park, at the entrance to the ride. Shoes, hair and posture change a borderline result. The number on our page is the number we read on the official source named on that coaster. It is not a promise that the measurement at the gate will match the one you took at home. If the two disagree, the gate wins. We would rather send you to the park's own page than invent a softer number.</p>
<p>Most rules are a single ride alone minimum. Some add a companion range: a shorter rider may board if a taller companion rides with them. Who counts as that companion is also a park rule. Some parks say an adult. Some say a minimum age. Some say a responsible person. Where the park states it, the coaster page quotes it. Where the park does not, we do not guess. A few rides, usually the small ones, also set a maximum. A rider over that maximum is turned away because the restraint is built for a range of bodies, not because of age.</p>
<p>Across {BRAND}, {len(ruled)} of {len(ALL)} coasters have a verified height rule. {len(comp)} of those also publish a companion range, and {len(capped)} publish a maximum. {inch_n} of the verified rules are in inches and {metric_n} are in centimetres. The unit is the park's unit. We show an approximate conversion so you can compare, and the checker does the comparison in the unit the park used.</p>
<h2>An order that keeps the day honest</h2>
<p>Start with the shortest person who wants to ride, not with the most famous coaster. Measure in the shoes they will wear, more than once, and write the number down in both inches and centimetres if you are crossing borders. Then open the <a href="/height-checker/">ride height checker</a> and the park page. The checker sorts one height across one park or across every park. The park page shows the same rules as a chart, including the companion column and any maximum.</p>
<p>Split the chart into three piles. The first pile is ride alone: the minimum is at or under the height you measured. The second pile is companion: the child is inside the published companion range and you, or another qualifying rider, will sit with them. The third pile is later: the minimum is above the child, and there is no companion range that covers them. Do not promote a ride from the third pile because it looks gentle, or because a similar ride at another park lets shorter children on. Similarity is not a rule.</p>
<p>Order the first pile from gentlest to most intense, using the intensity order on the park page. That order uses RCDB's class, then height, speed, inversions and launches. It is a reading of the numbers, not a review. A nervous rider usually does better if the first ride of the day is the gentlest one they are actually allowed to ride, not the one with the shortest queue. After that, step up. Leave the third pile visible. Children often want to see the ride they cannot take yet. Watching it is part of the day. It is not a failure of the plan.</p>
<p>Build a backup for every ride in the first pile. Rides close. Weather, maintenance and staffing are the park's to decide, and we do not publish operating status because it would be wrong by the time you travelled. A backup is another coaster already in the first or second pile, not a hope that the rule will be waived. Rules are not waived because a child is close, or because you have come a long way.</p>
<h2>A worked example: {_park_link(park)}</h2>
<p>{E(park["name"])} in {E(park["loc"])} is a useful example because {len(inch_rules(park))} of its coasters have a verified rule in inches, which is the fullest inch chart on {BRAND}. The steps below are that chart, read at four heights families actually ask about. Names link to the coaster pages, where the official source is cited. If the park changes a rule, the coaster page changes when we recheck that source. This guide does not freeze the number.</p>
{step_html}
{metric_html}
<h2>What this kind of plan will not do</h2>
<p>It will not tell you whether a ride is a good idea for a particular body. Height is not a medical clearance. Riders with a health concern should read the warnings the park posts and talk to a doctor. Our <a href="/guides/roller-coasters-and-health-conditions/">health conditions</a> page stays inside official rider rules and public guidance. It does not diagnose anyone.</p>
<p>It will not rank parks by how kind they are to children. A park with many low minimums has more rides for a shorter child. A park with high minimums can still be the right day for teenagers. The <a href="/guides/roller-coasters-for-42-inch-kids/">42 in guide</a>, the <a href="/guides/roller-coasters-for-48-inch-kids/">48 in guide</a> and the other height guides count those rides across every park we cover. The <a href="/guides/roller-coasters-kids-can-ride-with-an-adult/">companion guide</a> collects every published companion range. Use those when you are choosing a park. Use the park page when you have already chosen one.</p>
<p>It will not invent a height for a coaster we could not verify. Those rides sit in their own list on the park page and in the checker, marked as not verified. Ask the park. Do not treat a blank as permission, and do not treat a blank as a ban.</p>
{check_another_box()}
<p>The way these pages are edited, including what we refuse to add, is the <a href="/editorial-policy/">editorial policy</a>. The sources themselves are listed on <a href="/methodology/">sources and methods</a>.</p>'''
    faqs = [
        ("Where should I start if I only know my child's height?", "Enter it in the ride height checker and pick the park. Then read that park's height chart, which shows ride alone, companion and maximum in one table."),
        ("What if we are a little under the line?", "The published minimum is the line. Being close does not create an exception unless the park has printed a companion range that includes that height. See the guide on being close to the line."),
        ("Do you cover every ride at the park, or only coasters?", f"Coaster Map covers operating roller coasters listed by RCDB, {len(ALL)} of them at {len(PARKS)} parks. Flat rides and water rides are outside that list."),
        ("Why do some parks use centimetres?", "Because that is the unit on their official pages. We keep the official figure and show an inch conversion beside it. The checker compares in the park's unit."),
    ]
    path = "/guides/how-to-plan-a-park-day-around-height/"
    guide(path, f"Plan a Park Day Around Height Rules | {BRAND}",
          "How to plan a theme park day from official roller coaster height rules, with a worked park example and the companion and maximum columns explained.",
          "How to plan a park day around height rules", body, faqs, "Planning",
          "Turn a height chart into a ride order for the day.", None,
          [("/height-checker/", "Ride height checker", "Check"),
           ("/guides/roller-coasters-for-48-inch-kids/", "Coasters for 48 in riders", "48"),
           ("/guides/roller-coasters-kids-can-ride-with-an-adult/", "Ride with a companion", "With"),
           ("/guides/when-a-child-is-close-to-the-height-line/", "Close to the height line", "Line")],
          modified=CONTENT_DATE, published=CONTENT_DATE)
    _require(path)

def stats_guide():
    def med(xs):
        xs = sorted(x for x in xs if x)
        return xs[len(xs) // 2] if xs else None
    heights = [c["height"] for c in ALL if c["height"]]
    speeds = [c["speed"] for c in ALL if c["speed"]]
    lengths = [c["length"] for c in ALL if c["length"]]
    drops = [c["drop"] for c in ALL if c["drop"]]
    invs = [c["inversions"] for c in ALL if c["inversions"] is not None]
    angles = [c["angle"] for c in ALL if c["angle"]]
    gs = [c["gforce"] for c in ALL if c["gforce"]]
    hrs = [hin(c["hr"]) for c in ALL if c["hr"]]
    tall = max((c for c in ALL if c["height"]), key=lambda c: c["height"])
    fast = max((c for c in ALL if c["speed"]), key=lambda c: c["speed"])
    missing_h = sum(1 for c in ALL if not c["height"])
    missing_s = sum(1 for c in ALL if not c["speed"])
    missing_hr = sum(1 for c in ALL if not c["hr"])
    # a fully specified family coaster and the tallest, interpreted
    family = [c for c in ALL if c["scale"] == "Family" and c["height"] and c["speed"] and c["hr"] and c["inversions"] == 0]
    fam = min(family, key=lambda c: c["height"]) if family else None
    def walk(c, why):
        bits = [f"<p>{alink(c)} at {_park_link(park_of(c))} is the example for {why}."]
        figs = []
        if c["height"]:
            figs.append(f"{ft(c['height'])} tall, which is taller than {pct(c['height'], heights)}% of the coasters on {BRAND} that list a height")
        if c["speed"]:
            figs.append(f"{mph(c['speed'])}, faster than {pct(c['speed'], speeds)}% of those with a speed")
        if c["length"]:
            figs.append(f"{plen(c['length'])} of track")
        if c["drop"]:
            figs.append(f"a drop of {ft(c['drop'])}")
        if c["inversions"]:
            figs.append(pl(int(c["inversions"]), "inversion"))
        elif c["inversions"] == 0:
            figs.append("no inversions")
        if c["angle"]:
            figs.append(f"a steepest angle of {c['angle']}°")
        if c["gforce"]:
            figs.append(f"a listed peak of {c['gforce']} g")
        bits.append("Read together: " + andlist(figs) + ".")
        if c["hr"]:
            bits.append(f"The height rule is separate from all of that. Ride alone starts at {hs(c['hr'])}. A tall structure does not set the minimum, and a low minimum does not make the structure small.")
        if c["make"]:
            bits.append(f"RCDB names {E(c['make'])} as the builder" + (f" and {E(c['model'])} as the model." if c["model"] and "Custom" not in c["model"] else "."))
        if year(c):
            bits.append(f"The opening year on RCDB is {year(c)}, which we treat as the first opening, not as a promise about later rebuilds.")
        bits.append("</p>")
        return " ".join(bits)
    # spread of one stat: height buckets
    bands = [(0, 50, "under 50 ft"), (50, 100, "50 to 99 ft"), (100, 200, "100 to 199 ft"), (200, 10000, "200 ft and taller")]
    band_bits = []
    for lo, hi, label in bands:
        n = sum(1 for h in heights if lo <= h < hi)
        band_bits.append(f"{n} are {label}")
    body = f'''<p class="answer">A coaster stat line is a description of the structure and the published ride, not a description of how you will feel. Height, drop, speed, length, inversions, angle and g-force each answer a different question. Reading them as one blob, or treating the biggest number as the whole story, is how people queue for the wrong ride.</p>
<p>Every figure on a coaster page that is not a height rule comes from that ride's RCDB entry, and the page links it. If RCDB does not list a number, we print nothing. On this site, {missing_h} coasters have no structure height, {missing_s} have no top speed, and {missing_hr} have no verified height rule. Those blanks are part of the record. Filling them from a video, a fan site or a similar model would make the table look complete and make it false.</p>
<h2>What each number is</h2>
<p>Height is the structure's highest point, in feet on RCDB. It is not always the length of the first drop. A coaster built down a hillside, or into a trench, can drop farther than its height. Drop, when RCDB lists one, is that fall. Among the {len(heights)} coasters here with a height, the middle value is {ft(med(heights))}. Among the {len(drops)} with a drop, the middle value is {ft(med(drops))}. The middle is a typical ride in this dataset, not a world average. We do not cover every coaster on earth.</p>
<p>Top speed is the fastest speed RCDB lists, in miles an hour. The middle of the {len(speeds)} speeds we have is {mph(med(speeds))}. Speed is not the same as pace. A launched coaster reaches its number in a short burst. A lift hill coaster spends a long time climbing before it spends the speed. Our launch pages only call a ride launched when the model name says so. A ride can accelerate hard without that word in the model, and we will not pretend otherwise.</p>
<p>Length is how much track RCDB lists, not how long you are on the ride. A long, low coaster can take more time than a tall, compact one. The middle length, where we have one, is {plen(med(lengths))}, across {len(lengths)} coasters. Inversions are the count of times the rider goes upside down. Zero is a real number. {sum(1 for v in invs if v == 0)} coasters in the set have none, and {sum(1 for v in invs if v)} have at least one. The middle inversion count is {med(invs)}.</p>
<p>The steepest angle is the largest drop angle RCDB lists, in degrees. Past 90 means beyond vertical, so the train tips past straight down. {sum(1 for a in angles if a > 90)} coasters in our set are listed past vertical, out of {len(angles)} with an angle at all. G-force, where it is listed, is a peak, not a constant. The middle of the {len(gs)} listed peaks is {med(gs)} g. A missing g-force is common. It does not mean the ride is gentle.</p>
<p>The height requirement is not an RCDB stat. It is the park's rule, from the official source linked on the page. The middle ride alone minimum, converted to inches so parks can be compared, is about {_n(med(hrs))} in across {len(hrs)} verified rules. A metric park's own page still shows centimetres first. Opening year is the year of the date RCDB gives. Manufacturer and model are the credits RCDB gives. Map position is the coordinate RCDB gives, drawn on an OpenStreetMap base. Pins are approximate.</p>
<h2>How the numbers sit in this dataset</h2>
<p>Of the coasters with a listed height, {andlist(band_bits)}. A 200 ft coaster is unusual in this set. A 50 ft coaster is not a toy by default. Class, which RCDB assigns as kiddie, family, thrill or extreme, carries more of the "how hard is it" question than height alone. Our intensity order uses class first for that reason. You can disagree with the feeling and still use the order, because you can see the inputs.</p>
<p>{walk(tall, "a coaster at the top of the height list")}</p>
{walk(fam, "a small family coaster with a full stat line and no inversions") if fam else ""}
<h2>A way to read a page without getting lost</h2>
<p>Read the height rule before the records. If the rider does not meet it, the rest is someone else's ride. Then read height and speed together, then inversions, then whether anything is missing. A page with height, speed, length and a rule is a solid page. A page missing half of those is still honest. Compare two rides on the fields both of them have, and say so when you are skipping a field. The <a href="/guides/roller-coaster-glossary/">glossary</a> defines the words. The <a href="/guides/tallest-roller-coasters/">tallest</a> and <a href="/guides/fastest-roller-coasters/">fastest</a> lists are the same numbers, sorted. They are records inside {BRAND}, and the world record page is labelled separately because those figures were checked against RCDB's record table.</p>
<p>Do not add a number you remember from a visit. Memory is how stat lines get corrupted. If you think a figure is wrong, the correction path is the <a href="/contact/">contact form</a> plus the RCDB entry or the official park page. We change a statistic when the source changes, not when a recollection is confident.</p>
<p>Seat advice elsewhere on the site is general, based on where forces tend to be stronger, and it is labelled as guidance rather than a park rule. It is not a sixth statistic. Neither is "scary". Scary is a person. The numbers are the ride.</p>'''
    faqs = [
        ("Where do the speeds and heights come from?", "From each coaster's RCDB entry, linked on the coaster page. Height requirements come from the park, not from RCDB."),
        ("What does n/a mean in a table?", "RCDB lists no figure for that field, or we have not verified a height rule. It does not mean zero."),
        ("Is the tallest coaster the most intense?", "Not by our order. Class comes first, then height, speed, inversions and launches. A shorter launched coaster with inversions can outrank a taller coaster with none."),
        ("Why convert metres and kilometres?", "RCDB's figures on these pages are in feet and miles an hour. We show a metric equivalent in guides so a reader who thinks in metres can follow. The park's own height rule stays in the park's unit."),
    ]
    path = "/guides/how-to-read-roller-coaster-statistics/"
    guide(path, f"How to Read Roller Coaster Statistics | {BRAND}",
          "What height, drop, speed, length, inversions, angle and g-force mean on a coaster page, and what a missing number means.",
          "How to read roller coaster statistics", body, faqs, "Planning",
          "What each number on a coaster page does and does not say.", None,
          [("/guides/roller-coaster-glossary/", "Roller coaster glossary", "Terms"),
           ("/guides/tallest-roller-coasters/", "Tallest roller coasters", "Tall"),
           ("/guides/fastest-roller-coasters/", "Fastest roller coasters", "Fast"),
           ("/methodology/", "Sources and methods", "How")],
          modified=CONTENT_DATE, published=CONTENT_DATE)
    _require(path)

def wood_steel_guide():
    wood = [c for c in ALL if c["material"] == "Wood"]
    steel = [c for c in ALL if c["material"] == "Steel"]
    hybrid = [c for c in ALL if "Hybrid" in c["tags"]]
    other = [c for c in ALL if c not in wood and c not in steel]
    def med(cs, key):
        xs = sorted(c[key] for c in cs if c[key])
        return xs[len(xs) // 2] if xs else None
    def inv_share(cs):
        known = [c for c in cs if c["inversions"] is not None]
        if not known:
            return 0, 0
        return sum(1 for c in known if c["inversions"]), len(known)
    wi, wn = inv_share(wood)
    si, sn = inv_share(steel)
    # parks with the most wood
    parks = sorted(PARKS, key=lambda p: -sum(1 for c in p["coasters"] if c["material"] == "Wood"))
    top = [p for p in parks if any(c["material"] == "Wood" for c in p["coasters"])][:8]
    top_html = "".join(
        f"<li>{_park_link(p)}: {sum(1 for c in p['coasters'] if c['material']=='Wood')} wooden, out of {len(p['coasters'])} coasters. "
        + andlist(alink(c) for c in [c for c in p["coasters"] if c["material"] == "Wood"][:4])
        + ".</li>" for p in top)
    tall_w = max((c for c in wood if c["height"]), key=lambda c: c["height"], default=None)
    short_w = min((c for c in wood if c["height"]), key=lambda c: c["height"], default=None)
    tall_s = max((c for c in steel if c["height"]), key=lambda c: c["height"], default=None)
    # height rules
    def med_hr(cs):
        xs = sorted(hin(c["hr"]) for c in cs if c["hr"])
        return xs[len(xs) // 2] if xs else None
    body = f'''<p class="answer">Wooden or steel is a question about the track and the feel people associate with it, not a question about which one is better. On {BRAND}, {len(wood)} coasters are listed as wood and {len(steel)} as steel{f", and {len(other)} have neither tag" if other else ""}. {len(hybrid)} are tagged hybrid, which RCDB uses for rides that mix a wooden style structure with steel rail, or replace an older wooden track with a steel system. The choice between them should follow the rider, the height rule and the actual stats, not the material alone.</p>
<p>A wooden coaster runs on laminated wood with a steel running surface for the wheels. The structure is often wood too, though not always. Riders describe the result as loose: side to side movement in the turns, a louder ride, and hills that pop you out of the seat. That description is the usual account of the type. It is not a measurement we take on each ride. What we can measure from the record is size, speed, inversions and the height rule. The feeling words stay in the type explainer, where they are labelled as a description of the type rather than a review of one ride.</p>
<p>A steel coaster runs on steel track. Steel is what makes most inversions possible, and it is also what most family and kiddie coasters are built from. Steel is not a synonym for intense. In this dataset the median listed height is {ft(med(wood, "height")) or "not available"} for wood and {ft(med(steel, "height")) or "not available"} for steel. The median top speed is {mph(med(wood, "speed")) or "not available"} for wood and {mph(med(steel, "speed")) or "not available"} for steel. Wood is not the small one and steel is not the big one. The distributions overlap.</p>
<p>Inversions are where the materials separate more cleanly. Of the wooden coasters with an inversion count, {wi} of {wn} go upside down. Of the steel coasters with a count, {si} of {sn} do. A rider who wants airtime and no inversions will find that combination more often on wood, and also on steel hypercoasters, which are tall steel rides built for hills rather than loops. A rider who wants to go upside down is almost always looking at steel. Hybrid rides are the exception RCDB bothers to tag, and they are listed on the <a href="/guides/what-is-a-hybrid-roller-coaster/">hybrid explainer</a>.</p>
<p>Height rules do not follow the material in a simple way. The median ride alone minimum is about {_n(med_hr(wood))} in on wooden coasters that have a verified rule, and about {_n(med_hr(steel))} in on steel. Read the ride, not the lumber. A wooden family coaster can sit next to a wooden thrill coaster with a much higher minimum. The park page is where those two numbers live side by side.</p>
<h2>Parks where wood is a real part of the list</h2>
<p>These are the parks on {BRAND} with the most wooden coasters in our operating list. A park can be famous for one wooden coaster and still sit lower, because this is a count, not a reputation.</p>
<ul>{top_html}</ul>
<h2>Using the ends of the list</h2>
<p>{f"The tallest wooden coaster we list is {alink(tall_w)} at {_park_link(park_of(tall_w))}, {ft(tall_w['height'])}." if tall_w else ""} {f"The shortest wooden coaster with a listed height is {alink(short_w)} at {_park_link(park_of(short_w))}, {ft(short_w['height'])}." if short_w else ""} The distance between those two is the reason "wooden" cannot be your only filter. {f"The tallest steel coaster we list is {alink(tall_s)} at {_park_link(park_of(tall_s))}, {ft(tall_s['height'])}." if tall_s else ""} If you want the tallest ride of the day, material is the wrong first question. If you want the sound and the give of wood, or you want to avoid it, material is the right first question, and the height rule is the second.</p>
<p>Hybrids matter if you like the idea of a wooden coaster and dislike the rougher rides. The tag is RCDB's, and the <a href="/guides/what-is-a-hybrid-roller-coaster/">hybrid page</a> lists every one we cover. Do not assume a hybrid is mild. Some of the tallest rides in the dataset carry that tag. Read the height and the inversions the same way you would for any other coaster.</p>
<h2>How to choose on a park day</h2>
<p>If the group includes someone who dislikes jolts, do not schedule three wooden coasters in a row just because they are next to each other on the map. Alternate, or put the wooden ride where a sore neck will not spoil the next hour. If the group includes someone who wants inversions, a wooden coaster will usually not be that ride. Say so before you queue, using the inversion count, which is a number, rather than a speech about courage.</p>
<p>If you are comparing two parks, count the wooden coasters, then count how many of them a given height can ride. A park with four wooden coasters and a 48 in minimum on all of them is a different day from a park with four wooden coasters that start at 42 in. The park pages have both facts. The <a href="/guides/what-is-a-wooden-roller-coaster/">wooden type page</a> collects the rides. This guide is the decision in front of that list.</p>
<p>We do not publish a roughness score. Nobody has measured every ride with the same instrument and given us the file. Calling one wooden coaster "too rough" and another "glass smooth" from memory would be a review, and these pages are not reviews. Riders who need that kind of report should treat our material tag as the start of the question, not the end.</p>'''
    faqs = [
        ("Are wooden roller coasters rougher than steel?", "Riders usually say so, because wood flexes and the track is jointed. We do not publish a roughness number. Use the material tag, then the height, speed and inversion count, which we do have."),
        ("Do wooden coasters go upside down?", f"Rarely in this dataset. {wi} of {wn} wooden coasters with an inversion count go upside down. Most inversions are on steel coasters."),
        ("What is a hybrid coaster?", f"RCDB's tag for a ride that combines wooden structure and steel rail, or a wooden ride whose track was replaced with steel. We list {len(hybrid)} of them."),
        ("Which park has the most wooden coasters here?", f"Of the parks on {BRAND}, {top[0]['name']} has the most in our list, with {sum(1 for c in top[0]['coasters'] if c['material']=='Wood')}."),
    ]
    path = "/guides/wooden-and-steel-roller-coasters/"
    guide(path, f"Wooden and Steel Roller Coasters Compared | {BRAND}",
          "How wooden, steel and hybrid coasters differ in this dataset: counts, height, speed, inversions and height rules, and how to choose.",
          "Wooden and steel roller coasters, compared", body, faqs, "Planning",
          "How to choose between wood and steel using the record, not a slogan.", None,
          [("/guides/what-is-a-wooden-roller-coaster/", "What is a wooden coaster?", "Wood"),
           ("/guides/what-is-a-hybrid-roller-coaster/", "What is a hybrid coaster?", "Hybrid"),
           ("/guides/how-to-compare-theme-parks/", "How to compare two parks", "Parks"),
           ("/guides/roller-coaster-types/", "All coaster types", "Types")],
          modified=CONTENT_DATE, published=CONTENT_DATE)
    _require(path)

def children_guide():
    kiddie = [c for c in ALL if c["scale"] == "Kiddie"]
    family = [c for c in ALL if c["scale"] == "Family"]
    comp = [c for c in ALL if c["hr"] and c["hr"].get("acc_min")]
    capped = [c for c in ALL if c["hr"] and c["hr"].get("max")]
    # park with the most companion rules
    def ncomp(p):
        return sum(1 for c in p["coasters"] if c["hr"] and c["hr"].get("acc_min"))
    rich = max(PARKS, key=lambda p: (ncomp(p), len(p["coasters"])))
    comp_cs = [c for c in rich["coasters"] if c["hr"] and c["hr"].get("acc_min")]
    comp_cs = sorted(comp_cs, key=lambda c: hin(c["hr"], "acc_min"))
    comp_list = "".join(f"<li>{alink(c)}: {rngs(c['hr'])} with a companion, {hshort(c['hr'])} alone.</li>" for c in comp_cs[:12])
    # a small resort park for the split-sibling case
    mk = next(p for p in PARKS if p["slug"] == "magic-kingdom")
    mk_lines = []
    for c in sorted(mk["coasters"], key=iscore):
        rule = hs(c["hr"]) if c["hr"] else "height rule not verified"
        mk_lines.append(f"<li>{alink(c)}: {E(c['scale'] or 'no class')}, ride alone {rule}.</li>")
    # maximums that affect adults
    adult_caps = [c for c in capped if c["scale"] in ("Kiddie", "Family")]
    cap_list = "".join(f"<li>{alink(c)} at {_park_link(park_of(c))}: maximum {hs(c['hr'], 'max')}, ride alone {hs(c['hr'])}.</li>" for c in sorted(adult_caps, key=lambda c: hin(c["hr"], "max"))[:8])
    body = f'''<p class="answer">Riding with children is a height problem, a pacing problem and a group problem. The height problem has an official answer: the park's minimum, any companion range, and any maximum. The pacing problem is which of the allowed rides comes first. The group problem is that two children in the same family often qualify for different rides. Coaster Map can sort the first two from the published numbers. The third is a decision you make with those numbers in front of you.</p>
<p>We list {len(kiddie)} coasters RCDB classes as kiddie and {len(family)} it classes as family, out of {len(ALL)}. Those words are RCDB's. A family coaster is not automatically appropriate for every child, because the height rule can still be 48 in or higher, and a few family coasters have inversions. A kiddie coaster is not automatically a place an adult can ride along, because {len(adult_caps)} kiddie or family coasters in our set publish a maximum height. The class is a hint. The rule on the coaster page is the rule.</p>
<h2>One child, one height</h2>
<p>Measure, then use the <a href="/height-checker/">height checker</a>. Keep the result in three columns: ride alone, with a companion, and not yet. {len(comp)} coasters on the site publish a companion range. That is the only place a shorter child boards with you. On every other coaster, your presence does not change the minimum. Standing next to them in the queue does not count. The companion has to be the rider the park described, in the seat the park requires.</p>
<p>Put the ride alone column in our intensity order before you walk anywhere. The gentlest allowed ride is the right first coaster for a child who has never ridden, even if a louder ride has a shorter wait. Our <a href="/guides/best-first-roller-coasters/">first coaster guide</a> is the longer version of that advice. This page is about the shape of a day with children, not about a single "best" ride.</p>
<p>Tell the child the third column out loud. The ride they cannot take is easier to walk past if it was named before you arrived. The park page lists it with the minimum attached, so you are reading a rule rather than inventing a no. Children argue with a parent's mood. They have a harder time arguing with a posted number that matches the sign.</p>
<h2>Two children, two heights</h2>
<p>If both children must ride everything together, the plan is the shorter child's plan. Any ride the shorter child cannot ride alone, and cannot ride with a companion, is off the shared list. The taller child can ride those during a split, with the other adult, or not at all. Decide which before you are at the entrance. A split needs two adults, or one adult and a child who is allowed to ride without the other. Do not assume an older sibling counts as the companion. Read the park's wording on that coaster's page.</p>
<p>Magic Kingdom is a small, clear case because the coaster list is short enough to hold in your head. It is one of four Walt Disney World parks on this site, and it is not the whole resort.</p>
<ul>{"".join(mk_lines)}</ul>
<p>A family that can ride all of those together is a family whose shortest rider meets the highest minimum on that list. A family whose shortest rider meets only the lowest minimum has a shorter shared list, and the other rides become the split. The same arithmetic works at a park with 15 coasters. It is just harder to do in your head, which is why the checker exists.</p>
<h2>Companion ranges, in one park</h2>
<p>{E(rich["name"])} has {len(comp_cs)} coasters with a published companion range, the most of any park we cover. The ranges below are the park's figures, in the park's unit. They show the gap between "with a companion" and "alone". A child inside the gap rides only with the companion. A child under the bottom of the gap does not ride. A child at or above the ride alone number does not need anyone.</p>
<ul>{comp_list}</ul>
<p>The full set, every park, is the <a href="/guides/roller-coasters-kids-can-ride-with-an-adult/">companion guide</a>. If a favourite ride is missing from it, the park did not publish a companion rule that we could verify, and the ride alone minimum applies to everyone.</p>
<h2>Maximums, and the adult who wanted to ride along</h2>
<p>A maximum removes people from a ride just as a minimum does. On small coasters the person removed is often the parent. These are kiddie and family coasters in our set with a published maximum, the lowest maximums first:</p>
<ul>{cap_list}</ul>
<p>More of them, including the reasoning parks give, is on <a href="/guides/can-you-be-too-tall-for-a-roller-coaster/">can you be too tall</a>. If you wanted to sit with a small child, check the maximum before you promise it. The promise is the column, not the intention.</p>
<h2>Pacing, without a timetable we do not have</h2>
<p>We do not publish wait times, show times or what is closed on a given morning. Those are the park's, and they move. What you can plan from our pages is the order, not the clock. Ride the gentlest allowed coaster before a louder one. Do not stack every inversion back to back if someone in the group is unsure. Leave room to stop. A day that completes the shared list is a successful day even if the headline coaster was in the third column.</p>
<p>Watch a train before you board, especially with a first timer. The restraint, the height board and the ride operator are the authorities in that moment. Our page is the homework. It is not the gate.</p>'''
    faqs = [
        ("Can I ride with my child if they are under the height requirement?", f"Only on the {len(comp)} coasters where the park publishes a companion range, and only inside that range, with the companion the park describes. On every other coaster the minimum applies to each rider."),
        ("What if my children are different heights?", "Plan the shared rides from the shorter child. The taller child can take the other rides in a split if an adult or a qualifying companion can go with them. Read each ride's companion wording before you assume a sibling qualifies."),
        ("Are kiddie coasters always open to adults?", f"No. {len(adult_caps)} kiddie or family coasters in our set publish a maximum height. Check that column before an adult promises to ride along."),
        ("Which guide lists every ride for a specific height?", "The height guides for 36, 40, 42, 44, 46, 48 and 54 in, plus the checker for any other height, including centimetres."),
    ]
    path = "/guides/riding-roller-coasters-with-children/"
    guide(path, f"Riding Roller Coasters with Children | {BRAND}",
          "How to plan coaster rides with children using ride alone rules, companion ranges and maximums, including a short park you can hold in your head.",
          "Riding roller coasters with children", body, faqs, "Planning",
          "Shared rides, splits, companion ranges and maximums.", None,
          [("/height-checker/", "Ride height checker", "Check"),
           ("/guides/best-first-roller-coasters/", "Best first roller coasters", "1st"),
           ("/guides/roller-coasters-kids-can-ride-with-an-adult/", "Companion rules", "With"),
           ("/guides/how-to-plan-a-park-day-around-height/", "Plan a day around height", "Plan")],
          modified=CONTENT_DATE, published=CONTENT_DATE)
    _require(path)

def classes_guide():
    rows = _class_rows()
    blocks = ""
    for label, cs, mh, ms, mhr, inv in rows:
        tall = max((c for c in cs if c["height"]), key=lambda c: c["height"], default=None)
        short = min((c for c in cs if c["height"]), key=lambda c: c["height"], default=None)
        # a coaster near the median height
        mid = None
        if mh:
            mid = min((c for c in cs if c["height"]), key=lambda c: abs(c["height"] - mh))
        blocks += f"<h2>{E(label)}</h2>"
        blocks += (f"<p>RCDB classes {len(cs)} coasters on {BRAND} as {label.lower()}. "
                   f"{inv} of them go upside down. "
                   + (f"The middle listed height is {ft(mh)}. " if mh else "")
                   + (f"The middle listed speed is {mph(ms)}. " if ms else "")
                   + (f"The middle ride alone minimum, among those with a verified rule, is about {_n(mhr)} in. " if mhr else "")
                   + "</p>")
        if short and tall:
            blocks += (f"<p>The shortest listed {label.lower()} coaster is {alink(short)} at {_park_link(park_of(short))}, {ft(short['height'])}"
                       + (f", ride alone {hs(short['hr'])}" if short["hr"] else ", with no verified height rule")
                       + f". The tallest is {alink(tall)} at {_park_link(park_of(tall))}, {ft(tall['height'])}"
                       + (f", ride alone {hs(tall['hr'])}" if tall["hr"] else "")
                       + ". "
                       + (f"A ride near the middle height is {alink(mid)} at {_park_link(park_of(mid))}, {ft(mid['height'])}." if mid and mid not in (short, tall) else "")
                       + " The gap between the shortest and the tallest is why the class is a bucket, not a promise that two rides will feel alike.</p>")
    none = [c for c in ALL if not c["scale"]]
    body = f'''<p class="answer">Kiddie, family, thrill and extreme are RCDB's classes, not ours and not a park's slogan. We use them as the first cut in the intensity order because a class is a human judgement about the ride's role, and the raw numbers alone will call a tall family coaster "bigger" than a short invert that hits much harder. The class corrects that. The numbers then sort rides inside the class.</p>
<p>You will see the class on every coaster page that has one, and in the intensity list on the park page. When we say a ride is extreme, we mean RCDB says so. When we say it is number 1 at its park, we mean it came out first after class, height, speed, inversions, launches and beyond vertical drops were applied, in that spirit. The exact weights live in the way the order is built, and two rides with the same class and close numbers can swap places without either page becoming "wrong". The order is a reading aid. It is not a trophy.</p>
<p>{len(none)} coasters have no class in our data. They still appear on their park pages. They sit in the intensity order using height as a fallback, and the page does not pretend RCDB named a class. Do not upgrade them in your head to thrill or extreme because the structure looks big.</p>
{blocks}
<h2>How to use the classes with children and with nervous riders</h2>
<p>Kiddie and family are where a first visit should start, after the height rule says yes. Thrill is the broad middle: real coasters, sometimes with inversions, sometimes without. Extreme is RCDB's top bucket. It is not a moral category and it is not a dare. A rider who wants no inversions should filter those out even inside extreme, because the class does not mean "no inversions". The counts above show that inversions show up in more than one class.</p>
<p>Parks sometimes print their own 1 to 5 thrill number. Where we have that from an official page, the coaster table says so, in a separate column. Do not mix it up with RCDB's four classes. They are different systems. We do not average them into a single score.</p>
<h2>What the class cannot tell you</h2>
<p>It cannot tell you that you will like the ride. It cannot tell you the ride is open, that the restraint will be comfortable, or that a person with a health condition should board. It cannot tell you the height rule. Two extreme coasters can have different minimums. Two family coasters can too. Class narrows the field. The coaster page finishes the job.</p>
<p>If you want the feeling words that go with inversions, launches, wood and the rest, use the <a href="/guides/roller-coaster-types/">type explainers</a>. If you want the order at one park, open that park. If you want the method this sits inside, read the <a href="/editorial-policy/">editorial policy</a>. We will not relabel a ride because readers wish it were scarier, or gentler, than the class RCDB gave it.</p>'''
    faqs = [
        ("Who assigns kiddie, family, thrill and extreme?", "RCDB does. Coaster Map repeats that class and uses it as the first input to the intensity order. We do not run a separate panel."),
        ("Is extreme the same as scary?", "No. Extreme is a class. Scary is a person's reaction. The class tells you RCDB put the ride in its top bucket. It does not tell you how you will feel."),
        ("Why can a shorter coaster outrank a taller one?", "Because class is applied before height. A short extreme coaster outranks a tall family coaster in our order. Inside one class, height, speed, inversions and launches break the ties."),
        ("What if a coaster has no class?", f"{len(none)} coasters in our data have none. They stay on the park page, and the order falls back to height. We do not invent a class."),
    ]
    path = "/guides/roller-coaster-intensity-classes/"
    guide(path, f"Roller Coaster Intensity Classes Explained | {BRAND}",
          "What RCDB's kiddie, family, thrill and extreme classes mean, with the height, speed and inversion picture of each class on Coaster Map.",
          "What kiddie, family, thrill and extreme mean", body, faqs, "Planning",
          "RCDB's four classes, with the numbers behind each one.", None,
          [("/guides/most-intense-roller-coasters/", "Most intense roller coasters", "Intense"),
           ("/guides/best-first-roller-coasters/", "Best first roller coasters", "1st"),
           ("/guides/how-to-read-roller-coaster-statistics/", "How to read the statistics", "Stats"),
           ("/guides/roller-coaster-types/", "Coaster types", "Types")],
          modified=CONTENT_DATE, published=CONTENT_DATE)
    _require(path)

def compare_guide():
    def find(slug):
        return next(p for p in PARKS if p["slug"] == slug)
    pairs = [(find("cedar-point"), find("kings-island"), "two large Ohio parks"),
             (find("magic-kingdom"), find("epcot"), "two parks in the same resort with very different lists")]
    def summary(p):
        cs = p["coasters"]
        ver = [c for c in cs if c["hr"]]
        tall = max((c for c in cs if c["height"]), key=lambda c: c["height"], default=None)
        fast = max((c for c in cs if c["speed"]), key=lambda c: c["speed"], default=None)
        old = min((c for c in cs if c["opened"]), key=lambda c: c["opened"], default=None)
        inv = sum(1 for c in cs if c["inversions"])
        wood = sum(1 for c in cs if c["material"] == "Wood")
        alone48 = sum(1 for c in cs if can(c, 48))
        lo = min(ver, key=lambda c: hin(c["hr"])) if ver else None
        hi = max(ver, key=lambda c: hin(c["hr"])) if ver else None
        parts = [f"{_park_link(p)} in {E(p['loc'])} lists {pl(len(cs), 'coaster')}."]
        if tall:
            parts.append(f"The tallest listed is {alink(tall)} at {ft(tall['height'])}.")
        if fast:
            parts.append(f"The fastest listed is {alink(fast)} at {mph(fast['speed'])}.")
        if lo and hi:
            if lo is hi:
                parts.append(f"The verified ride alone minimum is {hs(lo['hr'])} on {alink(lo)}.")
            else:
                parts.append(f"Ride alone minimums run from {hs(lo['hr'])} on {alink(lo)} to {hs(hi['hr'])} on {alink(hi)}.")
        parts.append(f"A rider of 48 in ({cm(48)} cm) meets the ride alone minimum on {alone48} of them.")
        parts.append(f"{inv} go upside down and {wood} are wooden.")
        if old:
            parts.append(f"The earliest opening year on the list is {year(old)}, for {alink(old)}.")
        return " ".join(parts)
    pair_html = ""
    for a, b, why in pairs:
        pair_html += f"<h2>{E(a['name'])} and {E(b['name'])}</h2>"
        pair_html += f"<p>This pair is here because they are {why}. The paragraphs use only our list.</p>"
        pair_html += f"<p>{summary(a)}</p><p>{summary(b)}</p>"
        na, nb = len(a["coasters"]), len(b["coasters"])
        if na != nb:
            more, less = (a, b) if na > nb else (b, a)
            pair_html += f"<p>On count alone, {_park_link(more)} is the longer coaster day, {len(more['coasters'])} against {len(less['coasters'])}. Count is not quality. It is how many operating coasters RCDB lists, including the small ones. A short list can still hold the one ride someone came to see. A long list can still have a high minimum on the rides they hoped to share with a child.</p>"
        a48 = sum(1 for c in a["coasters"] if can(c, 48))
        b48 = sum(1 for c in b["coasters"] if can(c, 48))
        if a48 != b48:
            winner = a if a48 > b48 else b
            pair_html += f"<p>For a rider of 48 in, {E(winner['name'])} offers more ride alone choices in our chart, {max(a48, b48)} against {min(a48, b48)}. That comparison ignores rides with no verified rule. A blank is not a yes.</p>"
    body = f'''<p class="answer">Compare parks on the facts you can check again: how many operating coasters we list, how tall and how fast the top of the list is, how wide the height rules run, how many rides a chosen height can take, how many go upside down, how many are wooden, and how old the oldest listed coaster is. Ignore atmosphere, food, shows and price. We do not publish those, and borrowing them from memory would turn a comparison into an advertisement.</p>
<p>Use the same fields for both parks. If one ride has no listed speed, do not treat it as slow. If one park has a coaster with no verified height rule, leave it out of the "can a child ride" count and say you left it out. The park pages already separate unverified rides. A fair comparison copies that honesty.</p>
<h2>The fields, in the order they earn their place</h2>
<p>Start with the height that matters for your group. Two parks with similar fame and very different 48 in counts are not the same day. Then look at the minimum on the ride you most want. A park can have fifteen coasters and still lock the famous one behind a height you do not have. Then look at inversions and material, because those decide whether the day is loops, airtime, or both. Count comes after that. A larger count means more backup rides when something is closed. It does not mean you will ride them all, and we will not pretend to know the waits.</p>
<p>Opening year is context, not a score. An older coaster is not a worse coaster. It does tell you the list was not built in a single season. The earliest year on the park page is the earliest RCDB date among the operating coasters, not the year the park opened. We do not turn a coaster date into a park history we have not sourced.</p>
<p>Group tables on the park pages compare parks that share an operator in our data, with coaster counts and how many rides clear 42 in and 48 in. Use them when you are splitting a holiday across one company's gates. Use the method on this page when the two parks are not in the same table.</p>
{pair_html}
<h2>Do this for any two parks</h2>
<p>Open both park pages. Write down, for each, the number of coasters, the tallest listed ride and its height, the fastest listed ride and its speed, the lowest and highest ride alone minimums, the number of rides a 42 in rider and a 48 in rider can take alone, the number of inversions in the whole list, and the number of wooden coasters. You do not need a spreadsheet. You need the same seven lines for both, and the discipline to leave a line blank when the page is blank.</p>
<p>Then write one sentence that starts with the person you are travelling with. "The shorter child can ride more coasters at the first park" is a conclusion the numbers can support. "The second park is more fun" is not. Fun was never in the table.</p>
<p>The <a href="/guides/theme-parks-with-the-most-roller-coasters/">parks with the most coasters</a> ranking is the count field, sorted, with the 48 in column beside it. The <a href="/guides/how-to-plan-a-park-day-around-height/">height planning guide</a> is what you do after you pick the park. The <a href="/editorial-policy/">editorial policy</a> is why a comparison on this site will not grow a paragraph about which park "feels" better.</p>'''
    faqs = [
        ("What is a fair way to compare two theme parks' coasters?", "Use the same fields for both: count, tallest, fastest, height rule range, how many rides a chosen height can take, inversions, wooden coasters, and the earliest opening year. Leave a field blank when the source is blank."),
        ("Does more coasters mean a better park?", "It means a longer list of operating coasters on RCDB. It includes kiddie coasters. It is not a quality score, and it says nothing about shows, price or crowds."),
        ("Can I compare a park in the United States with a park that uses centimetres?", "Yes. The ride alone counts at 42 in and 48 in on this site are converted for the comparison. The park page still shows the official unit, and the checker enforces the rule in that unit."),
        ("Where are the operator comparisons?", "On each park page, when we cover more than one park in that operator group. The table shows coaster counts and how many rides clear 42 in and 48 in."),
    ]
    path = "/guides/how-to-compare-theme-parks/"
    guide(path, f"How to Compare Theme Parks by Coasters | {BRAND}",
          "A fair way to compare two parks' roller coasters using counts, height rules, inversions and the record, with two worked pairs.",
          "How to compare two parks by their coasters", body, faqs, "Planning",
          "Seven facts, the same ones for both parks, and nothing about vibes.", None,
          [("/guides/theme-parks-with-the-most-roller-coasters/", "Parks with the most coasters", "Most"),
           ("/guides/how-to-plan-a-park-day-around-height/", "Plan a day around height", "Plan"),
           ("/parks/", "All park guides", "Parks"),
           ("/guides/wooden-and-steel-roller-coasters/", "Wooden and steel", "Wood")],
          modified=CONTENT_DATE, published=CONTENT_DATE)
    _require(path)

def forces_guide():
    known = [c for c in ALL if c["inversions"] is not None]
    zero = [c for c in known if c["inversions"] == 0]
    some = [c for c in known if c["inversions"]]
    buckets = []
    for n in (1, 2, 3, 4):
        buckets.append((n, [c for c in known if c["inversions"] == n]))
    many = [c for c in known if c["inversions"] and c["inversions"] >= 5]
    def med_hr(cs):
        xs = sorted(hin(c["hr"]) for c in cs if c["hr"])
        return xs[len(xs) // 2] if xs else None
    most = max(some, key=lambda c: c["inversions"]) if some else None
    launches = [c for c in ALL if launched(c)]
    fast_l = max((c for c in launches if c["speed"]), key=lambda c: c["speed"], default=None)
    past = [c for c in ALL if c["angle"] and c["angle"] > 90]
    past_sorted = sorted(past, key=lambda c: -c["angle"])[:6]
    deeper = [c for c in ALL if c["height"] and c["drop"] and c["drop"] > c["height"] + 5]
    deep_sorted = sorted(deeper, key=lambda c: -(c["drop"] - c["height"]))[:6]
    buck_html = "".join(f"<li>{n} inversion{'s' if n != 1 else ''}: {len(cs)} coasters.</li>" for n, cs in buckets)
    past_html = "".join(f"<li>{alink(c)} at {_park_link(park_of(c))}: {c['angle']}°.</li>" for c in past_sorted)
    deep_html = "".join(
        f"<li>{alink(c)} at {_park_link(park_of(c))}: {ft(c['height'])} tall, drop {ft(c['drop'])}.</li>" for c in deep_sorted)
    body = f'''<p class="answer">Inversions, launches and drops are three different ways a coaster spends its energy. An inversion turns the rider upside down. A launch replaces the long climb with a burst of speed. A drop is the fall, and it is not always equal to the height of the structure. You can care about one and not the others. The stat line lets you separate them instead of calling the whole ride "intense" and hoping for the best.</p>
<h2>Inversions</h2>
<p>On these pages, an inversion means the rider goes upside down, and the number is the count RCDB lists. It is not a count we made by watching a point of view video. {len(zero)} coasters have none. {len(some)} have at least one. The middle ride alone minimum is about {_n(med_hr(zero))} in on the rides with none that also have a verified rule, and about {_n(med_hr(some))} in on the rides with at least one. That is a tendency in this dataset, not a law. There are gentle rides that invert and forceful rides that never do.</p>
<ul>{buck_html}<li>5 or more: {len(many)} coasters.</li></ul>
<p>{f"The highest inversion count we list is {int(most['inversions']) if float(most['inversions'])==int(most['inversions']) else most['inversions']}, on {alink(most)} at {_park_link(park_of(most))}." if most else ""} A high count means more time upside down across the layout. It does not, by itself, mean a higher g-force. G-force is a separate field, and it is often missing. If you do not want to go upside down, filter to zero and stop reading the inversion column. The <a href="/guides/how-do-roller-coasters-stay-on-the-track/">track explainer</a> is the physics in plain language. The <a href="/guides/how-do-roller-coaster-restraints-work/">restraint page</a> explains what is holding you there. Neither one is a reason to ignore a height rule.</p>
<h2>Launches</h2>
<p>A launch starts the ride, or restarts it, with a powered burst instead of a chain lift you can watch for a minute. We mark a coaster as launched only when its RCDB model name contains a launch word we look for: Launch, Accelerator, Impulse, Sky Rocket or Catapult. That is {len(launches)} coasters. It is a conservative list. A ride can have a launch that the model name does not advertise, and it will not be in this count. We would rather undercount than invent a launch system we have not named from the record.</p>
<p>{f"The fastest of those model named launches, by listed top speed, is {alink(fast_l)} at {_park_link(park_of(fast_l))}, {mph(fast_l['speed'])}." if fast_l else ""} Speed is still the speed field. The launch is only how the ride gets there. Some people find the sudden push harder than a tall lift, and some find it easier because it is over quickly. That split is about riders. The page can only tell you that the model is a launch model, and how fast the result is. The <a href="/guides/what-is-a-launch-coaster/">launch explainer</a> lists them.</p>
<h2>Drops</h2>
<p>Height is the top of the structure. Drop is the fall RCDB lists. They match on a simple out and back that crests and dives to the ground. They stop matching when the track falls into a pit, a tunnel or down a hill, or when the first drop is only part of a taller structure. {len(deeper)} coasters in our set list a drop at least 5 ft longer than their height. The largest of those gaps:</p>
<ul>{deep_html}</ul>
<p>Angle is the steepness of the steepest drop RCDB lists. Ninety degrees is vertical. {len(past)} coasters are listed past vertical. The steepest of those:</p>
<ul>{past_html}</ul>
<p>Past vertical means the train tips beyond straight down for a moment. It is a specific fact. It is not a general synonym for "steep". A ride with no angle in our data may still be steep. The cell is blank, and blank is not a claim.</p>
<h2>Choosing with all three</h2>
<p>Write down what you want to avoid. No inversions is a filter you can apply completely, because zero is recorded. No launches is a weaker filter, because our launch flag only catches model names. No beyond vertical drops is a filter on the rides that have an angle, and it says nothing about rides with a blank angle. Stack the filters, then apply the height rule last so you do not fall in love with a layout the rider cannot board.</p>
<p>Inside a park, the coaster pages already put these numbers next to the rule. The reading at the top of a large park page walks each ride in intensity order so you can see the inversions appear as the list gets harder. Use that when you are stepping a nervous rider up. Stop at the first ride that contains the thing they asked to avoid.</p>
<p>A useful habit is to say the three facts out loud before you join a queue. How many times does it go upside down. Does the model name mark a launch. Is the drop listed as steeper than vertical, or longer than the structure is tall. If the answer to all three is no, or the cells are blank, you are looking at a different kind of ride from the one the poster may have suggested. Blank is allowed. Pretending a blank is a zero is not.</p>
<p>None of this is a stunt suggestion. We do not tell you to ride the most inversions you can find. We tell you what the count is, so you can decline it on purpose. The same restraint applies to launches and to drops past vertical. They are options on a list, not a ladder you are supposed to finish.</p>'''
    faqs = [
        ("What counts as an inversion?", "The rider going upside down, using the count RCDB lists for that coaster. We do not recount elements from video."),
        ("How do you decide a coaster is launched?", "Only when the RCDB model name includes Launch, Accelerator, Impulse, Sky Rocket or Catapult. Other launches can exist and will not be in that count."),
        ("Can a drop be longer than the coaster is tall?", f"Yes. {len(deeper)} coasters here list a drop at least 5 ft longer than their height, which happens when the track falls below the start of the drop."),
        ("Does more inversions mean a higher height requirement?", f"Not always. In this dataset the middle ride alone minimum is about {_n(med_hr(zero))} in with no inversions and about {_n(med_hr(some))} in with at least one. Individual rides break the pattern. Read the ride."),
    ]
    path = "/guides/inversions-launches-and-drops/"
    guide(path, f"Inversions, Launches and Drops Explained | {BRAND}",
          "How to read inversions, launches and drops as separate facts, with the counts, the beyond vertical rides and the drops longer than the structure.",
          "Inversions, launches and drops, as separate facts", body, faqs, "Planning",
          "Three columns people blur together, pulled apart with the record.", None,
          [("/guides/what-is-a-launch-coaster/", "What is a launch coaster?", "Launch"),
           ("/guides/how-do-roller-coasters-stay-on-the-track/", "Staying on the track", "Track"),
           ("/guides/how-do-roller-coaster-restraints-work/", "Restraints", "Lock"),
           ("/guides/how-to-read-roller-coaster-statistics/", "How to read the statistics", "Stats")],
          modified=CONTENT_DATE, published=CONTENT_DATE)
    _require(path)

def close_guide():
    ruled = [c for c in ALL if c["hr"]]
    gaps = []
    for c in ruled:
        h = c["hr"]
        if not h.get("acc_min"):
            continue
        gap = hin(h) - hin(h, "acc_min")
        if gap > 0:
            gaps.append((gap, c))
    gaps.sort(key=lambda x: (-x[0], park_of(x[1])["name"], x[1]["name"]))
    rows = ""
    for gap, c in gaps[:15]:
        rows += (f"<tr><td>{alink(c)}</td><td>{_park_link(park_of(c))}</td><td>{rngs(c['hr'])}</td>"
                 f"<td>{hshort(c['hr'])}</td><td>{_n(gap)} in</td></tr>")
    no_comp = [c for c in ruled if not c.get("hr") or not c["hr"].get("acc_min")]
    # rides where 1 inch matters: minimums that are not round? skip invention.
    # Show how many rules sit at each common inch line
    lines = []
    for H in (36, 40, 42, 44, 46, 48, 54):
        exact = [c for c in ruled if not metric(c["hr"]) and abs(c["hr"]["min"] - H) < 1e-9]
        if exact:
            lines.append(f"{len(exact)} inch rules are set at exactly {H} in")
    # a child 1 inch under 48
    under = [c for c in ruled if not can(c, 47) and (can(c, 48) or can_acc(c, 47))]
    alone_gain = [c for c in under if can(c, 48)]
    comp_only = [c for c in under if not can(c, 48) and can_acc(c, 47)]
    body = f'''<p class="answer">Close to the line means the measured height is under the ride alone minimum, and not by much. The park does not owe you the inch. Being close is not a category in the rule. You either meet the published number, you fall inside a published companion range, or you do not ride. The useful work is to find out which of those three you are in, before you queue.</p>
<p>Parks measure at the ride. They measure in the shoes you are wearing, or barefoot, according to their own practice, which we do not generalise because it is not one practice. A height taken in the morning in thick shoes can be a different number from a height taken at the gate in the shoes you actually wore onto the ride. Measure in those shoes. Measure more than once. If you are still under, believe the lower number. Hope is not a source we will print, and it should not be the plan.</p>
<h2>The only official soft edge is a companion range</h2>
<p>A companion range is a second minimum, lower than the ride alone number, that applies when the companion the park describes rides with the child. It is not a courtesy for children who are "basically tall enough". It is a printed interval. Under the bottom of the interval, the child does not ride at all. Inside it, the child rides only with the companion. At or above the ride alone number, the companion is irrelevant.</p>
<p>{len(gaps)} coasters in our set publish a companion minimum below the ride alone minimum. The widest gaps, converted to inches so parks can be sorted together, are below. The ride's own unit on the coaster page is the one the park enforces. A gap of several inches is a real second chance. A ride with no companion range has a gap of zero, however close you are.</p>
<div class="tablewrap"><table class="list"><thead><tr><th scope="col">Coaster</th><th scope="col">Park</th><th scope="col">With a companion</th><th scope="col">Alone</th><th scope="col">Gap</th></tr></thead><tbody>{rows}</tbody></table></div>
<p>{len(no_comp)} verified rules have no companion range in our data. On those rides, one unit under the minimum is the same answer as a foot under. The sign does not grade closeness. The <a href="/guides/roller-coasters-kids-can-ride-with-an-adult/">companion guide</a> is the full list of ranges, not just the widest.</p>
<h2>What one inch changes, using 48 in as the example</h2>
<p>Take a rider of 47 in, one inch under the common 48 in line. In our chart that rider does not meet the ride alone minimum on {len(alone_gain)} coasters that a 48 in rider does meet. {len(comp_only)} further coasters still allow them with a companion even though 48 in is not enough to ride those particular rides alone. The names are in the height guides and the checker. The point of the count is smaller: one inch is not a rounding error when so many rules are written on a round number. Of the inch based rules, {andlist(lines) if lines else "the common lines are 36, 42, 48 and 54 in"}.</p>
<p>Centimetre parks are the same story in a finer unit. A child of 119 cm does not meet a 120 cm rule. We do not round them up in the checker. The approximate inch we show beside a centimetre rule is a convenience for reading. The comparison uses the centimetre.</p>
<h2>What to do with the result</h2>
<p>If the child is inside a companion range, read who the companion must be, on that coaster's page, and decide whether your group can supply that person for every ride you are counting on. If the child is under every published number for a ride, move the ride to the later list. Find the next rides they already clear by enough that a bad measurement will not wipe the plan. "Enough" is your judgement. We will not invent a safety margin and pretend the park published it.</p>
<p>Do not predict a growth spurt and book the trip around it. We do not have a growth chart, and we will not borrow one. Come back to the checker when you have a new measurement. The rules may have changed too. The date on the coaster page is the date we checked, not a guarantee about next season.</p>
<p>Maximums deserve the same honesty from the other direction. A rider close to a maximum on a small coaster is close to a no, not close to a yes. The <a href="/guides/can-you-be-too-tall-for-a-roller-coaster/">maximum height guide</a> collects those caps. Measure for both edges if the day depends on a kiddie coaster an adult hoped to share.</p>
<h2>What we will not say</h2>
<p>We will not say that ride operators make exceptions. Some days a person may be kind, and some days they may not, and neither day changes the published rule or our page. We will not say that a shoe trick is clever. We will not publish a way to game a measurement. The rule is a safety rule operated by the park. The correct response to being under it is a different ride, or a companion where the park has offered one in writing.</p>
<p>If you believe a rule on a page is out of date, send the page address and the official park link through the <a href="/contact/">contact form</a>. We change the number when we can see the new one on that source. A child who was turned away is not, by itself, proof of what the posted rule says. It is a reason for us to look.</p>
{check_another_box()}'''
    faqs = [
        ("If my child is half an inch under, can they ride?", "Not from anything on this site. They can ride if they meet the ride alone minimum, or if they fall inside a published companion range and ride with the companion the park requires. Closeness is not a third category."),
        ("Which rides have the widest companion gap?", "The table on this page lists the 15 widest gaps in our data, converted to inches for sorting. The coaster page shows the park's own unit."),
        ("Should we wait a few months and try again?", "We do not publish growth predictions. Measure again when you have a new height, and recheck the rule, because parks change minimums too."),
        ("Do you round centimetres to the nearest inch?", "No. The checker compares a centimetre rule in centimetres. The inch figure next to it is an approximation for reading."),
    ]
    path = "/guides/when-a-child-is-close-to-the-height-line/"
    guide(path, f"When a Child Is Close to the Height Line | {BRAND}",
          "What to do when a child is just under a roller coaster height rule, including companion gaps and why one inch changes so many rides.",
          "When a child is close to the height line", body, faqs, "Planning",
          "Close does not count, unless the park printed a companion range.", None,
          [("/height-checker/", "Ride height checker", "Check"),
           ("/guides/roller-coasters-kids-can-ride-with-an-adult/", "Companion ranges", "With"),
           ("/guides/roller-coasters-for-48-inch-kids/", "Coasters for 48 in riders", "48"),
           ("/guides/how-to-plan-a-park-day-around-height/", "Plan the day from the chart", "Plan")],
          modified=CONTENT_DATE, published=CONTENT_DATE)
    _require(path)

def build_longform():
    global LONGFORM_WORDS
    LONGFORM_WORDS = []
    plan_day_guide()
    stats_guide()
    wood_steel_guide()
    children_guide()
    classes_guide()
    compare_guide()
    forces_guide()
    close_guide()
    print("longform words:", ", ".join(f"{p} {n}" for p, n in LONGFORM_WORDS))

"""Hub and trust pages for Plumb Pro HQ.

build.py calls hubs.render(pages, helpers) and writes each returned
(path, html, priority) tuple into dist/. All links are built with the
same relative-prefix convention as build.py's tool pages.
"""
import articles_pages
import tools_pages


def _chrome(h, path, body, title, meta, extra=""):
    prefix = h["rel_prefix"](path)
    return (h["head"](title, meta, path, extra) + "<body>" + h["header_at"](prefix) +
            '<main><div class="wrap">' + body + "</div></main>" +
            h["footer_at"](prefix) + "</body></html>")


def _cards(h, prefix, plist):
    out = ['<div class="cards">']
    for p in plist:
        out.append('<div class="tcard"><h3><a href="%s%s">%s</a></h3><p>%s</p></div>'
                   % (prefix, h["page_url"](p), h["esc"](p["title"]), h["esc"](p["summary"])))
    out.append("</div>")
    return "".join(out)


def _home(h, pages):
    prefix = "./"
    calcs = [p for p in pages if p["cluster"] != "cost"]
    costs = [p for p in pages if p["cluster"] == "cost"]
    featured = [p for p in pages if p["slug"] in (
        "water-supply-pipe-sizing", "drainage-fixture-unit-calculator",
        "gas-pipe-sizing", "water-heater-sizing", "flat-rate-price-builder",
        "water-heater-replacement-cost")]
    body = []
    body.append("<h1>Plumbing calculators that show their work</h1>")
    body.append(
        '<p class="lede">Plumb Pro HQ is a free library of plumbing calculators and job-cost '
        "guides. Every tool is built on the published code tables and trade formulas it names — "
        "IPC and UPC fixture-unit tables, the Hazen-Williams friction equation, NFPA 54 gas "
        "sizing tables, the DOE water-heater method — and every page shows the formula, the "
        "sources, and a worked example you can check by hand.</p>")
    body.append(
        "<p>There are no black boxes here and no invented numbers. If a value comes from a code "
        "table, the table is named. If a value is a starting assumption — a labor rate, a material "
        "markup, a per-foot production rate — the page says so and lets you change it. That is the "
        "same standard this site's <a href=\"method/\">method page</a> holds every "
        "calculator to.</p>")
    if featured:
        body.append("<h2>Start with the most-used tools</h2>")
        body.append(_cards(h, prefix, featured))
    body.append("<h2>Calculators by trade area</h2>")
    for cluster, (name, blurb) in h["CLUSTERS"].items():
        if cluster == "cost":
            continue
        plist = [p for p in calcs if p["cluster"] == cluster]
        if not plist:
            continue
        body.append("<h3>%s</h3><p>%s</p>" % (h["esc"](name), h["esc"](blurb)))
        body.append(_cards(h, prefix, plist))
    if costs:
        body.append("<h2>What plumbing jobs cost</h2>")
        body.append(
            "<p>The <a href=\"costs/\">job cost guides</a> price common plumbing work the way a "
            "flat-rate shop does: labor hours times your labor rate, plus materials with your "
            "markup, plus the trip fee — then the Good, Better and Best package tiers. The "
            "starter hours and material figures come from the real Plumb Pro flat-rate catalog, "
            "and every page cross-checks against Angi's published national data.</p>")
        body.append(_cards(h, prefix, costs[:6]))
        body.append('<p><a href="costs/">See all %d job cost guides</a></p>' % len(costs))
    body.append("<h2>Homeowner tools: games and check-ups</h2>")
    body.append(
        "<p>Four free tools built for homeowners, in the <a href=\"tools/\">Homeowner Tools</a> "
        "section: <a href=\"tools/guess-the-repair/\">Guess the Repair</a>, a price game priced "
        "from the cost guides themselves; the <a href=\"tools/home-health-score/\">Home Health "
        "Score</a>, a 16-item plumbing check-up for your house; "
        "<a href=\"tools/diy-or-call-a-pro/\">DIY or Call a Pro?</a>, a safety-first judgment "
        "game over twenty real scenarios; and <a href=\"tools/water-heater-clock/\">Your Water "
        "Heater's Clock</a>, which places your heater in its published DOE service-life range. "
        "All four run in your browser, and the two games and the clock show their rules on the "
        "page.</p>")
    body.append(h["magnet_band"](prefix))
    body.append(
        "<h2>Who this site is for</h2>"
        "<p>Working plumbers sizing pipe, apprentices learning why the tables say what they say, "
        "shop owners building honest prices, and homeowners who want to understand a quote "
        "before they sign it. The calculators run entirely in your browser — nothing you type "
        "is sent anywhere — and every result carries the same footer: it is an estimate for "
        "planning, and your local code edition and amendments govern the real job.</p>")
    return "", _chrome(h, "", "".join(body),
                        "Plumbing Calculators & Job Cost Guides",
                        "Free plumbing calculators built on the published IPC, UPC and NFPA 54 tables — water supply sizing, DFU, gas pipe sizing, water heaters, and flat-rate job cost guides with the formula and sources shown."), "1.0"


def _calculators_index(h, pages):
    path = "calculators/"
    prefix = h["rel_prefix"](path)
    calcs = [p for p in pages if p["cluster"] != "cost"]
    body = ["<h1>All plumbing calculators</h1>",
            '<p class="lede">%d free calculators, grouped by trade area. Each one shows its '
            "formula, its code or manufacturer sources, and a worked example.</p>" % len(calcs)]
    for cluster, (name, blurb) in h["CLUSTERS"].items():
        if cluster == "cost":
            continue
        plist = [p for p in calcs if p["cluster"] == cluster]
        if not plist:
            continue
        body.append("<h2>%s</h2><p>%s</p>" % (h["esc"](name), h["esc"](blurb)))
        body.append(_cards(h, prefix, plist))
    body.append(h["magnet_band"](prefix))
    return path, _chrome(h, path, "".join(body), "Plumbing Calculators",
                         "Every Plumb Pro HQ calculator in one index: supply sizing, drainage and venting, water heating, gas and pumps, and plumbing business tools — each with formula, sources and a worked example."), "0.9"


def _costs_index(h, pages):
    path = "costs/"
    prefix = h["rel_prefix"](path)
    costs = [p for p in pages if p["cluster"] == "cost"]
    body = ["<h1>Plumbing job cost guides</h1>",
            '<p class="lede">What common plumbing jobs cost, computed live from a real flat-rate '
            "catalog — change the labor rate, markup and trip fee to match your market and the "
            "prices rebuild.</p>",
            "<p>Every guide on this page uses the same math: <strong>price = labor hours × your "
            "labor rate + material cost × (1 + your markup)</strong>. The <strong>Good</strong> "
            "price adds the trip fee — the job as scoped, done right. <strong>Better</strong> is "
            "Good × 1.25 and <strong>Best</strong> is Good × 1.5: the package tiers the Plumb Pro "
            "toolkit uses for upgraded materials, longer warranty and priority scheduling. The "
            "starter labor hours and material figures are the Plumb Pro catalog's own values.</p>",
            "<p>Cross-check: Angi's published 2026 national data puts the average plumbing repair "
            "at $341 across 94,386 projects, with plumber hourly rates from $45 to $200 depending "
            "on licence level and region. If a guide's Good price lands far from what local shops "
            "quote, the difference is almost always the labor rate and the scope — both are "
            "visible on every page. These are estimates to plan with, not quotes.</p>"]
    body.append(_cards(h, prefix, costs))
    body.append(h["magnet_band"](prefix))
    return path, _chrome(h, path, "".join(body), "Plumbing Job Cost Guides",
                         "Flat-rate cost guides for common plumbing jobs — water heaters, repipes, drain cleaning, sewer lines and more — computed from a real contractor catalog with your own labor rate and markup."), "0.9"


def _field_reference(h, pages):
    path = "field-reference/"
    prefix = h["rel_prefix"](path)
    endpoint = (h["CONFIG"].get("lead_form_endpoint") or "").strip()
    body = ["<h1>The free Plumber's Field Reference Sheet</h1>",
            '<p class="lede">One printable page of the numbers a plumber reaches for most '
            "&mdash; free. Tell us where to send it and the PDF lands in your inbox, ready to "
            "print for the truck or keep on your phone.</p>",
            "<h2>What is on the sheet</h2><ul>"
            "<li><strong>Drainage &amp; venting:</strong> pitch drain lines &frac14; in. per "
            "foot on pipe 3 in. and under, &frac18; in. per foot on 4 in. and larger &mdash; "
            "plus trap-arm lengths, cleanout placement and sewer-gas odor checks.</li>"
            "<li><strong>Codes &amp; standards:</strong> when a permit is expected, lead-free "
            "(NSF/ANSI 61 &amp; 372) rules, and backflow testing reminders.</li>"
            "<li><strong>Water heaters:</strong> anode-rod checks, expansion tanks, T&amp;P "
            "discharge routing, and the usual failure causes for tank and tankless units.</li>"
            "<li><strong>Water supply:</strong> the 20&ndash;80 psi fixture range, when a PRV "
            "is required, the 8 fps velocity limit, and support spacing for copper, PEX and "
            "CPVC.</li>"
            "<li><strong>Pipe materials &amp; joining:</strong> copper, PEX, CPVC, PVC/ABS, "
            "galvanized steel and cast iron &mdash; how each is joined and where each "
            "belongs.</li>"
            "<li><strong>Safety must-knows:</strong> confined spaces, silica dust, asbestos "
            "and lead in older buildings, testing gas work, and sewage PPE.</li>"
            "<li><strong>On the job:</strong> 811 before digging, frost line and water-report "
            "basics, and photo/notes habits that prevent callbacks.</li>"
            "<li><strong>Quick numbers:</strong> water closet rough-in, lavatory and kitchen "
            "drain heights, shower valve and tub spout heights, T&amp;P discharge rules, "
            "static pressure and fixture flow rates.</li></ul>",
            '<form class="leadform" method="post" action="%s" '
            'onsubmit="try{gtag(\'event\',\'field_sheet_requested\','
            '{transport_type:\'beacon\'});}catch(e){}">' 
            '<p><label for="lead_email"><strong>Email address</strong></label><br>'
            '<input type="email" id="lead_email" name="email" required '
            'placeholder="you@yourshop.com"></p>'
            '<p><button type="submit" class="btn">Send me the sheet</button></p></form>'
            % h["esc"](endpoint)]
    if endpoint:
        body.append(
            "<p>One email with the PDF attached &mdash; no spam, no list rental, and the "
            "address is never sold. Unsubscribe any time.</p>")
    else:
        body.append(
            '<p class="small">Email delivery is being switched on &mdash; check back '
            "shortly.</p>")
        body.append(
            '<p><a class="btn secondary" href="%sdownloads/plumb-pro-field-reference.pdf">'
            "Download the field reference (PDF)</a></p>" % prefix)
    body.append(
        "<h2>Made to be used, not filed</h2>"
        "<p>The sheet is a single PDF page designed to print cleanly on letter paper and to "
        "stay readable on a phone screen. Laminate one for the truck, keep the file on your "
        "phone, and pair it with the <a href=\"%scalculators/\">calculators</a> here when a "
        "job needs the full table instead of the reminder.</p>" % prefix)
    return path, _chrome(h, path, "".join(body), "Free Plumber's Field Reference Sheet (PDF)",
                         "Get the free one-page Plumber's Field Reference Sheet by email: drain slope rules (1/4 in. per foot at 3 in. and under, 1/8 in. on 4 in. and larger), rough-in dimensions, drain heights, pressure ranges, pipe materials and safety notes."), "0.8"


def _field_reference_thanks(h, pages):
    path = "field-reference/thanks/"
    prefix = h["rel_prefix"](path)
    body = ["<h1>Your field reference is on its way</h1>",
            "<p class=\"lede\">Thanks &mdash; the Plumber's Field Reference Sheet is being "
            "sent to the email address you gave.</p>",
            "<p>It usually arrives within a few minutes. If it is not in your inbox, check "
            "the spam or promotions folder, and add the sender to your address book so site "
            "updates reach you.</p>",
            "<p>While you wait, the <a href=\"%scalculators/\">calculators</a> and "
            "<a href=\"%scosts/\">job cost guides</a> here run the full tables behind the "
            "sheet's reminders &mdash; every one shows its formula, its sources and a worked "
            "example.</p>" % (prefix, prefix)]
    return path, _chrome(h, path, "".join(body), "Field Reference On Its Way",
                         "Your free Plumber's Field Reference Sheet is on its way to your inbox.",
                         extra='<meta name="robots" content="noindex">'), None


def _about(h, pages):
    path = "about/"
    prefix = h["rel_prefix"](path)
    body = ["<h1>About Plumb Pro HQ</h1>",
            "<p>Plumb Pro HQ publishes free plumbing calculators and job-cost guides built to one "
            "rule: <strong>no invented numbers</strong>. Every sizing tool is built on a published "
            "table or a named manufacturer's method — the IPC and UPC fixture-unit tables, the "
            "Hazen-Williams equation, NFPA 54 gas sizing, the DOE first-hour-rating method, PDI "
            "water-hammer arrestor sizing. Every cost guide computes from a real flat-rate "
            "catalog whose starter values are printed on the page. Where a number is an "
            "assumption, the page labels it as one.</p>",
            "<p>The calculators on this site began as worksheets built alongside a real "
            "flat-rate pricing catalog, to check the catalog's own math. Publishing them "
            "free, with their formulas and sources showing, is the point of the site: a "
            "number you cannot check is a number you should not have to trust.</p>",
            "<h2>How the numbers are checked</h2>",
            "<p>Each calculator ships with test cases taken from published worked examples and "
            "code-table cells, and the build runs those tests before the site is published. The "
            "<a href=\"%smethod/\">method page</a> describes the verification protocol, and every "
            "tool page carries a verified date and its sources. If you find a number that does "
            "not check out against the cited source, that is a bug — "
            "<a href=\"%scontact/\">tell us</a> and it gets fixed and noted.</p>" % (prefix, prefix),
            "<h2>The standing disclaimer</h2>",
            "<p>Everything here is an estimate for planning. Codes are adopted and amended "
            "locally; your jurisdiction's edition governs any real installation, and licensed "
            "work should be done or checked by a licensed plumber. Prices are computed from the "
            "rates on each page, not quoted from any shop.</p>",
            "<p>Edited by Morgan Hill, a freelance writer with a B.S. in Biology "
            "(University of Virginia / Virginia Commonwealth University).</p>"]
    return path, _chrome(h, path, "".join(body), "About Plumb Pro HQ",
                         "Plumb Pro HQ publishes free plumbing calculators and cost guides built only on published code tables and named methods — no invented numbers."), "0.5"


def _method(h, pages):
    path = "method/"
    prefix = h["rel_prefix"](path)
    body = ["<h1>Method: how every calculator is verified</h1>",
            '<p class="lede">A calculator that cannot show its work is just an opinion with a '
            "form on it. This page is the protocol every tool on this site is built and checked "
            "against.</p>",
            "<h2>1. Published sources only</h2>",
            "<p>Formulas and tables come from the standards a plumber is actually inspected "
            "against: the International Plumbing Code (IPC) and Uniform Plumbing Code (UPC) "
            "fixture-unit, drainage and venting tables; NFPA 54 / IFGC gas pipe sizing tables; "
            "the Hazen-Williams friction equation as published in standard engineering "
            "references; the U.S. Department of Energy's first-hour-rating method for storage "
            "water heaters; and manufacturer-published sizing methods (PDI WH-201 for water "
            "hammer arrestors, the Amtrol/Watts acceptance-factor method for expansion tanks). "
            "Each tool page lists its own sources.</p>",
            "<h2>2. Test cases before publication</h2>",
            "<p>Every calculator carries test vectors: inputs whose correct outputs are known "
            "independently — a cell read straight from a code table, a worked example published "
            "by a code publisher or manufacturer, or a hand computation shown in the build notes. "
            "The site's build runs those tests against each calculator's actual code; a page "
            "whose tests fail does not ship.</p>",
            "<h2>3. Assumptions are labelled, not hidden</h2>",
            "<p>Some numbers cannot come from a code book: a labor rate, a material markup, how "
            "many billable hours a shop really gets. On this site those are inputs with stated "
            "defaults, or starter values labelled as estimating assumptions — never presented as "
            "code or as surveyed market prices. The cost guides' starter hours and materials come "
            "from the Plumb Pro catalog and are identified as such on every page.</p>",
            "<h2>4. Where codes disagree, the page says so</h2>",
            "<p>The IPC and UPC genuinely differ — minimum drain slope at 3 inches, clothes "
            "washer drainage fixture units, water-supply fixture units for the same bathroom. "
            "Tools that span both codes compute both answers side by side and name the "
            "difference, because the only wrong answer is the one that hides which code it came "
            "from.</p>",
            "<h2>5. Corrections</h2>",
            "<p>Every page carries a verified date. When a source table is revised or an error "
            "is reported and confirmed, the page is corrected, re-tested and re-dated. Reports "
            "are welcome via the <a href=\"%scontact/\">contact page</a>.</p>" % prefix]
    return path, _chrome(h, path, "".join(body), "Method & Formula Verification",
                         "How Plumb Pro HQ verifies every calculator: published IPC/UPC/NFPA sources only, test cases run at build time, assumptions labelled, and code disagreements shown instead of hidden."), "0.5"


def _privacy(h, pages):
    path = "privacy/"
    body = ["<h1>Privacy</h1>",
            "<p><strong>The calculators keep your numbers to themselves.</strong> Every tool on "
            "this site runs entirely in your browser. The figures you type — rates, prices, job "
            "details — are never sent to a server, stored, or shared. Close the tab and they are "
            "gone.</p>",
            "<p><strong>No accounts.</strong> This site has no sign-up and no comment system. "
            "The one form on the site is the field reference signup: if you enter an email "
            "address there, it is used to send you the sheet and occasional site updates, and "
            "it is never sold or shared. Every other page works without giving us anything.</p>",
            "<p><strong>Basic analytics.</strong> Like most sites, we may use privacy-respecting "
            "aggregate analytics to count page visits and see which calculators get used, so we "
            "know what to improve. Aggregate counts are not sold or shared, and no advertising "
            "network sets tracking cookies on this site.</p>",
            "<p><strong>Changes.</strong> If this policy changes, the change will be posted on "
            "this page with a new date. This page was last updated December 2026.</p>"]
    return path, _chrome(h, path, "".join(body), "Privacy Policy",
                         "Plumb Pro HQ privacy: calculators run entirely in your browser, no accounts, one optional email signup for the free field reference sheet, no ad tracking."), "0.3"


def _contact(h, pages):
    path = "contact/"
    body = ["<h1>Contact</h1>",
            "<p>The fastest way to reach the Plumb Pro HQ team is by email:</p>",
            "<p><strong>[SUPPORT EMAIL — to be added before launch]</strong></p>",
            "<p>Three things worth emailing about:</p><ul>"
            "<li><strong>A number that looks wrong.</strong> Tell us the page, the inputs you "
            "used, and the source you checked against. Confirmed errors are fixed, re-tested and "
            "noted on the page.</li>"
            "<li><strong>How a cost guide's numbers were built</strong> — the catalog starter "
            "values, the Good / Better / Best tier math, or applying the rates to your "
            "market.</li>"
            "<li><strong>A calculator you wish existed.</strong> If it can be built from a "
            "published table or a named method, it belongs here.</li></ul>",
            "<p>Please do not send job photos or addresses — the calculators run in your browser "
            "and we cannot quote or diagnose a specific installation by email. For work on your "
            "home, a licensed local plumber is the right call.</p>"]
    return path, _chrome(h, path, "".join(body), "Contact Plumb Pro HQ",
                         "Contact Plumb Pro HQ: report a calculator error, get Plumb Pro toolkit support, or suggest a calculator that should exist."), "0.5"


def render(pages, helpers):
    h = helpers
    out = []
    out.append(_home(h, pages))
    out.append(_calculators_index(h, pages))
    out.append(_costs_index(h, pages))
    out.append(_field_reference(h, pages))
    out.append(_field_reference_thanks(h, pages))
    out.append(_about(h, pages))
    out.append(_method(h, pages))
    out.append(_privacy(h, pages))
    out.append(_contact(h, pages))
    out.extend(tools_pages.render(h, pages))
    out.extend(articles_pages.render(h, pages))
    return out

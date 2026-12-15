"""Hub and trust pages for Plumb Pro HQ.

build.py calls hubs.render(pages, helpers) and writes each returned
(path, html, priority) tuple into dist/. All links are built with the
same relative-prefix convention as build.py's tool pages.
"""


def _chrome(h, path, body, title, meta):
    prefix = h["rel_prefix"](path)
    return (h["head"](title, meta, path) + "<body>" + h["header_at"](prefix) +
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
        "same standard the <a href=\"plumb-pro/\">Plumb Pro pricing toolkit</a> is built to, and "
        "it is the standard this site's <a href=\"method/\">method page</a> holds every "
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
    body.append(h["magnet_band"](prefix))
    body.append(h["product_band"](prefix))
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
    body.append(h["product_band"](prefix))
    return path, _chrome(h, path, "".join(body), "Plumbing Job Cost Guides",
                         "Flat-rate cost guides for common plumbing jobs — water heaters, repipes, drain cleaning, sewer lines and more — computed from a real contractor catalog with your own labor rate and markup."), "0.9"


def _plumb_pro(h, pages):
    path = "plumb-pro/"
    prefix = h["rel_prefix"](path)
    cfg = h["CONFIG"]
    checkout = cfg.get("gumroad_url", "#")
    body = ["<h1>Plumb Pro: the flat-rate pricing toolkit for plumbing contractors</h1>",
            '<p class="lede">One Excel workbook that prices the work, runs the shop numbers and '
            "generates the paperwork — no subscription, no per-seat fees, works offline.</p>",
            "<h2>What is inside Core ($99, one-time)</h2>",
            "<p>Eleven interlinked sheets built around a <strong>108-job flat-rate catalog</strong> "
            "covering toilets and fixtures, water heaters, drain work, pipe repair, water quality, "
            "gas lines and diagnostics. Every job carries labor hours, material cost and an "
            "editable parts list, and every price flows from one Settings sheet — your labor rate, "
            "material markup and trip fee — so the whole book reprices when your costs move.</p>",
            "<ul><li><strong>Flat Rate Pricing</strong> — the 108-job catalog with Good / Better / "
            "Best package tiers (Good = base + trip fee, Better × 1.25, Best × 1.5).</li>"
            "<li><strong>Overhead Calculator &amp; Break-Even</strong> — your true overhead per "
            "billable hour and the rate that covers it at your target margin. The verified sample "
            "in the workbook: $11,101 a month of overhead over 259.8 billable hours is $42.73 an "
            "hour; add $38 burdened labor and break-even is $80.73, which prices to $134.54 at a "
            "40% margin.</li>"
            "<li><strong>Material Cost Database</strong> — 60 common parts with supplier, unit "
            "cost and markup already applied.</li>"
            "<li><strong>Job Cost Estimator, Quote Generator, Invoice Generator, Service Call "
            "Log, Customer Database</strong> — the daily paperwork, generated from the same "
            "numbers.</li>"
            "<li><strong>User Manual</strong> — a 23-section manual that walks every sheet.</li></ul>",
            "<h2>What Premium adds ($249, one-time)</h2>",
            "<p>Everything in Core, expanded to <strong>185 priced jobs across 20 sheets</strong>: "
            "a 55-job commercial catalog, a tankless and specialty section, a service agreement "
            "builder, job profitability tracking, crew scheduling and inventory — plus the "
            "marketing pack (22 social posts, 12 customer emails, 4 phone scripts), the forms and "
            "scripts pack, and a 90-day business planner.</p>",
            "<h2>Try the maths free first</h2>",
            "<p>The <a href=\"%scalculators/\">business tools</a> on this site — the break-even "
            "rate calculator, the flat-rate price builder, markup vs margin — run the same "
            "formulas as the workbook, on the same default settings. The "
            "<a href=\"%scosts/\">cost guides</a> price real jobs from the catalog's starter "
            "values. If the numbers make sense here, they make sense in the workbook, where every "
            "value is yours to edit.</p>" % (prefix, prefix),
            '<p><a class="btn" href="%s">Buy Plumb Pro on Gumroad</a> '
            "<span class=\"small\">(Checkout opens with the site launch — the link activates "
            "then.)</span></p>" % h["esc"](checkout),
            "<p>Also free: the <a href=\"%sfield-reference/\">Plumb Pro Field Reference</a> — the "
            "one-page sheet for the truck, with the code reminders and quick numbers.</p>" % prefix,
            "<h2>Questions</h2><dl class=\"faq\">"
            "<dt>Is it a subscription?</dt><dd>No. One payment, the workbook is yours, and it "
            "works offline in Excel or a compatible spreadsheet app.</dd>"
            "<dt>Can I change the prices?</dt><dd>Every price flows from the Settings sheet — "
            "labor rate, markup, trip fee and tier multipliers — and every job's hours, materials "
            "and parts list are editable.</dd>"
            "<dt>Where do the starter numbers come from?</dt><dd>The catalog's labor hours and "
            "material costs are researched starter values. They are a starting point to calibrate "
            "against your own job history, not a promise of your market's prices.</dd></dl>"]
    return path, _chrome(h, path, "".join(body), "Plumb Pro Toolkit — Core $99 / Premium $249",
                         "Plumb Pro is a one-time-purchase Excel flat-rate pricing toolkit for plumbing contractors: 108-job catalog (185 in Premium), break-even and overhead calculators, quote and invoice generators."), "0.9"


def _field_reference(h, pages):
    path = "field-reference/"
    prefix = h["rel_prefix"](path)
    body = ["<h1>The free Plumb Pro Field Reference</h1>",
            '<p class="lede">One page for the truck and the job site — free, no email address '
            "required.</p>",
            "<p>The field reference condenses the numbers a plumber reaches for most: code "
            "reminders, pipe materials and joining methods, water heater essentials, drainage "
            "and venting reminders, rough-in dimensions, fixture drain heights, working pressure "
            "ranges, and safety notes. It is the companion sheet to the Plumb Pro toolkit, and it "
            "is free because the fastest way to show how this site works is to hand you something "
            "useful.</p>",
            '<p><a class="btn" href="%sdownloads/plumb-pro-field-reference.pdf">Download the '
            "field reference (PDF)</a></p>" % prefix,
            "<h2>Print it or keep it on your phone</h2>",
            "<p>The sheet is a single PDF page designed to print cleanly on letter paper and to "
            "stay readable on a phone screen. Laminate one for the truck, keep the file on your "
            "phone, and pair it with the <a href=\"%scalculators/\">calculators</a> here when a "
            "job needs the full table instead of the reminder.</p>" % prefix,
            "<h2>What is on it</h2><ul>"
            "<li>Code reminders: slopes, trap arms, venting and cleanout basics.</li>"
            "<li>Pipe materials and joining: copper, PEX, PVC, CPVC and steel at a glance.</li>"
            "<li>Water heaters: sizing reminders, expansion and temperature basics.</li>"
            "<li>Drainage essentials and the quick numbers: rough-ins, drain heights, pressure "
            "ranges.</li><li>Safety notes for gas, water and confined work.</li></ul>",
            h["product_band"](prefix)]
    return path, _chrome(h, path, "".join(body), "Free Plumb Pro Field Reference (PDF)",
                         "Download the free one-page Plumb Pro Field Reference: code reminders, pipe materials, rough-in dimensions, drain heights and pressure ranges for the truck and the job site."), "0.8"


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
            "<p>The site is the free companion to <a href=\"%splumb-pro/\">Plumb Pro</a>, the "
            "flat-rate pricing toolkit for plumbing contractors. The calculators came first as "
            "the toolkit's own worksheets; publishing them free, with their formulas and sources "
            "showing, is how we would want to be sold to.</p>" % prefix,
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
                         "Plumb Pro HQ publishes free plumbing calculators and cost guides built only on published code tables and named methods — no invented numbers. The free companion to the Plumb Pro toolkit."), "0.5"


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
            "<p><strong>No accounts, no forms.</strong> This site has no sign-up, no comment "
            "system and no contact form collecting personal information. The field reference PDF "
            "downloads directly, with no email address required.</p>",
            "<p><strong>Basic analytics.</strong> Like most sites, we may use privacy-respecting "
            "aggregate analytics to count page visits and see which calculators get used, so we "
            "know what to improve. Aggregate counts are not sold or shared, and no advertising "
            "network sets tracking cookies on this site.</p>",
            "<p><strong>Purchases.</strong> Plumb Pro toolkit purchases are handled by Gumroad, "
            "whose own privacy policy governs the checkout. We receive order information needed "
            "to support the product, and nothing else.</p>",
            "<p><strong>Changes.</strong> If this policy changes, the change will be posted on "
            "this page with a new date. This page was last updated December 2026.</p>"]
    return path, _chrome(h, path, "".join(body), "Privacy Policy",
                         "Plumb Pro HQ privacy: calculators run entirely in your browser, no accounts, no forms, no email required for the free download, no ad tracking."), "0.3"


def _contact(h, pages):
    path = "contact/"
    body = ["<h1>Contact</h1>",
            "<p>The fastest way to reach the Plumb Pro HQ team is by email:</p>",
            "<p><strong>[SUPPORT EMAIL — to be added before launch]</strong></p>",
            "<p>Three things worth emailing about:</p><ul>"
            "<li><strong>A number that looks wrong.</strong> Tell us the page, the inputs you "
            "used, and the source you checked against. Confirmed errors are fixed, re-tested and "
            "noted on the page.</li>"
            "<li><strong>Plumb Pro toolkit support</strong> — setup, the Settings sheet, or "
            "calibrating the catalog to your shop.</li>"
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
    out.append(_plumb_pro(h, pages))
    out.append(_field_reference(h, pages))
    out.append(_about(h, pages))
    out.append(_method(h, pages))
    out.append(_privacy(h, pages))
    out.append(_contact(h, pages))
    return out

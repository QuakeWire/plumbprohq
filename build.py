"""Static site builder for Plumb Pro HQ: renders calcs/ page definitions
into dist/ as plain HTML with inline calculator wiring.

Page types:
  * Tool pages        /calculators/<slug>/   (clusters: supply, drainage,
                        heating, gas-pumps, business)
  * Cost pages        /costs/<slug>/         (cluster: cost)
  * Hubs              /, /calculators/, /costs/
  * Trust/product     /plumb-pro/, /field-reference/, /about/, /method/,
                        /privacy/, /contact/
  * sitemap.xml, robots.txt, 404.html

Every number a calculator produces comes from the page's own compute
function and the published tables documented in BUILD-NOTES.md.
"""
import html
import importlib
import json
import os
import re
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
DIST = os.path.join(HERE, "dist")
ASSETS_SRC = os.path.join(HERE, "assets_src")
CONFIG = json.load(open(os.path.join(HERE, "config.json")))
BASE = CONFIG["base_url"].rstrip("/") + "/"
SITE = CONFIG["site_name"]

# Google Analytics 4 measurement ID, from the "ga_id" value in
# config.json; empty means no tracking snippet is emitted on any page.
GA_ID = CONFIG.get("ga_id", "") or ""


def ga_snippet():
    if not GA_ID:
        return ""
    return f"""
<!-- Google tag (gtag.js) -->
<script async src="https://www.googletagmanager.com/gtag/js?id={GA_ID}"></script>
<script>window.dataLayer = window.dataLayer || []; function gtag(){{dataLayer.push(arguments);}} gtag('js', new Date()); gtag('config', '{GA_ID}');</script>"""

CLUSTERS = {
    "supply": ("Supply & Flow", "Water-supply sizing, flow, pressure and friction tools."),
    "drainage": ("Drainage & Vent", "DFU counts, drain and vent sizing, slope and specialty drainage tools."),
    "heating": ("Water Heating", "Tank and tankless sizing, expansion tanks, energy cost and wait-time tools."),
    "gas-pumps": ("Gas & Pumps", "Gas pipe sizing plus sump, ejector, well and pump-head tools."),
    "business": ("Business Tools", "Break-even rate, markup vs margin, flat-rate pricing and job costing for plumbing shops."),
    "cost": ("Job Cost Guides", "What common plumbing jobs cost, computed from a real flat-rate catalog — enter your own numbers."),
}

CALC_MODULES = ["supply", "drainage", "heating", "gaspumps", "costs", "business"]

sitemap = []  # (path, priority)
warnings = []


def esc(s):
    return html.escape(str(s), quote=True)


def load_pages():
    pages = []
    for mod_name in CALC_MODULES:
        try:
            mod = importlib.import_module("calcs." + mod_name)
        except Exception as e:
            warnings.append("module calcs.%s not loaded: %s" % (mod_name, e))
            continue
        for p in getattr(mod, "PAGES", []):
            p = dict(p)
            p["_module"] = mod_name
            pages.append(p)
    return pages


def page_url(p):
    if p["cluster"] == "cost":
        return "costs/%s/" % p["slug"]
    return "calculators/%s/" % p["slug"]


def rel_prefix(path):
    parts = [s for s in path.split("/") if s]
    if path and not path.endswith("/"):
        parts = parts[:-1]  # a file (404.html) lives in its parent directory
    return "../" * len(parts) if parts else "./"


def header(active=""):
    links = [("", "Home"), ("calculators/", "Calculators"), ("costs/", "Cost Guides"),
             ("plumb-pro/", "Plumb Pro Toolkit"), ("field-reference/", "Free Field Sheet"),
             ("about/", "About")]
    nav = "".join('<a href="%s"%s>%s</a>' % (href or "./", "", label) for href, label in links)
    return ('<header class="site"><div class="wrap">'
            '<a class="logo" href="./">Plumb Pro <span>HQ</span></a>'
            '<nav class="main">%s</nav></div></header>' % nav)


def footer():
    return ('<footer class="site"><div class="wrap"><div class="cols">'
            '<div><h3>Plumb Pro HQ</h3><p>Plumbing calculators and cost guides built on the '
            'published IPC, UPC and NFPA 54 tables. Every tool shows its formula, its sources '
            'and a worked example.</p></div>'
            '<div><h3>Calculators</h3><ul>'
            '<li><a href="calculators/">All calculators</a></li>'
            '<li><a href="costs/">Job cost guides</a></li>'
            '<li><a href="method/">Method &amp; sources</a></li></ul></div>'
            '<div><h3>For contractors</h3><ul>'
            '<li><a href="plumb-pro/">Plumb Pro toolkit</a></li>'
            '<li><a href="field-reference/">Free field reference sheet</a></li></ul></div>'
            '<div><h3>Site</h3><ul>'
            '<li><a href="about/">About</a></li>'
            '<li><a href="contact/">Contact</a></li>'
            '<li><a href="privacy/">Privacy</a></li></ul></div>'
            '</div>'
            '<p class="small">Every result on this site is an estimate for planning. Your local '
            'code edition and amendments govern any real installation.</p>'
            '</div></footer>')


def head(title, meta, path, extra=""):
    prefix = rel_prefix(path)
    return ('<!DOCTYPE html><html lang="en"><head><meta charset="utf-8">'
            '<meta name="viewport" content="width=device-width, initial-scale=1">'
            '<title>%s | %s</title>'
            '<meta name="description" content="%s">'
            '<link rel="canonical" href="%s%s">'
            '<link rel="stylesheet" href="%sassets/style.css">%s%s</head>'
            % (esc(title), SITE, esc(meta), BASE, path, prefix, ga_snippet(), extra))


def word_count(p):
    texts = []
    c = p.get("content", {})
    texts += [c.get(k, "") for k in ("intro", "how", "inputs", "rules")]
    texts += [a for _, a in p.get("faq", [])]
    texts += [q for q, _ in p.get("faq", [])]
    plain = re.sub(r"<[^>]+>", " ", " ".join(texts))
    return len(plain.split())


def render_tool(p, all_pages):
    path = page_url(p)
    prefix = rel_prefix(path)
    cluster_name = CLUSTERS[p["cluster"]][0]
    hub = "costs/" if p["cluster"] == "cost" else "calculators/"
    out = [head(p["title"], p["meta"], path)]
    out.append("<body>")
    out.append(header_at(prefix))
    out.append('<main><div class="wrap">')
    out.append('<p class="crumb"><a href="%s">Home</a> &rsaquo; <a href="%s%s">%s</a> &rsaquo; %s</p>'
               % (prefix, prefix, hub, "Cost Guides" if hub == "costs/" else "Calculators", esc(cluster_name)))
    out.append("<h1>%s</h1>" % esc(p["title"]))
    out.append('<p class="lede">%s</p>' % esc(p["summary"]))

    # ---- tool card ----
    out.append('<section class="card tool"><h2>Run the numbers</h2><form id="pp_form" autocomplete="off">')
    groups = {}
    for inp in p["inputs"]:
        groups.setdefault(inp.get("group", ""), []).append(inp)
    for gname, ginps in groups.items():
        if gname:
            out.append("<fieldset><legend>%s</legend>" % esc(gname))
        else:
            out.append("<fieldset>")
        grid = len(ginps) > 3
        if grid:
            out.append('<div class="grid2">')
        for inp in ginps:
            out.append('<div class="field"><label for="in_%s">%s' % (inp["id"], esc(inp["label"])))
            if inp.get("unit"):
                out.append(' <span class="unit">(%s)</span>' % esc(inp["unit"]))
            out.append("</label>")
            if inp["type"] == "select":
                out.append('<select id="in_%s">' % inp["id"])
                for val, lab in inp["options"]:
                    sel = ' selected' if str(inp.get("default")) == str(val) else ""
                    out.append('<option value="%s"%s>%s</option>' % (esc(val), sel, esc(lab)))
                out.append("</select>")
            else:
                out.append('<input type="number" id="in_%s" value="%s" step="%s"%s>'
                           % (inp["id"], inp.get("default", 0), inp.get("step", "any"),
                              (' min="%s"' % inp["min"]) if "min" in inp else ""))
            if inp.get("help"):
                out.append('<div class="help">%s</div>' % esc(inp["help"]))
            out.append("</div>")
        if grid:
            out.append("</div>")
        out.append("</fieldset>")
    out.append("</form>")
    out.append('<div class="results"><h3>Results</h3><table class="out">')
    for o in p["outputs"]:
        unit = ' <span class="unit">%s</span>' % esc(o["unit"]) if o.get("unit") else ""
        out.append('<tr><td>%s%s</td><td class="val" id="out_%s">—</td></tr>'
                   % (esc(o["label"]), unit, o["id"]))
    out.append("</table>")
    out.append('<div id="verdict" class="verdict ok" style="display:none"></div>')
    out.append('<div class="btnrow"><button type="button" class="btn secondary" id="pp_print">Print this calculation</button></div>')
    out.append("</div></section>")

    # ---- formula ----
    out.append('<section><h2>The formula and the tables behind it</h2><div class="formula">%s</div></section>'
               % p["formula_html"])

    # ---- reference table ----
    rt = p.get("ref_table")
    if rt:
        out.append('<section><h2>Reference table</h2><table class="ref"><caption>%s</caption><thead><tr>%s</tr></thead><tbody>'
                   % (esc(rt["caption"]), "".join("<th>%s</th>" % esc(h) for h in rt["head"])))
        for row in rt["rows"]:
            out.append("<tr>%s</tr>" % "".join("<td>%s</td>" % esc(c) for c in row))
        out.append("</tbody></table></section>")

    # ---- worked example ----
    out.append('<section><h2>Worked example</h2><div class="example">%s</div></section>' % p["example_html"])

    # ---- supporting content ----
    c = p["content"]
    out.append("<section><h2>About this calculator</h2>%s</section>" % c["intro"])
    out.append("<section><h2>How it works</h2>%s</section>" % c["how"])
    out.append("<section><h2>The inputs, explained</h2>%s</section>" % c["inputs"])
    out.append("<section><h2>Rules, code notes and limits</h2>%s</section>" % c["rules"])

    # ---- product band (business + cost pages convert; sizing pages get the magnet) ----
    if p["cluster"] in ("business", "cost"):
        out.append(product_band(prefix))
    else:
        out.append(magnet_band(prefix))

    # ---- FAQ ----
    if p.get("faq"):
        out.append('<section><h2>Questions</h2><dl class="faq">')
        for q, a in p["faq"]:
            out.append("<dt>%s</dt><dd>%s</dd>" % (esc(q), a))
        out.append("</dl></section>")

    # ---- sources + stamp ----
    out.append('<section><h2>Sources</h2><ul>')
    for s in p["sources"]:
        out.append("<li>%s</li>" % esc(s))
    out.append("</ul>")
    out.append('<p class="stamp">Verified %s against the sources above. '
               'This page is an estimate for planning; your local code edition and amendments govern.</p>'
               % CONFIG["verified_date"])
    out.append("</section>")

    # ---- related ----
    rel_slugs = p.get("related") or [q["slug"] for q in all_pages if q["cluster"] == p["cluster"] and q["slug"] != p["slug"]][:4]
    by_slug = {q["slug"]: q for q in all_pages}
    rel = [by_slug[s] for s in rel_slugs if s in by_slug][:4]
    if rel:
        out.append('<section><h2>Related tools</h2><div class="cards">')
        for q in rel:
            out.append('<div class="tcard"><h3><a href="%s%s">%s</a></h3><p>%s</p></div>'
                       % (prefix, page_url(q), esc(q["title"]), esc(q["summary"])))
        out.append("</div></section>")

    out.append("</div></main>")
    out.append(footer_at(prefix))

    # ---- calculator wiring + FAQ schema ----
    spec = {
        "inputs": [{"id": i["id"], "type": i["type"], "default": i.get("default", 0)} for i in p["inputs"]],
        "outputs": [{"id": o["id"], "type": o.get("type", "number"), "decimals": o.get("decimals", 2)} for o in p["outputs"]],
    }
    faq_ld = ""
    if p.get("faq"):
        faq_ld = ('<script type="application/ld+json">%s</script>' % json.dumps({
            "@context": "https://schema.org", "@type": "FAQPage",
            "mainEntity": [{"@type": "Question", "name": q,
                            "acceptedAnswer": {"@type": "Answer", "text": re.sub(r"<[^>]+>", "", a)}}
                           for q, a in p["faq"]]}))
    out.append('<script>window.PP_CALC = %s;\nPP_CALC.compute = %s;</script>'
               % (json.dumps(spec), p["compute_js"]))
    out.append('<script src="%sassets/calc.js"></script>' % prefix)
    if faq_ld:
        out.append(faq_ld)
    out.append("</body></html>")
    wc = word_count(p)
    if wc < 600:
        warnings.append("WORD COUNT %s: %d words (< 600)" % (p["slug"], wc))
    return path, "\n".join(out)


def footer_at(prefix):
    f = footer()
    return f.replace('href="', 'href="%s' % prefix).replace('href="%s./' % prefix, 'href="%s' % prefix)


def header_at(prefix):
    hd = header()
    return hd.replace('href="', 'href="%s' % prefix).replace('href="%s./' % prefix, 'href="%s' % prefix)


def product_band(prefix):
    return ('<section class="band product"><h2>The full pricing system behind these numbers</h2>'
            '<p>These free tools run the same maths as <strong>Plumb Pro</strong>, the flat-rate '
            'pricing toolkit for plumbing contractors: a 108-job priced catalog (185 jobs in Premium), '
            'overhead and break-even calculators, estimating, quote and invoice generators, and job '
            'costing — one Excel workbook, no subscription.</p>'
            '<p><strong>Core — $99</strong> (one-time) &nbsp;·&nbsp; <strong>Premium — $249</strong> (one-time, adds the '
            'shop-system modules, forms, scripts and marketing pack)</p>'
            '<p><a class="btn" href="%splumb-pro/">See what is inside Plumb Pro</a></p></section>' % prefix)


def magnet_band(prefix):
    return ('<section class="band magnet"><h2>Free download: the Plumb Pro Field Reference</h2>'
            '<p>One page for the truck and the job site: code reminders, pipe materials and joining '
            'methods, water heater and drainage essentials, safety notes, and the quick numbers — '
            'rough-in dimensions, drain heights, pressure ranges. Print it or keep it on your phone.</p>'
            '<p><a class="btn secondary" href="%sfield-reference/">Get the free field reference (PDF)</a></p></section>' % prefix)


def write(path, content):
    full = os.path.join(DIST, path)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    with open(os.path.join(full, "index.html") if not path.endswith((".xml", ".txt", ".html")) else full, "w") as f:
        f.write(content)


def build():
    if os.path.isdir(DIST):
        shutil.rmtree(DIST)
    os.makedirs(DIST)
    shutil.copytree(os.path.join(ASSETS_SRC), os.path.join(DIST, "assets"),
                    ignore=shutil.ignore_patterns("downloads"))
    os.makedirs(os.path.join(DIST, "downloads"), exist_ok=True)
    shutil.copy(os.path.join(ASSETS_SRC, "downloads", "plumb-pro-field-reference.pdf"),
                os.path.join(DIST, "downloads", "plumb-pro-field-reference.pdf"))

    pages = load_pages()
    by_slug = {}
    for p in pages:
        if p["slug"] in by_slug:
            warnings.append("DUPLICATE SLUG: %s" % p["slug"])
        by_slug[p["slug"]] = p

    for p in pages:
        path, content = render_tool(p, pages)
        write(path, content)
        sitemap.append((path, "0.8"))

    import hubs
    for path, content, prio in hubs.render(pages, helpers()):
        write(path, content)
        sitemap.append((path, prio))

    # 404
    write("404.html", head("Page not found", "Page not found", "404.html") +
          "<body>" + header_at("./") + '<main><div class="wrap"><h1>Page not found</h1>'
          '<p>That page is not here. Try the <a href="./calculators/">calculator index</a>.</p>'
          "</div></main>" + footer_at("./") + "</body></html>")

    sm = ['<?xml version="1.0" encoding="UTF-8"?>',
          '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for path, prio in sorted(set(sitemap)):
        sm.append("<url><loc>%s%s</loc><priority>%s</priority></url>" % (BASE, path, prio))
    sm.append("</urlset>")
    with open(os.path.join(DIST, "sitemap.xml"), "w") as f:
        f.write("\n".join(sm))
    with open(os.path.join(DIST, "robots.txt"), "w") as f:
        f.write("User-agent: *\nAllow: /\n\nSitemap: %ssitemap.xml\n" % BASE)
    # CNAME: GitHub Pages custom domain = host of base_url
    with open(os.path.join(DIST, "CNAME"), "w") as f:
        f.write(BASE.split("://", 1)[-1].split("/")[0] + "\n")

    print("Built %d tool/cost pages + hubs -> dist/" % len(pages))
    for w in warnings:
        print("WARNING:", w)


def helpers():
    return {"head": head, "header": header, "header_at": header_at, "footer_at": footer_at, "esc": esc,
            "page_url": page_url, "CLUSTERS": CLUSTERS, "product_band": product_band,
            "magnet_band": magnet_band, "CONFIG": CONFIG, "BASE": BASE, "rel_prefix": rel_prefix}


if __name__ == "__main__":
    build()

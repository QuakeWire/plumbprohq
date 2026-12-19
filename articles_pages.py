# -*- coding: utf-8 -*-
"""Homeowner articles for Plumb Pro HQ.

One JSON file per article in articles/:
  {slug, title, date (YYYY-MM-DD), excerpt, sources: [URLs], body_html}

Rendered through hubs.render() (same pattern as tools_pages):
  /articles/                index, newest first
  /articles/<slug>/         one page per article

Every article page carries a visible Sources list built from the JSON
sources field (URLs, linked) and the site's standing estimate-for-
planning stamp. Sitemap: index 0.8, articles 0.7 (assigned here via the
(priority) element of each returned tuple).
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
ARTICLES_DIR = os.path.join(HERE, "articles")

MONTHS = ["January", "February", "March", "April", "May", "June", "July",
          "August", "September", "October", "November", "December"]


def load_articles():
    arts = []
    if os.path.isdir(ARTICLES_DIR):
        for fn in sorted(os.listdir(ARTICLES_DIR)):
            if not fn.endswith(".json"):
                continue
            with open(os.path.join(ARTICLES_DIR, fn)) as f:
                arts.append(json.load(f))
    # Newest first; slug breaks same-date ties deterministically.
    arts.sort(key=lambda a: (a["date"], a["slug"]), reverse=True)
    return arts


def _fmt_date(iso):
    y, m, d = iso.split("-")
    return "%s %d, %s" % (MONTHS[int(m) - 1], int(d), y)


def _chrome(h, path, body, title, meta):
    prefix = h["rel_prefix"](path)
    return (h["head"](title, meta, path, "") + "<body>" + h["header_at"](prefix) +
            '<main><div class="wrap">' + body + "</div></main>" +
            h["footer_at"](prefix) + "</body></html>")


def _sources_block(h, urls):
    out = ['<section><h2>Sources</h2><ul>']
    for u in urls:
        out.append('<li><a href="%s">%s</a></li>' % (h["esc"](u), h["esc"](u)))
    out.append("</ul>"
               '<p class="stamp">This article is general information and an '
               "estimate for planning. Your local code edition and amendments "
               "govern any real installation, and licensed work should be done "
               "or checked by a licensed plumber.</p></section>")
    return "".join(out)


def _article_page(h, a):
    path = "articles/%s/" % a["slug"]
    prefix = h["rel_prefix"](path)
    body = ['<p class="crumb"><a href="%s">Home</a> &rsaquo; '
            '<a href="%sarticles/">Articles</a> &rsaquo; %s</p>'
            % (prefix, prefix, h["esc"](a["title"])),
            "<h1>%s</h1>" % h["esc"](a["title"]),
            '<p class="small">Published %s</p>' % _fmt_date(a["date"]),
            '<p class="lede">%s</p>' % h["esc"](a["excerpt"]),
            a["body_html"],
            _sources_block(h, a["sources"])]
    return path, _chrome(h, path, "".join(body), a["title"], a["excerpt"]), "0.7"


def _index_page(h, arts):
    path = "articles/"
    prefix = h["rel_prefix"](path)
    body = ["<h1>Homeowner plumbing articles</h1>",
            '<p class="lede">Plain-language explainers on the plumbing '
            "questions homeowners actually run into — why the bill moved, "
            "what that noise means, what to maintain and when, and when the "
            "honest answer is to call a pro. Every article lists its "
            "sources.</p>"]
    if arts:
        body.append('<div class="cards">')
        for a in arts:
            body.append('<div class="tcard"><h3><a href="%s/">%s</a></h3>'
                        '<p class="small">%s</p><p>%s</p></div>'
                        % (a["slug"], h["esc"](a["title"]),
                           _fmt_date(a["date"]), h["esc"](a["excerpt"])))
        body.append("</div>")
    else:
        body.append("<p>No articles yet — the first one is on its way.</p>")
    body.append(h["magnet_band"](prefix))
    return path, _chrome(h, path, "".join(body), "Homeowner Plumbing Articles",
                         "Plain-language homeowner plumbing articles from Plumb Pro HQ: symptoms, causes, maintenance and when to call a pro — every article sourced."), "0.8"


def render(h, pages):
    arts = load_articles()
    out = [_index_page(h, arts)]
    for a in arts:
        out.append(_article_page(h, a))
    return out

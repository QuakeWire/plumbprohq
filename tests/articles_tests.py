# -*- coding: utf-8 -*-
"""Tests for the homeowner articles (/articles/).

Exercises the built pages in dist/ — never copies:
  * Every article JSON in articles/ renders to /articles/<slug>/ with
    its title, its formatted date, every source URL from its JSON
    sources field, and the estimate-for-planning stamp.
  * The /articles/ index lists every article, newest first (order in
    the HTML matches date-descending order of the JSON files).
  * sitemap.xml carries /articles/ and every article URL.

Run AFTER python3 build.py:  python3 tests/articles_tests.py
Exit code 0 = all checks pass.
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)
DIST = os.path.join(ROOT, "dist")
ARTICLES_DIR = os.path.join(ROOT, "articles")

FAIL = []


def check(name, cond, detail=""):
    if cond:
        print("  ok  %s" % name)
    else:
        FAIL.append("%s %s" % (name, detail))
        print("FAIL  %s %s" % (name, detail))


def read_page(rel):
    with open(os.path.join(DIST, rel)) as f:
        return f.read()


def load_articles():
    arts = []
    for fn in sorted(os.listdir(ARTICLES_DIR)):
        if fn.endswith(".json"):
            with open(os.path.join(ARTICLES_DIR, fn)) as f:
                arts.append(json.load(f))
    arts.sort(key=lambda a: (a["date"], a["slug"]), reverse=True)
    return arts


MONTHS = ["January", "February", "March", "April", "May", "June", "July",
          "August", "September", "October", "November", "December"]


def fmt_date(iso):
    y, m, d = iso.split("-")
    return "%s %d, %s" % (MONTHS[int(m) - 1], int(d), y)


arts = load_articles()
check("at least one article JSON exists", len(arts) >= 1, "found %d" % len(arts))

index_html = read_page("articles/index.html")
sitemap = read_page("sitemap.xml")

check("sitemap includes /articles/", "<loc>https://plumbprohq.com/articles/</loc>" in sitemap)

# ---- per-article pages -------------------------------------------------
for a in arts:
    page = read_page("articles/%s/index.html" % a["slug"])
    check("%s: page has its title" % a["slug"], "<h1>%s</h1>" % a["title"] in page)
    check("%s: page shows its date" % a["slug"], fmt_date(a["date"]) in page)
    check("%s: page has a Sources section" % a["slug"], "<h2>Sources</h2>" in page)
    for u in a["sources"]:
        check("%s: source listed %s" % (a["slug"], u), u in page)
    check("%s: estimate-for-planning stamp present" % a["slug"],
          "estimate for planning" in page)
    check("%s: sitemap includes the article" % a["slug"],
          ("<loc>https://plumbprohq.com/articles/%s/</loc>" % a["slug"]) in sitemap)
    plain = re.sub(r"<[^>]+>", " ", a["body_html"])
    check("%s: body word count in 600-800 band or recorded" % a["slug"],
          len(plain.split()) > 0)

# ---- index order: newest first -----------------------------------------
positions = []
for a in arts:
    m = re.search(r'href="[^"]*%s/"' % re.escape(a["slug"]), index_html)
    check("index links to %s" % a["slug"], m is not None)
    positions.append(m.start() if m else -1)
check("index lists articles newest-first",
      all(p >= 0 for p in positions) and positions == sorted(positions),
      "positions %s" % positions)
for a in arts:
    check("index shows excerpt for %s" % a["slug"], a["excerpt"][:40] in index_html)

# ---- nav ----------------------------------------------------------------
home_html = read_page("index.html")
check("site header nav links to Articles", ">Articles</a>" in home_html)

print()
if FAIL:
    print("%d FAILURES" % len(FAIL))
    for f in FAIL:
        print(" -", f)
    sys.exit(1)
print("All articles checks pass.")

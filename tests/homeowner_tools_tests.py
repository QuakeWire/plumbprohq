# -*- coding: utf-8 -*-
"""Tests for the Dec 18, 2026 homeowner tools (/tools/).

Exercises the ACTUAL shipped code and data extracted from the built
pages in dist/ — never copies:
  * Guess the Repair deck prices == the Good price recomputed from
    calcs/costs.py compute functions at each page's default inputs
    (defaults: $125/hr, 35% markup, $89 trip fee).
  * Guess scoring math on hand-computed cases; weekly round is
    deterministic, 5 distinct jobs.
  * Home Health weights sum to exactly 100; renormalization with
    Doesn't-apply and Not-sure answers on hand-computed cases.
  * DIY deck: exactly 20 scenarios; every gas / main-sewer / slab /
    water-heater-install / backflow scenario is a PRO verdict;
    DIY-with-caution counts as a correct DIY call.
  * Water Heater Clock math on the brief's hand cases.
  * Internal link check over all of dist/; sitemap carries the 5 URLs.

Run AFTER python3 build.py:  python3 tests/homeowner_tools_tests.py
Exit code 0 = all checks pass.
"""
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)
DIST = os.path.join(ROOT, "dist")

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


def extract_var(html, varname, end_marker):
    start = html.index("var %s = " % varname) + len("var %s = " % varname)
    end = html.index(end_marker, start)
    return html[start:end].rstrip().rstrip(";")


def extract_engine(html, tag):
    a = html.index("/* === %s ENGINE START === */" % tag)
    b = html.index("/* === %s ENGINE END === */" % tag)
    return html[a:b]


def run_node(js):
    tmp = os.path.join(HERE, "_tools_run.js")
    with open(tmp, "w") as f:
        f.write(js)
    try:
        r = subprocess.run(["node", tmp], capture_output=True, text=True, timeout=120)
    finally:
        os.remove(tmp)
    if r.returncode != 0:
        raise RuntimeError("node failed: %s %s" % (r.stdout, r.stderr))
    return json.loads(r.stdout.strip().splitlines()[-1])


# ---------------------------------------------------------------- decks
guess_html = read_page("tools/guess-the-repair/index.html")
health_html = read_page("tools/home-health-score/index.html")
diy_html = read_page("tools/diy-or-call-a-pro/index.html")
clock_html = read_page("tools/water-heater-clock/index.html")

gr_deck = json.loads(extract_var(guess_html, "GR_DECK", ";\nvar GR_PREFIX"))
hh_items = json.loads(extract_var(health_html, "HH_ITEMS", ";\nvar HH_PREFIX"))
dp_deck = json.loads(extract_var(diy_html, "DP_DECK", ";\n/* === DP ENGINE"))

print("Deck sizes: guess=%d health=%d diy=%d" % (len(gr_deck), len(hh_items), len(dp_deck)))
check("guess deck >= 10 jobs", len(gr_deck) >= 10)
check("health checklist == 16 items", len(hh_items) == 16)
check("diy deck == 20 scenarios", len(dp_deck) == 20)
check("health weights sum to exactly 100", sum(i["w"] for i in hh_items) == 100,
      "sum=%s" % sum(i["w"] for i in hh_items))

split = {"diy": 0, "caution": 0, "pro": 0}
for sc in dp_deck:
    split[sc["v"]] += 1
print("DIY verdict split:", split)
check("diy split has all three verdicts", all(v > 0 for v in split.values()))

HAZARDS = ["gas", "sewer line", "slab", "water heater", "backflow"]
bad = [sc["s"] for sc in dp_deck
       if any(k in sc["s"].lower() for k in HAZARDS) and sc["v"] != "pro"]
check("every hazard scenario is a PRO verdict", not bad, "; ".join(bad))

# ------------------------------------------------- guess prices from costs.py
from build import load_pages  # noqa: E402

pages = {p["slug"]: p for p in load_pages() if p["cluster"] == "cost"}
cases_js = ["var cases=[];"]
expect = {}
for job in gr_deck:
    p = pages[job["u"]]
    inputs = {i["id"]: i.get("default", 0) for i in p["inputs"]}
    cases_js.append("cases.push({slug:%s, inputs:%s}); cases[cases.length-1].compute = %s;"
                    % (json.dumps(job["u"]), json.dumps(inputs), p["compute_js"]))
    expect[job["u"]] = job["p"]
cases_js.append("var out={}; cases.forEach(function(c){ out[c.slug]=c.compute(c.inputs).good; });"
                " console.log(JSON.stringify(out));")
goods = run_node("\n".join(cases_js))
for job in gr_deck:
    got = goods[job["u"]]
    check("guess price == cost-guide Good (%s)" % job["u"],
          abs(got - job["p"]) < 0.005, "deck=%s recomputed=%s" % (job["p"], got))

# ------------------------------------------------------- engine assertions
js = []
js.append("var GR_DECK = %s;" % json.dumps(gr_deck))
js.append(extract_engine(guess_html, "GR"))
js.append("var HH_ITEMS = %s;" % json.dumps(hh_items))
js.append(extract_engine(health_html, "HH"))
js.append("var DP_DECK = %s;" % json.dumps(dp_deck))
js.append(extract_engine(diy_html, "DP"))
js.append(extract_engine(clock_html, "WH"))
js.append(r"""
var R = {};
var s1 = grScore(100, 100); R.gr_exact = [s1.err, s1.points];
var s2 = grScore(110, 100); R.gr_10over = [Math.round(s2.err), s2.points];
var s3 = grScore(50, 100);  R.gr_half = [Math.round(s3.err), s3.points];
var s4 = grScore(250, 100); R.gr_way = [s4.points];
var w1 = grWeeklyIndices("2026-12-18", 5, GR_DECK.length);
var w2 = grWeeklyIndices("2026-12-18", 5, GR_DECK.length);
R.gr_week_same = JSON.stringify(w1) === JSON.stringify(w2);
R.gr_week_len = w1.length;
R.gr_week_distinct = (function(){var seen={},n=0;w1.forEach(function(i){if(!seen[i]){seen[i]=1;n++;}});return n;})();

var allUp = HH_ITEMS.map(function(){return "up";});
R.hh_all_up = hhScore(allUp).score;
var firstOver = allUp.slice(); firstOver[0] = "over";
var hf = hhScore(firstOver);
R.hh_first_over = [hf.score, hf.earned, hf.applicable, hf.priorities[0]];
var firstNa = allUp.slice(); firstNa[0] = "na";
var hn = hhScore(firstNa);
R.hh_first_na = [hn.score, hn.applicable];
var firstUnsure = allUp.slice(); firstUnsure[0] = "unsure";
R.hh_first_unsure = hhScore(firstUnsure).score;
R.hh_bands = [hhBand(90), hhBand(70), hhBand(50), hhBand(20)];

R.dp_caution_counts_diy = dpCorrect("diy", "caution");
R.dp_pro_not_diy = dpCorrect("diy", "pro");
var perfect = DP_DECK.map(function(sc, i){ return {idx: i, call: sc.v === "pro" ? "pro" : "diy"}; });
R.dp_perfect = dpGrade(perfect).correct;

var c1 = whClock("gas_tank", 2016, "sometimes", [], 2026);
R.wh_case1 = [c1.age, c1.remLo, c1.remHi];
var c2 = whClock("tankless_gas", 2024, "yearly", [], 2026);
R.wh_case2 = [c2.age, c2.band];
var c3 = whClock("gas_tank", 2005, "never", ["base"], 2026);
R.wh_case3 = [c3.age, c3.band, c3.baseLeak];
var c4 = whClock("heatpump_tank", 2020, "yearly", [], 2026);
R.wh_case4 = [c4.lo, c4.hi, c4.band];
console.log(JSON.stringify(R));
""")
R = run_node("\n".join(js))

check("grScore exact guess = 0% err, 100 pts", R["gr_exact"] == [0, 100], str(R["gr_exact"]))
check("grScore 10% over = 90 pts", R["gr_10over"] == [10, 90], str(R["gr_10over"]))
check("grScore half price = 50% err, 50 pts", R["gr_half"] == [50, 50], str(R["gr_half"]))
check("grScore 2.5x guess floors at 0 pts", R["gr_way"] == [0], str(R["gr_way"]))
check("weekly round deterministic", R["gr_week_same"] is True)
check("weekly round = 5 distinct jobs", R["gr_week_len"] == 5 and R["gr_week_distinct"] == 5)
check("hh all up-to-date = 100", R["hh_all_up"] == 100, str(R["hh_all_up"]))
check("hh first item overdue (w8) = 92, priority is that item",
      R["hh_first_over"] == [92, 92, 100, 0], str(R["hh_first_over"]))
check("hh first item N/A renormalizes to 100 on 92 applicable pts",
      R["hh_first_na"] == [100, 92], str(R["hh_first_na"]))
check("hh first item Not sure (half of 8) = 96", R["hh_first_unsure"] == 96, str(R["hh_first_unsure"]))
check("hh bands", R["hh_bands"] == ["Well kept", "Mostly sound", "Falling behind", "At risk"],
      str(R["hh_bands"]))
check("dp caution counts as correct DIY call", R["dp_caution_counts_diy"] is True)
check("dp pro is not a DIY call", R["dp_pro_not_diy"] is False)
check("dp perfect calls grade 20/20", R["dp_perfect"] == 20, str(R["dp_perfect"]))
check("wh 2016 gas tank in Dec 2026: age 10, remaining 0-5 yrs",
      R["wh_case1"] == [10, 0, 5], str(R["wh_case1"]))
check("wh 2024 tankless, yearly maint, no signs: age 2, Low",
      R["wh_case2"] == [2, "Low"], str(R["wh_case2"]))
check("wh past-range tank with water at base: Plan now",
      R["wh_case3"] == [21, "Plan now", True], str(R["wh_case3"]))
check("wh heat pump tank follows 10-15 storage range, young+kept = Low",
      R["wh_case4"] == [10, 15, "Low"], str(R["wh_case4"]))

# ------------------------------------------------------------ links + sitemap
html_files = []
for root, _dirs, files in os.walk(DIST):
    for f in files:
        if f.endswith(".html"):
            html_files.append(os.path.join(root, f))
broken = []
for hf in html_files:
    rel_dir = os.path.relpath(os.path.dirname(hf), DIST)
    with open(hf) as f:
        content = f.read()
    for m in re.finditer(r'href="([^"]+)"', content):
        url = m.group(1)
        if url.startswith(("http", "mailto:", "#")) or url == "":
            continue
        url = url.split("#")[0].split("?")[0]
        if not url:
            continue
        target = os.path.normpath(os.path.join(DIST, rel_dir, url)) if rel_dir != "." \
            else os.path.normpath(os.path.join(DIST, url))
        if os.path.isdir(target):
            ok = os.path.exists(os.path.join(target, "index.html"))
        else:
            ok = os.path.exists(target)
        if not ok:
            broken.append("%s -> %s" % (os.path.relpath(hf, DIST), url))
check("internal link check over dist/: 0 broken (%d files)" % len(html_files),
      not broken, "; ".join(broken[:10]))

with open(os.path.join(DIST, "sitemap.xml")) as f:
    sm = f.read()
for u in ["tools/", "tools/guess-the-repair/", "tools/home-health-score/",
          "tools/diy-or-call-a-pro/", "tools/water-heater-clock/"]:
    check("sitemap includes /%s" % u, ("https://plumbprohq.com/" + u) in sm)

print()
if FAIL:
    print("FAILURES: %d" % len(FAIL))
    return_code = 1
else:
    print("All homeowner-tools checks pass.")
    return_code = 0
sys.exit(return_code)

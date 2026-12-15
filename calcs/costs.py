# -*- coding: utf-8 -*-
"""Plumb Pro HQ — job cost guides (cluster "cost", kind "cost").

Every page runs the Plumb Pro catalog math from FORMAT.md:
  price  = labor hours x labor rate + material cost x (1 + markup)
  Good   = base price + trip fee
  Better = Good x 1.25
  Best   = Good x 1.5
Defaults: labor rate $125/hr, material markup 35%, trip fee $89 — all
editable on the page under "Your rates". The scope menus carry the Plumb
Pro catalog starter labor hours and material costs named in the brief;
the two model pages (sewer line replacement, bathroom rough-in) use
clearly labelled starter estimating assumptions instead, as noted on
those pages and in their "what this covers" output.
"""
import json

ANGI_SOURCE = ("Angi 2026 national plumbing data (public cross-check): average plumbing repair "
               "$341 across 94,386 projects; plumber hourly rates $45-$200 by licence level.")
CATALOG_SOURCE = ("Plumb Pro flat-rate catalog starter values: the labor hours and material "
                  "costs listed in the scope menu on this page.")
MODEL_SOURCE = ("Starter estimating model shown on this page: the per-foot / per-fixture labor "
                "and material values are stated on the page so the math can be checked; they "
                "are estimating assumptions, not published prices.")

CATALOG_NOTE = ("The labor hours and material dollars in the scope menu are Plumb Pro catalog "
                "starter values \u2014 change the rates to your market; the hours and materials "
                "are editable in the full toolkit. This free page demonstrates the math with the "
                "catalog's starters, so a homeowner can sanity-check a written quote line by line "
                "and a contractor can see exactly how a flat-rate catalog price is built before "
                "deciding whether the full workbook is worth it. Nothing here is a quote for your "
                "house: it is the catalog task, priced at the rates you enter.")

MODEL_NOTE = ("The values in this model are starter estimating assumptions shown so the visitor "
              "can see the math \u2014 they are not published prices and they are not a catalog. "
              "In the full Plumb Pro toolkit you would price this work from your own production "
              "rates: your crew's real pace on this kind of job, your supplier's real prices, and "
              "your market's permit and inspection costs. Use this page to understand the shape "
              "of the price and to check a written quote against a transparent model, then adjust "
              "the three rate inputs to your market before drawing any conclusion.")

MATH_NOTE = ("The math is the Plumb Pro catalog math, and it never changes from page to page. "
             "Labor dollars are the catalog labor hours multiplied by the labor rate you enter. "
             "Material dollars are the catalog material cost multiplied by one plus your markup, "
             "so a 35 percent markup turns $100 of material into $135. Labor plus materials is "
             "the base price. The Good price is the base price plus the trip fee. Better is the "
             "Good price multiplied by 1.25 and Best is the Good price multiplied by 1.5. Change "
             "any rate and every line moves together, which is the point: the structure is fixed, "
             "the rates are yours.")

RATES_NOTE = ("The three inputs under Your rates are the only numbers this page lets you edit, "
              "and they matter more than the scope menu. The labor rate is what an hour of a "
              "licensed plumber's time costs in your market, fully loaded or as a billing rate, "
              "depending on how you want to use the page. The material markup covers procurement, "
              "truck stock, warranty returns and the parts that never make it onto an invoice. "
              "The trip fee is the charge for getting a stocked truck and a licensed tech to the "
              "door. The defaults \u2014 $125 an hour, 35 percent markup, $89 trip fee \u2014 are "
              "mid-market starters, not recommendations.")

FAIR_NOTE = ("What the tiers mean in the Plumb Pro system: Good is the repair exactly as scoped, "
             "done to code with standard materials. Better is the Good price times 1.25, the tier "
             "the toolkit uses for upgraded materials and a longer warranty. Best is the Good price "
             "times 1.5, the premium tier for the best materials, the longest warranty and the "
             "extras bundled in. They are the toolkit's package multipliers, stated openly, not "
             "three different jobs. A fair written quote should itemize the task, the fixture or "
             "material grade, what is excluded, the warranty in writing, and whether permits and "
             "inspection are included. Ask what happens to the price if the wall or floor has to "
             "be opened, who patches afterward, and whether the diagnostic fee is credited toward "
             "the repair. As a public cross-check, Angi's published 2026 national data puts the "
             "average plumbing repair at $341 across 94,386 projects and plumber hourly rates at "
             "$45-$200 by licence level; a specialized job on this page can fairly sit well above "
             "that all-repairs average. This page is an estimate for planning, not a quote, and "
             "your local code edition and amendments govern any real installation.")

FORMULA_HTML = ("<p>Price = labor hours &times; labor rate + material cost &times; (1 + markup). "
                "Good = base price + trip fee. Better = Good &times; 1.25. Best = Good &times; 1.5. "
                "Defaults: $125/hr labor, 35% material markup, $89 trip fee \u2014 all editable "
                "under Your rates.</p>")


def _rates():
    return [
        {"id": "labor_rate", "label": "Labor rate", "type": "number", "unit": "$/hr",
         "default": 125, "step": 1, "min": 0, "group": "Your rates",
         "help": "Your market's billing rate for a licensed plumber. Default $125/hr."},
        {"id": "material_markup", "label": "Material markup", "type": "number", "unit": "%",
         "default": 35, "step": 1, "min": 0, "group": "Your rates",
         "help": "Markup applied to catalog material cost. Default 35%."},
        {"id": "trip_fee", "label": "Trip fee", "type": "number", "unit": "$",
         "default": 89, "step": 1, "min": 0, "group": "Your rates",
         "help": "Fee added once to the base price to get the Good price. Default $89."},
    ]


def _outputs():
    return [
        {"id": "labor", "label": "Labor", "unit": "$", "decimals": 2},
        {"id": "materials", "label": "Materials with markup", "unit": "$", "decimals": 2},
        {"id": "base", "label": "Base price (labor + materials)", "unit": "$", "decimals": 2},
        {"id": "good", "label": "Good", "unit": "$", "decimals": 2},
        {"id": "better", "label": "Better (Good x 1.25)", "unit": "$", "decimals": 2},
        {"id": "best", "label": "Best (Good x 1.5)", "unit": "$", "decimals": 2},
        {"id": "covers", "label": "What this covers", "type": "text"},
    ]


def _js_tail(covers_expr, verdict_expr):
    lines = []
    lines.append("var labor=hrs*v.labor_rate; var materials=mat*(1+v.material_markup/100); "
                 "var base=labor+materials; var good=base+v.trip_fee; var better=good*1.25; "
                 "var best=good*1.5;")
    lines.append("return {labor: labor, materials: materials, base: base, good: good, "
                 "better: better, best: best, covers: %s, verdict: 'ok', verdict_text: %s};"
                 % (covers_expr, verdict_expr))
    return lines


_GENERIC_VERDICT = ("'Good is the scoped job at your rates, trip fee included. "
                    "Better and Best are the Plumb Pro package tiers.'")


def _js_options(spec):
    names = {}
    for val, _lab in spec["options"]:
        names[val] = spec["names"][val]
    lines = ["function compute(v){"]
    lines.append("var NAMES=%s;" % json.dumps(names))
    addons = spec.get("addons", [])
    if addons:
        addnames = {}
        for a in addons:
            addnames[a["id"]] = a["name"]
        lines.append("var ADDNAMES=%s;" % json.dumps(addnames))
    lines.append("var p=String(v.scope).split('|'); var hrs=parseFloat(p[0])||0; "
                 "var mat=parseFloat(p[1])||0; var names=[]; "
                 "var main=NAMES[String(v.scope)]; if(main){names.push(main);}")
    for a in addons:
        aid = a["id"]
        lines.append("var q_%s=String(v.%s).split('|'); hrs+=parseFloat(q_%s[0])||0; "
                     "mat+=parseFloat(q_%s[1])||0; if(String(v.%s)!=='0|0')"
                     "{names.push(ADDNAMES['%s']);}"
                     % (aid, aid, aid, aid, aid, aid))
    ca = spec.get("count_addon")
    if ca:
        lines.append("var cnt=v.%s||0; if(cnt>0){hrs+=cnt*%s; mat+=cnt*%s; "
                     "names.push(cnt+' x %s');}"
                     % (ca["id"], repr(ca["hrs"]), repr(ca["mat"]), ca["name"]))
    covers_expr = ("names.join('; ')+'. Priced from Plumb Pro catalog starter labor hours "
                   "and material costs at the rates you entered.'")
    if spec.get("trip_share"):
        verdict_expr = ("'The trip fee is $'+v.trip_fee.toFixed(2)+' of the $'+good.toFixed(2)+"
                        "' Good price \\u2014 '+(100*v.trip_fee/good).toFixed(1)+'% of what you pay. "
                        "On a flat-rate job that fee is already inside the Good price, not added twice.'")
    else:
        verdict_expr = _GENERIC_VERDICT
    lines += _js_tail(covers_expr, verdict_expr)
    lines.append("}")
    return "\n".join(lines)


def _build(spec):
    inputs = []
    if spec["mode"] == "options":
        inputs.append({"id": "scope", "label": spec.get("scope_label", "Scope of work"),
                       "type": "select", "group": "The job",
                       "options": spec["options"], "default": spec["options"][0][0],
                       "help": spec.get("scope_help",
                                        "Plumb Pro catalog starter values \u2014 change the rates "
                                        "to your market; the hours and materials are editable in "
                                        "the full toolkit.")})
        for a in spec.get("addons", []):
            inputs.append({"id": a["id"], "label": a["label"], "type": "select",
                           "group": "The job",
                           "options": [["0|0", "No"], [a["value"], "Yes"]],
                           "default": "0|0", "help": a.get("help", "")})
        ca = spec.get("count_addon")
        if ca:
            inputs.append({"id": ca["id"], "label": ca["label"], "type": "number",
                           "unit": ca.get("unit", ""), "default": 0, "step": 1, "min": 0,
                           "group": "The job", "help": ca.get("help", "")})
    else:
        inputs.extend(spec["inputs_job"])
    inputs.extend(_rates())

    model = bool(spec.get("model"))
    content = {
        "intro": "<p>%s</p><p>%s</p>" % (spec["intro"], MODEL_NOTE if model else CATALOG_NOTE),
        "how": "<p>%s</p><p>%s</p>" % (spec["how"], MATH_NOTE),
        "inputs": "<p>%s</p><p>%s</p>" % (spec["inputs_text"], RATES_NOTE),
        "rules": "<p>%s</p><p>%s</p>" % (spec["rules_text"], FAIR_NOTE),
    }
    page = {
        "slug": spec["slug"],
        "title": spec["title"],
        "cluster": "cost",
        "kind": "cost",
        "meta": spec["meta"],
        "summary": spec["summary"],
        "inputs": inputs,
        "outputs": _outputs(),
        "compute_js": spec.get("compute_js") or _js_options(spec),
        "formula_html": FORMULA_HTML + spec.get("formula_extra", ""),
        "example_html": spec["example"],
        "content": content,
        "faq": spec["faq"],
        "sources": [ANGI_SOURCE, MODEL_SOURCE if model else CATALOG_SOURCE] + spec.get("sources_extra", []),
        "tests": spec["tests"],
    }
    rt = spec.get("ref_table")
    if rt:
        page["ref_table"] = rt
    elif spec["mode"] == "options":
        rows = []
        for val, lab in spec["options"]:
            h, m = val.split("|")
            rows.append([lab, h, "$" + m])
        for a in spec.get("addons", []):
            h, m = a["value"].split("|")
            rows.append([a["label"] + " (add-on)", h, "$" + m])
        page["ref_table"] = {
            "caption": "Plumb Pro catalog starter values used by this page",
            "head": ["Scope", "Labor hours", "Material $"], "rows": rows}
    if spec.get("related"):
        page["related"] = spec["related"]
    return page


def _out(labor, materials, base, good, better, best):
    return {"labor": labor, "materials": materials, "base": base,
            "good": good, "better": better, "best": best}


SPECS = []

# ---------------------------------------------------------------- page 1
SPECS.append({
    "slug": "water-heater-replacement-cost",
    "title": "Water Heater Replacement Cost",
    "meta": "What a water heater replacement costs, computed from Plumb Pro catalog labor hours and material costs at your own rates, with Good, Better and Best tiers.",
    "summary": "Price a tank water heater swap — gas or electric, 40 or 50 gallon — from catalog hours and materials at your rates.",
    "mode": "options",
    "scope_label": "Water heater scope",
    "options": [["3.5|780", "Gas 40 gal"], ["4|920", "Gas 50 gal"], ["3|650", "Electric 40 gal"],
                ["3.5|750", "Electric 50 gal"], ["5|1850", "Commercial electric 80 gal"]],
    "names": {"3.5|780": "Gas 40 gal water heater replacement (Plumb Pro catalog task)",
              "4|920": "Gas 50 gal water heater replacement (Plumb Pro catalog task)",
              "3|650": "Electric 40 gal water heater replacement (Plumb Pro catalog task)",
              "3.5|750": "Electric 50 gal water heater replacement (Plumb Pro catalog task)",
              "5|1850": "Commercial electric 80 gal water heater replacement (Plumb Pro catalog task)"},
    "addons": [
        {"id": "expansion_tank", "label": "Add expansion tank install", "value": "1.5|110",
         "name": "Expansion tank install (Plumb Pro catalog task)",
         "help": "Catalog starter: 1.5 hrs, $110 material."},
        {"id": "drain_pan", "label": "Add drain pan & shutoff sensor", "value": "2|160",
         "name": "Drain pan & shutoff sensor (Plumb Pro catalog task)",
         "help": "Catalog starter: 2 hrs, $160 material."},
        {"id": "earthquake_strapping", "label": "Add earthquake strapping", "value": "1|55",
         "name": "Earthquake strapping (Plumb Pro catalog task)",
         "help": "Catalog starter: 1 hr, $55 material. Required in many seismic zones."},
    ],
    "intro": ("Replacing a tank water heater is the most standardized big-ticket job in residential "
              "plumbing: drain and haul out the old unit, set the new one, reconnect water, gas or "
              "electric, venting and the temperature-and-pressure relief line, then fill, purge and "
              "test. This page prices that swap from the Plumb Pro catalog for the five most common "
              "tank configurations, with the three code-driven add-ons shops most often quote "
              "alongside it, so you can see what the job should cost at rates you choose."),
    "how": ("Pick the heater that matches the one being replaced and tick the add-ons your "
            "jurisdiction or the condition of the install calls for. The catalog hours assume a "
            "like-for-like swap in an accessible location with working shutoffs. A unit in a tight "
            "closet, an attic or a crawlspace, corroded supply lines that have to be cut back, or a "
            "vent that no longer meets code all push real-world time above the starter hours, which "
            "is exactly the kind of line a written quote should name separately rather than bury."),
    "inputs_text": ("The scope menu sets the catalog labor hours and material cost for each heater. "
                    "Gas units carry higher material cost than the same size in electric because the "
                    "catalog material figure includes the gas-side fittings and venting consumables. "
                    "The commercial 80 gallon electric is a heavier unit with larger connections, "
                    "which is why both its hours and its material figure step up. Each add-on is its "
                    "own catalog task with its own hours and material, added only when you select it."),
    "rules_text": ("Water heater work is permit work in most jurisdictions, and current code usually "
                   "requires an expansion tank on a closed system, a drain pan where a leak can damage "
                   "the building, seismic strapping in earthquake zones, and a T&P discharge pipe run "
                   "to a safe termination. Gas work means a leak test and a combustion check; electric "
                   "work means verifying the circuit and breaker match the new unit's nameplate. If a "
                   "quote is far below this page at the same rates, ask what is being left out."),
    "example": ("<p>Gas 40 gal at the default rates: labor 3.5 hrs &times; $125 = $437.50; materials "
                "$780 &times; 1.35 = $1,053.00; base $1,490.50; Good $1,579.50; Better $1,974.38; "
                "Best $2,369.25.</p>"),
    "faq": [
        ["How long does a water heater replacement take?",
         "The catalog starters run 3 to 5 hours depending on fuel and size, for a like-for-like swap with good access. Add time for an attic or closet install, corroded piping, or venting that has to be brought up to current code."],
        ["Why does the same size heater cost more in gas than electric?",
         "The catalog material figure for gas includes gas-side fittings, a new flex connector and venting consumables, and the labor includes a leak test and combustion check that an electric swap does not need."],
        ["Do I really need an expansion tank?",
         "On a closed system — most homes with a check valve, pressure-reducing valve or backflow preventer — current code in most jurisdictions requires one, because heated water has nowhere to expand. It is a separate catalog task here so you can see its cost on its own."],
        ["Is the old heater's disposal included?",
         "In the catalog task, draining and removing the old unit from its setting is part of the swap. Haul-away and recycling fees vary by area; a fair quote states whether they are included."],
    ],
    "sources_extra": ["IPC 2021 Chapter 5 (water heaters) and local amendments; manufacturer installation instructions for the unit selected."],
    "tests": [
        {"in": {"scope": "3.5|780", "expansion_tank": "0|0", "drain_pan": "0|0", "earthquake_strapping": "0|0", "labor_rate": 125, "material_markup": 35, "trip_fee": 89},
         "out": _out(437.5, 1053, 1490.5, 1579.5, 1974.375, 2369.25), "tol": 0.005,
         "note": "Hand-computed from the catalog starter values: 3.5 hrs x $125; $780 x 1.35; Good = base + $89; Better = Good x 1.25; Best = Good x 1.5."},
        {"in": {"scope": "3.5|780", "expansion_tank": "1.5|110", "drain_pan": "0|0", "earthquake_strapping": "0|0", "labor_rate": 125, "material_markup": 35, "trip_fee": 89},
         "out": _out(625, 1201.5, 1826.5, 1915.5, 2394.375, 2873.25), "tol": 0.005,
         "note": "Gas 40 gal plus expansion tank add-on: 5 hrs and $890 material, same catalog math."},
        {"in": {"scope": "4|920", "expansion_tank": "0|0", "drain_pan": "0|0", "earthquake_strapping": "0|0", "labor_rate": 200, "material_markup": 50, "trip_fee": 100},
         "out": _out(800, 1380, 2180, 2280, 2850, 3420), "tol": 0.005,
         "note": "Gas 50 gal at user rates: 4 hrs x $200; $920 x 1.50; Good = base + $100."},
    ],
})

# ---------------------------------------------------------------- page 2
SPECS.append({
    "slug": "tankless-installation-cost",
    "title": "Tankless Water Heater Installation Cost",
    "meta": "What a tankless water heater installation costs from Plumb Pro catalog hours and materials, including the retrofit package and common add-ons.",
    "summary": "Price an indoor condensing tankless install or the retrofit conversion package, plus descaling and recirculation add-ons.",
    "mode": "options",
    "scope_label": "Tankless scope",
    "options": [["6.5|1650", "Indoor condensing tankless install"],
                ["8.5|220", "Tankless retrofit package incl. gas line resize"]],
    "names": {"6.5|1650": "Indoor condensing tankless install (Plumb Pro catalog task)",
              "8.5|220": "Tankless retrofit package incl. gas line resize (Plumb Pro catalog task)"},
    "addons": [
        {"id": "descaling_flush", "label": "Add descaling flush", "value": "1.5|65",
         "name": "Descaling flush (Plumb Pro catalog task)", "help": "Catalog starter: 1.5 hrs, $65 material."},
        {"id": "recirc_pump", "label": "Add recirculating pump install", "value": "2.25|240",
         "name": "Recirculating pump install (Plumb Pro catalog task)", "help": "Catalog starter: 2.25 hrs, $240 material."},
    ],
    "intro": ("A tankless install is not a tank swap. The unit hangs on a wall, needs a condensate "
              "drain, category-rated venting, isolation valves for future descaling, and — the part "
              "that surprises people — a gas line sized for a burner that can draw several times "
              "the gas of the tank it replaces. This page prices the two catalog ways the job is "
              "sold: a straight indoor condensing install, and the retrofit package that converts "
              "an existing tank location, gas line resize included."),
    "how": ("Choose the install if the location is being set up for tankless as the primary job. "
            "Choose the retrofit package when an existing tank is being converted and the gas line "
            "has to be upsized as part of the same visit. One honest note on the retrofit figure: "
            "in the catalog, the retrofit material figure covers conversion hardware only — piping, "
            "fittings and venting parts — and the tankless unit itself is extra, supplied and "
            "priced separately. Read any retrofit quote with that in mind and ask where the unit "
            "itself appears on it."),
    "inputs_text": ("The indoor condensing install carries 6.5 catalog hours and $1,650 of material, "
                    "which in the catalog covers the installed hardware package for that task. The "
                    "retrofit package carries more hours, 8.5, because the gas line resize is real "
                    "pipe work, but only $220 of conversion hardware, with the unit extra as noted "
                    "above. The descaling flush and recirculating pump are separate catalog tasks "
                    "with their own hours and material, added only when selected."),
    "rules_text": ("Tankless sizing is a flow-and-temperature-rise calculation, not a tank-size "
                   "match: an undersized unit runs cold at the shower every winter. Gas sizing must "
                   "follow NFPA 54 and the manufacturer's instructions, condensate must be drained "
                   "(and neutralized where required), and most jurisdictions require a permit and "
                   "inspection. Hard water shortens heat-exchanger life without descaling, which is "
                   "why the flush is a catalog task of its own rather than an afterthought."),
    "example": ("<p>Indoor condensing install at the default rates: labor 6.5 hrs &times; $125 = "
                "$812.50; materials $1,650 &times; 1.35 = $2,227.50; base $3,040.00; Good $3,129.00; "
                "Better $3,911.25; Best $4,693.50.</p>"),
    "faq": [
        ["Why is the retrofit material figure so much lower than the install figure?",
         "Because in the catalog the retrofit material figure covers conversion hardware only — the piping, fittings and venting parts for the conversion and gas line resize. The tankless unit itself is extra on a retrofit and should appear as its own line on the quote."],
        ["Does a tankless unit need a bigger gas line?",
         "Usually, yes. A tankless burner can demand several times the gas flow of a tank heater, and the existing line is often undersized. The retrofit package on this page includes the gas line resize for that reason."],
        ["How often does a tankless unit need descaling?",
         "Manufacturers typically call for it about once a year, more often in hard water. The descaling flush is priced here as its own catalog task: 1.5 hours and $65 of material at the starter values."],
        ["What does a recirculating pump add?",
         "It keeps hot water moving through the loop so fixtures get hot water faster, at the cost of the pump install priced here and some added energy use. It is an add-on task, never silently bundled."],
    ],
    "sources_extra": ["NFPA 54 (National Fuel Gas Code) gas piping sizing; manufacturer sizing and installation instructions for condensing tankless units."],
    "tests": [
        {"in": {"scope": "6.5|1650", "descaling_flush": "0|0", "recirc_pump": "0|0", "labor_rate": 125, "material_markup": 35, "trip_fee": 89},
         "out": _out(812.5, 2227.5, 3040, 3129, 3911.25, 4693.5), "tol": 0.005,
         "note": "Hand-computed: 6.5 hrs x $125; $1,650 x 1.35; Good = base + $89; Better/Best are the 1.25/1.5 tiers."},
        {"in": {"scope": "8.5|220", "descaling_flush": "0|0", "recirc_pump": "0|0", "labor_rate": 125, "material_markup": 35, "trip_fee": 89},
         "out": _out(1062.5, 297, 1359.5, 1448.5, 1810.625, 2172.75), "tol": 0.005,
         "note": "Retrofit package: 8.5 hrs x $125; $220 conversion hardware x 1.35 (unit itself extra, per the catalog note on this page)."},
        {"in": {"scope": "6.5|1650", "descaling_flush": "0|0", "recirc_pump": "2.25|240", "labor_rate": 125, "material_markup": 35, "trip_fee": 89},
         "out": _out(1093.75, 2551.5, 3645.25, 3734.25, 4667.8125, 5601.375), "tol": 0.005,
         "note": "Install plus recirculating pump add-on: 8.75 hrs and $1,890 material, same catalog math."},
    ],
})

# ---------------------------------------------------------------- page 3
SPECS.append({
    "slug": "whole-house-repipe-cost",
    "title": "Whole House Repipe Cost",
    "meta": "What a whole-house PEX repipe costs for one, two or three bathrooms, computed from Plumb Pro catalog hours and materials at your rates.",
    "summary": "Price a whole-house PEX repipe by bathroom count, with a per-hose-bibb add-on for outside faucets replaced at the same time.",
    "mode": "options",
    "scope_label": "Home size",
    "options": [["14|850", "1-bath PEX repipe"], ["18|1250", "2-bath PEX repipe"],
                ["24|1650", "3-bath PEX repipe"]],
    "names": {"14|850": "1-bath PEX repipe (Plumb Pro catalog task)",
              "18|1250": "2-bath PEX repipe (Plumb Pro catalog task)",
              "24|1650": "3-bath PEX repipe (Plumb Pro catalog task)"},
    "count_addon": {"id": "hose_bibbs", "label": "Hose bibbs replaced", "unit": "count",
                    "hrs": 1.5, "mat": 65, "name": "hose bibb replacement (Plumb Pro catalog task)",
                    "help": "Per hose bibb replaced during the repipe. Catalog starter: 1.5 hrs and $65 material each."},
    "intro": ("A whole-house repipe replaces the water supply piping — typically failing galvanized "
              "or pinhole-prone copper — with new PEX, from the main shutoff to every fixture, "
              "without touching the drains. It is priced here the way the catalog prices it: by "
              "bathroom count, which is a fair proxy for fixture count, plus a per-bibb charge for "
              "the outside faucets that are usually replaced while the walls and the water are "
              "already open and off."),
    "how": ("Pick the bathroom count that matches the house and enter how many hose bibbs are being "
            "replaced, if any. The catalog hours cover running the new supply system, connecting "
            "every fixture, pressure testing and chlorinating where required. They do not quietly "
            "include drywall patching and painting, which most plumbing shops either exclude or "
            "subcontract — on a real quote that line should be spelled out, because it is the "
            "second biggest number on the job after the piping itself."),
    "inputs_text": ("Hours step from 14 for a one-bath house to 24 for three baths, and material from "
                    "$850 to $1,650, because both track the number of fixture branches, the length of "
                    "the trunk runs and the fitting count. The hose bibb count is a true per-unit "
                    "add-on: each bibb adds the same 1.5 hours and $65 of material, so two bibbs "
                    "cost exactly twice one. Two-story houses, slab construction and long service "
                    "runs all push real jobs above the starter figures."),
    "rules_text": ("A repipe is permit work everywhere, and the new system has to be pressure tested "
                   "and inspected before walls close. PEX must be protected from UV, supported at "
                   "code intervals and kept clear of heat sources per the manufacturer's instructions "
                   "and IPC Chapter 6. Ask whether the quote includes the permit, the inspection, "
                   "patching, and reconnection of the water heater, and get the pipe brand and "
                   "fitting system in writing — they are not all equal."),
    "example": ("<p>1-bath PEX repipe at the default rates: labor 14 hrs &times; $125 = $1,750.00; "
                "materials $850 &times; 1.35 = $1,147.50; base $2,897.50; Good $2,986.50; Better "
                "$3,733.13; Best $4,479.75.</p>"),
    "faq": [
        ["Does a repipe include drywall patching?",
         "Usually not in the plumbing price. The catalog hours here cover the piping, connections, testing and inspection. Patching and painting are normally excluded or subcontracted, and a fair quote says which, in writing."],
        ["How long is the water off during a repipe?",
         "Most one- to three-bath repipes are planned so the house has water again each night, with the full job running one to three days. The catalog hours are labor hours, not calendar days — crew size decides the calendar."],
        ["Why price by bathroom count?",
         "Bathrooms concentrate fixtures, so bathroom count tracks branch runs, fittings and connection time better than square footage does. Kitchens and laundry rooms are comparatively fixed from house to house."],
        ["Should hose bibbs be replaced during a repipe?",
         "If the bibbs are the same age as the failing pipe, yes — the water is already off and the wall is already open, which is why the per-bibb price here is a modest 1.5 hours and $65 of material."],
    ],
    "sources_extra": ["IPC 2021 Chapter 6 (water supply and distribution); PEX manufacturer installation and support-spacing instructions."],
    "tests": [
        {"in": {"scope": "14|850", "hose_bibbs": 0, "labor_rate": 125, "material_markup": 35, "trip_fee": 89},
         "out": _out(1750, 1147.5, 2897.5, 2986.5, 3733.125, 4479.75), "tol": 0.005,
         "note": "Hand-computed: 14 hrs x $125; $850 x 1.35; Good = base + $89; tiers at 1.25/1.5."},
        {"in": {"scope": "18|1250", "hose_bibbs": 0, "labor_rate": 125, "material_markup": 35, "trip_fee": 89},
         "out": _out(2250, 1687.5, 3937.5, 4026.5, 5033.125, 6039.75), "tol": 0.005,
         "note": "2-bath repipe at default rates: 18 hrs and $1,250 material."},
        {"in": {"scope": "14|850", "hose_bibbs": 2, "labor_rate": 125, "material_markup": 35, "trip_fee": 89},
         "out": _out(2125, 1323, 3448, 3537, 4421.25, 5305.5), "tol": 0.005,
         "note": "1-bath plus 2 hose bibbs: adds 2 x 1.5 hrs and 2 x $65 material to the base task."},
    ],
})

# ---------------------------------------------------------------- page 4
SPECS.append({
    "slug": "drain-cleaning-cost",
    "title": "Drain Cleaning Cost",
    "meta": "What drain cleaning costs by fixture and line — kitchen, vanity, tub, laundry, floor drain, main line and toilet auger — from Plumb Pro catalog values.",
    "summary": "Price a cable or auger clearing for each fixture and for the main line, from catalog hours and materials at your rates.",
    "mode": "options",
    "scope_label": "Drain to clear",
    "options": [["1|15", "Kitchen sink auger"], ["0.75|15", "Bathroom vanity clear"],
                ["1|15", "Tub/shower clear"], ["1.25|20", "Laundry branch clear"],
                ["1.25|20", "Basement floor drain"], ["1.75|35", "Main line cable machine"],
                ["0.75|15", "Toilet auger"]],
    "names": {"1|15": "Kitchen sink auger / tub-shower clear (Plumb Pro catalog tasks sharing these starter values)",
              "0.75|15": "Bathroom vanity clear / toilet auger (Plumb Pro catalog tasks sharing these starter values)",
              "1.25|20": "Laundry branch clear / basement floor drain clear (Plumb Pro catalog tasks sharing these starter values)",
              "1.75|35": "Main line cable machine (Plumb Pro catalog task)"},
    "intro": ("Drain cleaning is priced by what is being cleared, because a vanity pop-up full of hair "
              "and a main line full of roots are different jobs that happen to share a verb. This page "
              "carries the catalog task for each common stoppage: five branch-line clears, the toilet "
              "auger, and the main line cable machine. Material cost on these tasks is small — cable, "
              "blades and consumables — so the price is mostly the tech's time and the trip."),
    "how": ("Pick the fixture or line that is stopped up. The hours assume the blockage clears with "
            "the named machine in one pass and water runs freely afterward. What the hours do not "
            "assume is a broken pipe: if the cable comes back with mud, or the line clears and "
            "immediately re-blocks, the problem has changed from cleaning to diagnosis, and a camera "
            "inspection is the honest next step rather than a second, third and fourth cabling."),
    "inputs_text": ("Branch clears run 0.75 to 1.25 catalog hours; the main line cable machine is 1.75 "
                    "hours with $35 of material, reflecting the heavier machine, longer cable and "
                    "blade wear. The toilet auger is the short task people most often overpay for as "
                    "an 'emergency': 0.75 hours and $15 of material at the starters. Change the labor "
                    "rate and trip fee to your market and the spread between a vanity clear and a main "
                    "line clear stays proportionally the same."),
    "rules_text": ("A cleared drain is not a repaired drain. Grease, scale, roots and a bellied or "
                   "broken pipe all re-block on their own schedule, and no honest shop warranties a "
                   "cleaning against a pipe defect it has shown you. Chemical drain openers before "
                   "the visit make the tech's job hazardous — say so if you used one. Where a main "
                   "line is concerned, know where your cleanout is before you need it; adding a "
                   "two-way cleanout is priced on the sewer line replacement page."),
    "example": ("<p>Main line cable machine at the default rates: labor 1.75 hrs &times; $125 = "
                "$218.75; materials $35 &times; 1.35 = $47.25; base $266.00; Good $355.00; Better "
                "$443.75; Best $532.50.</p>"),
    "faq": [
        ["Why does the main line cost more than a sink?",
         "It is a bigger machine, a longer and heavier cable, more blade wear and usually two access points to manage. The catalog reflects that: 1.75 hours and $35 of material against 1 hour and $15 for a kitchen sink."],
        ["Will cabling fix a drain that keeps clogging?",
         "Cabling restores flow; it does not fix the cause. Recurring stoppages in the same line point to grease buildup, roots, scale or a pipe defect, and the right spend is a camera inspection, not another clearing."],
        ["Is a toilet auger different from a plunger?",
         "Yes. A closet auger feeds a cable through the toilet's trap with a protective sleeve, reaching obstructions a plunger cannot move. It is a 0.75-hour catalog task; if the auger fails, the toilet usually has to come up."],
        ["Should I use chemical drain cleaner first?",
         "It rarely clears a real stoppage, it can damage some pipes, and it leaves a caustic hazard in the line for the tech. Tell the shop if you used it — it changes how the job is handled."],
    ],
    "sources_extra": ["IPC 2021 Chapter 7 (sanitary drainage) for cleanout and access requirements."],
    "tests": [
        {"in": {"scope": "1|15", "labor_rate": 125, "material_markup": 35, "trip_fee": 89},
         "out": _out(125, 20.25, 145.25, 234.25, 292.8125, 351.375), "tol": 0.005,
         "note": "Kitchen sink auger: 1 hr x $125; $15 x 1.35; Good = base + $89."},
        {"in": {"scope": "1.75|35", "labor_rate": 125, "material_markup": 35, "trip_fee": 89},
         "out": _out(218.75, 47.25, 266, 355, 443.75, 532.5), "tol": 0.005,
         "note": "Main line cable machine, hand-computed from the catalog starters at default rates."},
        {"in": {"scope": "1|15", "labor_rate": 200, "material_markup": 50, "trip_fee": 100},
         "out": _out(200, 22.5, 222.5, 322.5, 403.125, 483.75), "tol": 0.005,
         "note": "Kitchen auger at user rates: 1 hr x $200; $15 x 1.50; Good = base + $100."},
    ],
})

# ---------------------------------------------------------------- page 5
SPECS.append({
    "slug": "hydro-jetting-cost",
    "title": "Hydro Jetting Cost",
    "meta": "What hydro jetting costs for a residential main, a commercial kitchen line, or a camera and jetting combo, from Plumb Pro catalog hours and materials.",
    "summary": "Price high-pressure jetting that scours the pipe wall clean, plus the camera inspection that should come first.",
    "mode": "options",
    "scope_label": "Jetting scope",
    "options": [["2.5|85", "Residential main jetting"], ["3.5|180", "Commercial kitchen line"],
                ["3|110", "Camera + jetting combo"], ["1.25|45", "Camera inspection only"]],
    "names": {"2.5|85": "Residential main jetting (Plumb Pro catalog task)",
              "3.5|180": "Commercial kitchen line jetting (Plumb Pro catalog task)",
              "3|110": "Camera + jetting combo (Plumb Pro catalog task)",
              "1.25|45": "Camera inspection only (Plumb Pro catalog task)"},
    "intro": ("A cable punches a hole through a blockage; a hydro jetter scours the whole pipe wall. "
              "That difference is why jetting is the right tool for grease, scale and sludge, and the "
              "wrong first tool for a fragile or already-broken line. This page prices residential "
              "main jetting, commercial kitchen line jetting, the camera-and-jetting combination most "
              "shops recommend, and the camera inspection on its own for when you want the picture "
              "before you commit to the cleaning."),
    "how": ("Choose the scope that matches the line and the problem. The combo exists because jetting "
            "blind is a gamble: the camera first confirms the pipe can take high pressure and shows "
            "where the buildup actually is, and afterward it proves the line is clean. Commercial "
            "kitchen lines carry the most hours and material because grease loads are heavier, the "
            "runs are longer, and the work is often done off-hours around a business that cannot "
            "close its kitchen."),
    "inputs_text": ("Residential main jetting is 2.5 catalog hours and $85 of material — nozzle wear, "
                    "water and consumables. The commercial kitchen line steps up to 3.5 hours and "
                    "$180. The combo prices the camera and the jetter as one mobilization at 3 hours "
                    "and $110, which is less than the two tasks bought separately on different days. "
                    "Camera only is 1.25 hours and $45, and on this site the same camera task appears "
                    "at the same starter values wherever it is sold."),
    "rules_text": ("Jetting pressures can damage deteriorated clay, Orangeburg or thin-walled pipe, "
                   "which is why a camera inspection before jetting an older line is standard "
                   "practice rather than an upsell. Jetting restores the pipe's inside diameter; it "
                   "does not repair cracks, offsets or bellies, and a post-jetting camera pass is how "
                   "you tell the difference. Grease work may also trigger local requirements about "
                   "what goes into the sewer — a commercial quote should address it."),
    "example": ("<p>Residential main jetting at the default rates: labor 2.5 hrs &times; $125 = "
                "$312.50; materials $85 &times; 1.35 = $114.75; base $427.25; Good $516.25; Better "
                "$645.31; Best $774.38.</p>"),
    "faq": [
        ["When is jetting better than cabling?",
         "When the blockage coats the pipe wall — grease, scale, sludge — rather than plugging it at one point. A cable restores a hole; jetting restores the diameter, so the line stays clear longer."],
        ["Can jetting damage my pipes?",
         "It can damage pipe that is already deteriorated, which is why older lines get a camera inspection first. Sound PVC, cast iron and clay in good condition are jetted routinely."],
        ["Why does the combo cost less than camera plus jetting separately?",
         "One mobilization instead of two. The truck, the tech and the setup are already there; the catalog combo at 3 hours reflects that saving honestly."],
        ["How often do commercial kitchen lines need jetting?",
         "On a schedule set by grease load — quarterly is common for busy kitchens — rather than after a backup. Preventive jetting is priced from the same catalog task as emergency work here."],
    ],
    "sources_extra": ["Local sewer-use rules for grease discharge; jetter and nozzle manufacturer operating guidance."],
    "tests": [
        {"in": {"scope": "2.5|85", "labor_rate": 125, "material_markup": 35, "trip_fee": 89},
         "out": _out(312.5, 114.75, 427.25, 516.25, 645.3125, 774.375), "tol": 0.005,
         "note": "Residential main jetting: 2.5 hrs x $125; $85 x 1.35; Good = base + $89."},
        {"in": {"scope": "3.5|180", "labor_rate": 125, "material_markup": 35, "trip_fee": 89},
         "out": _out(437.5, 243, 680.5, 769.5, 961.875, 1154.25), "tol": 0.005,
         "note": "Commercial kitchen line: 3.5 hrs and $180 material at default rates."},
        {"in": {"scope": "1.25|45", "labor_rate": 125, "material_markup": 35, "trip_fee": 89},
         "out": _out(156.25, 60.75, 217, 306, 382.5, 459), "tol": 0.005,
         "note": "Camera inspection only: 1.25 hrs x $125; $45 x 1.35."},
    ],
})

# ---------------------------------------------------------------- page 6 (model)
_SEWER_JS = """function compute(v){
var PER={'shallow':[0.30,28],'standard':[0.45,34],'deep':[0.65,46]};
var pf=PER[String(v.depth)]||PER['standard'];
var hrs=(v.length_ft||0)*pf[0]; var mat=(v.length_ft||0)*pf[1];
var names=['Sewer line replacement, '+(v.length_ft||0)+' ft at the '+String(v.depth)+' depth band'];
var q1=String(v.cleanout).split('|'); hrs+=parseFloat(q1[0])||0; mat+=parseFloat(q1[1])||0;
if(String(v.cleanout)!=='0|0'){names.push('Two-way cleanout install');}
var q2=String(v.camera_inspection).split('|'); hrs+=parseFloat(q2[0])||0; mat+=parseFloat(q2[1])||0;
if(String(v.camera_inspection)!=='0|0'){names.push('Camera inspection');}
var labor=hrs*v.labor_rate; var materials=mat*(1+v.material_markup/100);
var base=labor+materials; var good=base+v.trip_fee; var better=good*1.25; var best=good*1.5;
return {labor: labor, materials: materials, base: base, good: good, better: better, best: best,
covers: names.join('; ')+'. Starter estimating assumptions shown so you can see the math \\u2014 not published prices; in the toolkit you would price this from your own production rates.',
verdict: 'ok', verdict_text: 'This is a starter estimating model, not a published price. Depth band and length drive the number more than the rates do.'};
}"""

SPECS.append({
    "slug": "sewer-line-replacement-cost",
    "title": "Sewer Line Replacement Cost",
    "meta": "What sewer line replacement costs by length and depth, using a transparent starter estimating model with cleanout and camera add-ons.",
    "summary": "Model a sewer line replacement by footage and depth band — a stated estimating model, not a published price.",
    "mode": "custom",
    "model": True,
    "inputs_job": [
        {"id": "length_ft", "label": "Line length", "type": "number", "unit": "ft",
         "default": 50, "step": 1, "min": 0, "group": "The job",
         "help": "Starter estimating model: length in feet from the house to the tap or septic connection."},
        {"id": "depth", "label": "Depth band", "type": "select", "group": "The job",
         "options": [["shallow", "Shallow (5 ft or less) — 0.30 hrs/ft, $28/ft"],
                     ["standard", "Standard (5-8 ft) — 0.45 hrs/ft, $34/ft"],
                     ["deep", "Deep (over 8 ft) — 0.65 hrs/ft, $46/ft"]],
         "default": "standard",
         "help": "Editable estimating assumptions of this model, stated openly: labor hours and material dollars per foot by depth band. They are the page's model, not catalog values."},
        {"id": "cleanout", "label": "Add two-way cleanout install", "type": "select",
         "group": "The job", "options": [["0|0", "No"], ["4.5|280", "Yes"]], "default": "0|0",
         "help": "Catalog starter task: 4.5 hrs, $280 material."},
        {"id": "camera_inspection", "label": "Add camera inspection", "type": "select",
         "group": "The job", "options": [["0|0", "No"], ["1.25|45", "Yes"]], "default": "0|0",
         "help": "Catalog starter task: 1.25 hrs, $45 material."},
    ],
    "compute_js": _SEWER_JS,
    "ref_table": {"caption": "Starter estimating model — per-foot assumptions by depth band (estimating assumptions, not catalog values)",
                  "head": ["Depth band", "Labor hrs per ft", "Material $ per ft"],
                  "rows": [["Shallow (5 ft or less)", "0.30", "$28"], ["Standard (5-8 ft)", "0.45", "$34"], ["Deep (over 8 ft)", "0.65", "$46"]]},
    "intro": ("Sewer line replacement is the biggest underground job most homeowners ever buy: excavate "
              "the old line from the house to the street tap or septic tank, lay new pipe on a proper "
              "bed at proper slope, backfill and compact. Because the real price turns on footage and "
              "depth more than on any fixture, this page is a model rather than a catalog task — the "
              "per-foot labor and material assumptions are printed on the page so you can argue with "
              "them, not hidden inside a single number."),
    "how": ("Enter the length of the run and the depth band that matches the line where it leaves the "
            "house and where it lands. The model multiplies length by the band's hours per foot and "
            "material per foot, then runs the same catalog math as every other page. Depth costs money "
            "twice: the trench is slower to dig and shore, and deeper pipe means more bedding, more "
            "backfill and more compaction. Surface restoration — lawn, driveway, sidewalk — is not in "
            "this model and is the line most often missing from a low quote."),
    "inputs_text": ("Length is the full run being replaced, not the length of the bad spot; a spot repair "
                    "is a different job with a different price shape. The depth bands are the model's "
                    "stated assumptions: 0.30 hours and $28 per foot shallow, 0.45 and $34 standard, "
                    "0.65 and $46 deep. The two add-ons are real catalog tasks, not model values: a "
                    "two-way cleanout install at 4.5 hours and $280, and a camera inspection at 1.25 "
                    "hours and $45, the same camera price used across this site."),
    "rules_text": ("Sewer replacement is permit and inspection work, the trench has to meet OSHA "
                   "shoring rules at depth, and the new line must hold the slope in IPC Table 704.1 "
                   "for its size. Before anyone digs, a camera inspection should establish that the "
                   "line actually needs replacing rather than cleaning, lining or a spot repair — the "
                   "camera add-on here is cheap insurance against buying a whole line to fix ten feet "
                   "of it. Get the pipe material and the bedding method in writing."),
    "example": ("<p>50 ft at the standard depth band, default rates: 50 &times; 0.45 = 22.5 hrs "
                "&times; $125 = $2,812.50 labor; 50 &times; $34 = $1,700 &times; 1.35 = $2,295.00 "
                "materials; base $5,107.50; Good $5,196.50; Better $6,495.63; Best $7,794.75. "
                "Starter estimating model — not a published price.</p>"),
    "faq": [
        ["Why is this page a model instead of a catalog price?",
         "Because footage and depth swing a sewer replacement by thousands of dollars, and a single catalog number would pretend otherwise. The per-foot assumptions are printed on the page so you can see — and challenge — exactly what drives the result."],
        ["Does depth really change the price that much?",
         "Yes. In this model a deep line carries more than double the labor per foot of a shallow one, before shoring and extra backfill. It is the single most argued-over line on sewer quotes, which is why the band is an explicit input."],
        ["Should I replace the whole line or repair the bad section?",
         "That is a camera question, not a price question. If the rest of the line is sound, a spot repair or a liner can be the right buy. If the camera shows failures along the run, replacing once is cheaper than repairing repeatedly."],
        ["Is surface restoration included?",
         "Not in this model, and often not in quotes either. Lawn, driveway and sidewalk restoration should be its own written line — it is the most common source of a sewer job costing more than the signed price."],
    ],
    "sources_extra": ["IPC 2021 Table 704.1 (slope of horizontal drainage pipe); OSHA trench safety rules for excavation at depth."],
    "tests": [
        {"in": {"length_ft": 50, "depth": "shallow", "cleanout": "0|0", "camera_inspection": "0|0", "labor_rate": 125, "material_markup": 35, "trip_fee": 89},
         "out": _out(1875, 1890, 3765, 3854, 4817.5, 5781), "tol": 0.005,
         "note": "Model hand-check: 50 ft x 0.30 hrs/ft = 15 hrs x $125; 50 ft x $28/ft = $1,400 x 1.35; Good = base + $89."},
        {"in": {"length_ft": 50, "depth": "standard", "cleanout": "0|0", "camera_inspection": "0|0", "labor_rate": 125, "material_markup": 35, "trip_fee": 89},
         "out": _out(2812.5, 2295, 5107.5, 5196.5, 6495.625, 7794.75), "tol": 0.005,
         "note": "Model hand-check: 50 ft x 0.45 hrs/ft and $34/ft at default rates."},
        {"in": {"length_ft": 30, "depth": "standard", "cleanout": "4.5|280", "camera_inspection": "0|0", "labor_rate": 125, "material_markup": 35, "trip_fee": 89},
         "out": _out(2250, 1755, 4005, 4094, 5117.5, 6141), "tol": 0.005,
         "note": "30 ft standard (13.5 hrs, $1,020) plus cleanout catalog task (4.5 hrs, $280): 18 hrs and $1,300 material."},
    ],
})

# ---------------------------------------------------------------- page 7
SPECS.append({
    "slug": "slab-leak-repair-cost",
    "title": "Slab Leak Repair Cost",
    "meta": "What slab leak repair costs — detection only, detection with an overhead bypass reroute, or detection with a spot repair — from Plumb Pro catalog values.",
    "summary": "Price the three ways a slab leak is handled: find it, reroute around it overhead, or open the slab and repair it.",
    "mode": "options",
    "scope_label": "Slab leak scope",
    "options": [["2|120", "Detection only"], ["7|360", "Detection + overhead bypass reroute"],
                ["3.5|165", "Detection + spot repair, soldered copper"]],
    "names": {"2|120": "Electronic slab leak detection (Plumb Pro catalog task)",
              "7|360": "Electronic slab leak detection + overhead bypass reroute (Plumb Pro catalog tasks)",
              "3.5|165": "Electronic slab leak detection + spot repair, soldered copper (Plumb Pro catalog tasks)"},
    "intro": ("A slab leak is a pressurized water line leaking under a concrete floor, and the job "
              "splits into two decisions: find it, then decide how to fix it. This page prices the "
              "three catalog combinations honestly — detection on its own, detection followed by "
              "rerouting the line overhead through walls and ceiling so the slab is never opened, "
              "and detection followed by a spot repair where the slab is opened and the copper is "
              "soldered. They are different strategies, not good, better and best versions of one fix."),
    "how": ("Every option starts with the same detection task: 2 catalog hours and $120 of material "
            "for electronic leak detection. The reroute adds 5 hours and $240 of material to abandon "
            "the leaking run and replace it overhead. The spot repair adds 1.5 hours and $45 to cut "
            "out and solder the failed section once the slab is open. What neither repair option can "
            "price in advance is the floor: opening and restoring tile, hardwood or concrete is "
            "surface work that belongs on its own line of any real quote."),
    "inputs_text": ("Detection only is the diagnostic purchase — you are buying a marked location and a "
                    "recommendation. The reroute is the most hours on the page because it is new piping, "
                    "not a patch, and it permanently removes that run from under the slab. The spot "
                    "repair is the fewest repair hours but carries the risk the next pinhole is a year "
                    "away in pipe of the same age and condition. Age and history of the copper should "
                    "drive the choice more than the price difference on this page."),
    "rules_text": ("Detection should pinpoint, not guess: electronic listening and tracer methods narrow "
                   "the leak before anything is opened, and a quote that starts with a jackhammer is "
                   "a red flag. If the home has had multiple slab leaks, rerouting is usually the "
                   "long-term answer and spot repairs become money spent twice. Water damage and mold "
                   "remediation are separate trades and separate money. Check what your homeowner's "
                   "policy covers — access and restoration are often treated differently from the pipe "
                   "repair itself."),
    "example": ("<p>Detection only at the default rates: labor 2 hrs &times; $125 = $250.00; materials "
                "$120 &times; 1.35 = $162.00; base $412.00; Good $501.00; Better $626.25; Best $751.50.</p>"),
    "faq": [
        ["How do I know I have a slab leak?",
         "Common signs are a water bill jump with no visible leak, a warm spot on the floor from a hot line, the sound of running water with everything off, or a meter that keeps turning. Detection confirms and locates it before any floor is opened."],
        ["Reroute or spot repair — which is right?",
         "A first leak in otherwise sound copper can be spot repaired. Repeated leaks, or pipe that is pitting generally, argue for the reroute: it costs more once and ends the under-slab problem for that run permanently."],
        ["Is opening and restoring the floor included?",
         "The catalog tasks here cover detection and the pipe work. Cutting, patching and restoring finished flooring is surface work that should be its own line on a written quote — ask about it before work starts, not after."],
        ["Will insurance pay for a slab leak?",
         "Policies often cover access and resulting water damage but not the failed pipe itself, and it varies by policy. Get the detection report in writing; insurers and adjusters both work from it."],
    ],
    "sources_extra": ["Manufacturer guidance for electronic leak detection equipment; IPC 2021 Chapter 6 for replacement piping."],
    "tests": [
        {"in": {"scope": "2|120", "labor_rate": 125, "material_markup": 35, "trip_fee": 89},
         "out": _out(250, 162, 412, 501, 626.25, 751.5), "tol": 0.005,
         "note": "Detection only: 2 hrs x $125; $120 x 1.35; Good = base + $89."},
        {"in": {"scope": "7|360", "labor_rate": 125, "material_markup": 35, "trip_fee": 89},
         "out": _out(875, 486, 1361, 1450, 1812.5, 2175), "tol": 0.005,
         "note": "Detection + reroute: combined catalog tasks total 7 hrs and $360 material."},
        {"in": {"scope": "3.5|165", "labor_rate": 125, "material_markup": 35, "trip_fee": 89},
         "out": _out(437.5, 222.75, 660.25, 749.25, 936.5625, 1123.875), "tol": 0.005,
         "note": "Detection + spot repair: combined catalog tasks total 3.5 hrs and $165 material."},
    ],
})

# ---------------------------------------------------------------- page 8
SPECS.append({
    "slug": "leak-detection-cost",
    "title": "Leak Detection Cost",
    "meta": "What leak detection costs — electronic slab detection, a whole-house pressure test and inspection, or both — from Plumb Pro catalog hours and materials.",
    "summary": "Price the diagnostic visit itself: electronic detection, pressure testing, or the two combined.",
    "mode": "options",
    "scope_label": "Detection scope",
    "options": [["2|120", "Electronic slab leak detection"],
                ["0.75|15", "Whole-house pressure test & inspection"],
                ["2.75|135", "Both"]],
    "names": {"2|120": "Electronic slab leak detection (Plumb Pro catalog task)",
              "0.75|15": "Whole-house pressure test & inspection (Plumb Pro catalog task)",
              "2.75|135": "Electronic slab leak detection + whole-house pressure test & inspection (Plumb Pro catalog tasks)"},
    "intro": ("Leak detection is the purchase of information: where the water is going, proved with "
              "instruments instead of guesses. This page prices the two catalog diagnostic tasks — "
              "electronic slab leak detection for a pressurized line under concrete, and a whole-house "
              "pressure test and inspection that tells you whether a leak exists and roughly which "
              "system it is in — separately and combined, because they answer different questions "
              "and are too often sold as if they were the same visit."),
    "how": ("Start with the pressure test if the symptom is a high bill or a running meter and nobody "
            "knows whether the leak is in the house, the slab or the yard. Go straight to electronic "
            "detection when the evidence already points under the slab — a warm floor spot, for "
            "example. The combined option is the two tasks in one mobilization, and its hours and "
            "material are exactly the sum of the two tasks: 2.75 hours and $135. No combination "
            "discount is hidden in the catalog, and none is invented here."),
    "inputs_text": ("Electronic detection is 2 catalog hours and $120 of material, reflecting the "
                    "listening and tracer equipment and the time to isolate the line. The pressure "
                    "test and inspection is 0.75 hours and $15 — a gauge, a methodical fixture-by-"
                    "fixture check and a written result. Notice what the pricing says about the work: "
                    "diagnosis is skilled time, and a shop that gives it away is usually planning to "
                    "make it back inside a repair price you cannot compare."),
    "rules_text": ("A detection visit should end with something written: where the leak is, how it was "
                   "found, and what repair options follow. Detection locates; it does not repair, and "
                   "the repair is priced from its own task once the location is known. Drain-line leaks "
                   "are a different diagnostic — they call for a camera, not pressure equipment — and "
                   "a shop that pressure-tests to find a drain leak is selling the wrong instrument. "
                   "Municipal leak adjustments on a water bill usually require proof of repair, so "
                   "keep the report."),
    "example": ("<p>Electronic slab leak detection at the default rates: labor 2 hrs &times; $125 = "
                "$250.00; materials $120 &times; 1.35 = $162.00; base $412.00; Good $501.00; Better "
                "$626.25; Best $751.50.</p>"),
    "faq": [
        ["What is the difference between the pressure test and electronic detection?",
         "The pressure test answers whether a pressurized leak exists and helps isolate which part of the system it is in. Electronic detection answers where, pinpointing a line under the slab so a repair can be opened in the right square foot of floor."],
        ["Does the detection fee get credited toward the repair?",
         "Some shops credit it, some do not — both are legitimate if stated up front. What matters is that the detection is priced and reported as its own task, so you own the information either way."],
        ["Can leak detection find a drain leak?",
         "Not with pressure equipment. Drain leaks are found with a camera and, where needed, a smoke or water test. This page covers pressurized supply-side detection only."],
        ["How accurate is electronic detection?",
         "In practiced hands it narrows a slab leak to a small area before anything is opened. It is a location method, not an X-ray — the written report should state the method used and the confidence of the mark."],
    ],
    "sources_extra": ["Manufacturer guidance for electronic leak detection and pressure testing equipment."],
    "tests": [
        {"in": {"scope": "2|120", "labor_rate": 125, "material_markup": 35, "trip_fee": 89},
         "out": _out(250, 162, 412, 501, 626.25, 751.5), "tol": 0.005,
         "note": "Electronic detection: 2 hrs x $125; $120 x 1.35; Good = base + $89."},
        {"in": {"scope": "0.75|15", "labor_rate": 125, "material_markup": 35, "trip_fee": 89},
         "out": _out(93.75, 20.25, 114, 203, 253.75, 304.5), "tol": 0.005,
         "note": "Pressure test & inspection: 0.75 hrs x $125; $15 x 1.35."},
        {"in": {"scope": "2.75|135", "labor_rate": 125, "material_markup": 35, "trip_fee": 89},
         "out": _out(343.75, 182.25, 526, 615, 768.75, 922.5), "tol": 0.005,
         "note": "Both tasks combined: 2.75 hrs and $135 material — the exact sum of the two catalog tasks."},
    ],
})

# ---------------------------------------------------------------- page 9
SPECS.append({
    "slug": "toilet-installation-cost",
    "title": "Toilet Installation Cost",
    "meta": "What toilet installation costs — standard, comfort height, commercial dual-flush, a reset, or a flange repair — from Plumb Pro catalog values.",
    "summary": "Price a toilet swap or reset from catalog hours and materials, including the flange repair that decides whether a reset holds.",
    "mode": "options",
    "scope_label": "Toilet scope",
    "options": [["2|180", "Standard replacement"], ["2.25|260", "Comfort height"],
                ["2.5|380", "Commercial dual-flush"], ["1.5|35", "Reset & wax ring only"],
                ["1.75|45", "Flange repair ring"]],
    "names": {"2|180": "Standard toilet replacement (Plumb Pro catalog task)",
              "2.25|260": "Comfort height toilet replacement (Plumb Pro catalog task)",
              "2.5|380": "Commercial dual-flush toilet replacement (Plumb Pro catalog task)",
              "1.5|35": "Toilet reset & wax ring only (Plumb Pro catalog task)",
              "1.75|45": "Flange repair ring (Plumb Pro catalog task)"},
    "intro": ("A toilet job is one of five different jobs wearing the same name. This page prices each "
              "catalog version separately: a standard replacement, a comfort height replacement, a "
              "commercial dual-flush, a reset where your existing toilet goes back down on a new wax "
              "ring, and a flange repair ring for the damaged closet flange that causes most rocking "
              "and leaking at the base. Picking the right one is the difference between a fair price "
              "and paying replacement money for a reset."),
    "how": ("Choose the scope that matches the actual work. A replacement includes pulling the old "
            "toilet, inspecting the flange, setting the new fixture on a new seal, connecting and "
            "testing. A reset skips the new fixture entirely — its material figure is a wax ring and "
            "hardware, not a toilet. If the flange is broken or sits below floor level, the repair "
            "ring task is what makes either job hold; a new wax ring on a bad flange is money spent "
            "on a leak that will be back."),
    "inputs_text": ("Material is where these tasks separate: $180 for a standard toilet package, $260 "
                    "comfort height, $380 for a commercial dual-flush unit, against $35 for a reset "
                    "and $45 for a repair ring. Hours move less — 1.5 to 2.5 — because the labor of "
                    "pulling and setting is similar whatever the fixture costs. That is the honest "
                    "shape of this job, and any quote where the labor triples because the toilet is "
                    "nicer deserves a question."),
    "rules_text": ("The rough-in distance — usually 12 inches from the finished wall to the closet "
                   "bolts — decides which toilets fit, and 10- and 14-inch rough-ins limit choices. "
                   "Federal law caps new toilets at 1.6 gallons per flush, with 1.28-gallon models "
                   "common. A toilet should never be caulked all the way around the base: leaving the "
                   "back open lets a failed seal show itself instead of rotting the floor in secret. "
                   "Rocking means the flange or the floor needs attention, not a thicker wax ring."),
    "example": ("<p>Standard replacement at the default rates: labor 2 hrs &times; $125 = $250.00; "
                "materials $180 &times; 1.35 = $243.00; base $493.00; Good $582.00; Better $727.50; "
                "Best $873.00.</p>"),
    "faq": [
        ["My toilet rocks and leaks at the base. Do I need a new toilet?",
         "Usually not. Rocking and base leaks point at the wax seal or the flange, not the fixture. The reset task (1.5 hrs, $35) or the flange repair ring (1.75 hrs, $45) prices the actual fix."],
        ["What does comfort height mean and why does it cost more?",
         "A comfort height bowl sits roughly chair height, about 17-19 inches, which many adults find easier. The price difference on this page is material — $260 against $180 — not labor, which only steps from 2 to 2.25 hours."],
        ["Should the base of the toilet be caulked?",
         "Not all the way around. Leaving the back uncaulked lets water from a failed seal escape visibly instead of soaking the subfloor unseen. Many inspectors require exactly that."],
        ["Is disposal of the old toilet included in a replacement?",
         "Pulling the old fixture is part of the replacement task. Haul-away varies by shop and area; a fair quote states whether it is included rather than leaving a toilet on your curb and a fee on your invoice."],
    ],
    "sources_extra": ["IPC 2021 Chapter 4 (fixtures); federal 1.6 gpf maximum for water closets; manufacturer rough-in specifications."],
    "tests": [
        {"in": {"scope": "2|180", "labor_rate": 125, "material_markup": 35, "trip_fee": 89},
         "out": _out(250, 243, 493, 582, 727.5, 873), "tol": 0.005,
         "note": "Standard replacement, hand-computed: 2 hrs x $125; $180 x 1.35; Good = base + $89; Better $727.50; Best $873."},
        {"in": {"scope": "2.25|260", "labor_rate": 125, "material_markup": 35, "trip_fee": 89},
         "out": _out(281.25, 351, 632.25, 721.25, 901.5625, 1081.875), "tol": 0.005,
         "note": "Comfort height: 2.25 hrs and $260 material at default rates."},
        {"in": {"scope": "1.5|35", "labor_rate": 125, "material_markup": 35, "trip_fee": 89},
         "out": _out(187.5, 47.25, 234.75, 323.75, 404.6875, 485.625), "tol": 0.005,
         "note": "Reset & wax ring only: 1.5 hrs and $35 material at default rates."},
    ],
})

# ---------------------------------------------------------------- page 10
SPECS.append({
    "slug": "faucet-installation-cost",
    "title": "Faucet Installation Cost",
    "meta": "What faucet installation costs — kitchen, touch kitchen, bathroom centerset and widespread, or a cartridge replacement — from Plumb Pro catalog values.",
    "summary": "Price a faucet swap by type, or the cartridge-only repair that often fixes a drip for a third of the money.",
    "mode": "options",
    "scope_label": "Faucet scope",
    "options": [["1.5|160", "Kitchen single-handle"], ["2|290", "Kitchen touch/motion"],
                ["1.25|95", "Bathroom centerset"], ["1.75|180", "Bathroom widespread"],
                ["1|45", "Cartridge replacement only"]],
    "names": {"1.5|160": "Kitchen single-handle faucet installation (Plumb Pro catalog task)",
              "2|290": "Kitchen touch/motion faucet installation (Plumb Pro catalog task)",
              "1.25|95": "Bathroom centerset faucet installation (Plumb Pro catalog task)",
              "1.75|180": "Bathroom widespread faucet installation (Plumb Pro catalog task)",
              "1|45": "Faucet cartridge replacement only (Plumb Pro catalog task)"},
    "intro": ("Faucet work splits cleanly into replacing the fixture and repairing it, and the price "
              "gap between the two is the whole story of this page. The catalog carries four "
              "replacement tasks — kitchen single-handle, kitchen touch or motion, bathroom centerset "
              "and bathroom widespread — plus the cartridge replacement that fixes most drips and "
              "stiff handles for the smallest material figure on the page. Knowing which job your "
              "faucet actually needs is worth real money."),
    "how": ("Pick replacement when the finish is gone, the body leaks, or you are changing the look. "
            "Pick the cartridge when a sound faucet drips or the handle stiffens — the cartridge is "
            "the working part, and it is designed to be replaced. Widespread bathroom faucets carry "
            "more hours than centersets because the handles are separate pieces to mount and align "
            "under the sink. Touch and motion kitchen faucets add electronics, a control box and "
            "batteries or power to the install, which is why both their hours and material step up."),
    "inputs_text": ("Material runs from $45 for a cartridge to $290 for a touch kitchen faucet, and "
                    "hours from 1 to 2. Under-sink conditions move real jobs: seized supply stops, "
                    "corroded mounting nuts and no shutoffs at the fixture all add time that a fair "
                    "quote names rather than hides. If the angle stops under the sink do not work, "
                    "replacing them is a separate small task that should be agreed before the faucet "
                    "comes off, not discovered on the invoice."),
    "rules_text": ("New faucets must meet federal lead-content rules for drinking-water fixtures and "
                   "the flow limits that apply in your state. A replacement is the right moment to "
                   "verify the supply stops actually shut off — a faucet you cannot isolate is a "
                   "future emergency. Keep the model number and the cartridge part number from the "
                   "box; the next repair, years from now, starts with that number and takes minutes "
                   "instead of a parts-counter trip."),
    "example": ("<p>Kitchen single-handle at the default rates: labor 1.5 hrs &times; $125 = $187.50; "
                "materials $160 &times; 1.35 = $216.00; base $403.50; Good $492.50; Better $615.63; "
                "Best $738.75.</p>"),
    "faq": [
        ["Can my dripping faucet be repaired instead of replaced?",
         "Usually, yes — a drip or a stiff handle is normally the cartridge, and the cartridge-only task here is 1 hour and $45 of material. Replacement makes sense when the body or finish has failed, or when you want a different faucet."],
        ["Why does a widespread faucet cost more to install than a centerset?",
         "A centerset is one assembled unit on 4-inch centers. A widespread has separate spout and handle pieces to mount, align and connect under the sink, which is why the catalog gives it 1.75 hours against 1.25."],
        ["Are touch faucets worth the extra cost?",
         "That is a convenience decision, not a plumbing one. The catalog reflects the real difference: $290 of material and 2 hours against $160 and 1.5 hours for a standard kitchen faucet, plus batteries or power to maintain."],
        ["Should I buy the faucet myself or let the plumber supply it?",
         "Either can work. A plumber-supplied faucet carries the shop's warranty on the fixture as well as the labor; a customer-supplied faucet usually warranties the labor only. Ask before you buy, and check the markup on this page against the retail price."],
    ],
    "sources_extra": ["Federal lead-free requirements for drinking-water fixtures (SDWA Section 1417); manufacturer installation instructions."],
    "tests": [
        {"in": {"scope": "1.5|160", "labor_rate": 125, "material_markup": 35, "trip_fee": 89},
         "out": _out(187.5, 216, 403.5, 492.5, 615.625, 738.75), "tol": 0.005,
         "note": "Kitchen single-handle: 1.5 hrs x $125; $160 x 1.35; Good = base + $89."},
        {"in": {"scope": "2|290", "labor_rate": 125, "material_markup": 35, "trip_fee": 89},
         "out": _out(250, 391.5, 641.5, 730.5, 913.125, 1095.75), "tol": 0.005,
         "note": "Kitchen touch/motion: 2 hrs and $290 material at default rates."},
        {"in": {"scope": "1|45", "labor_rate": 125, "material_markup": 35, "trip_fee": 89},
         "out": _out(125, 60.75, 185.75, 274.75, 343.4375, 412.125), "tol": 0.005,
         "note": "Cartridge replacement only: 1 hr and $45 material at default rates."},
    ],
})

# ---------------------------------------------------------------- page 11
SPECS.append({
    "slug": "shower-tub-installation-cost",
    "title": "Shower and Tub Installation Cost",
    "meta": "What shower and tub work costs — freestanding and drop-in tubs, a shower pan and drain, a valve replacement, or a cartridge — from Plumb Pro catalog values.",
    "summary": "Price tub and shower work from the big set-in-place jobs down to the cartridge that fixes most shower drips.",
    "mode": "options",
    "scope_label": "Shower / tub scope",
    "options": [["4.5|850", "Freestanding soaker tub"], ["4|450", "Drop-in acrylic tub"],
                ["3.5|320", "Shower pan & drain set"], ["3.5|220", "Shower valve replacement behind wall"],
                ["1.5|85", "Valve cartridge only"]],
    "names": {"4.5|850": "Freestanding soaker tub installation (Plumb Pro catalog task)",
              "4|450": "Drop-in acrylic tub installation (Plumb Pro catalog task)",
              "3.5|320": "Shower pan & drain set (Plumb Pro catalog task)",
              "3.5|220": "Shower valve replacement behind wall (Plumb Pro catalog task)",
              "1.5|85": "Shower valve cartridge only (Plumb Pro catalog task)"},
    "intro": ("Shower and tub work ranges from a ninety-minute cartridge swap to setting a freestanding "
              "soaker tub that two people carry and one plumbs through the floor. This page prices "
              "the five catalog tasks separately — two tubs, a shower pan and drain set, a full valve "
              "replacement behind the wall, and the cartridge-only repair — because quoting them as "
              "one category is how a cartridge problem ends up wearing a valve-replacement price."),
    "how": ("Choose by what is actually being done. A tub task is setting, leveling, connecting the "
            "drain and overflow and testing — the surrounding tile, surround and finish work belongs "
            "to other trades and other money. The pan and drain set is the waterproof foundation of "
            "a shower, priced before tile exists. The valve replacement means opening the wall and "
            "changing the valve body in it; the cartridge task changes only the working insert from "
            "the front, which is why it is 1.5 hours against 3.5."),
    "inputs_text": ("The freestanding tub carries the largest material figure, $850, and 4.5 hours — "
                    "floor drain placement has to be right the first time because nothing hides a "
                    "mistake. The drop-in acrylic is $450 and 4 hours into its deck or alcove. The "
                    "valve replacement's $220 of material is the valve body and trim; the cartridge "
                    "is $85. Wall opening and patching for the valve job is finish work that a fair "
                    "quote either includes by name or excludes by name."),
    "rules_text": ("Shower valves must be pressure-balancing or thermostatic under current code — that "
                   "is the anti-scald protection, and it is not optional on a replacement. Pan "
                   "installations stand or fall on the pre-slope, the liner or membrane system and "
                   "the drain connection, and they are inspected before tile in many jurisdictions. "
                   "A tub or shower drain connects to a trap that must stay accessible where the code "
                   "requires it; burying a slip-joint trap behind a finished ceiling is a future "
                   "ceiling stain with a date on it."),
    "example": ("<p>Freestanding soaker tub at the default rates: labor 4.5 hrs &times; $125 = $562.50; "
                "materials $850 &times; 1.35 = $1,147.50; base $1,710.00; Good $1,799.00; Better "
                "$2,248.75; Best $2,698.50.</p>"),
    "faq": [
        ["My shower drips constantly. Do I need a new valve?",
         "Almost always you need the cartridge, not the valve. The cartridge-only task here is 1.5 hours and $85 of material against 3.5 hours and $220 for a full valve replacement that opens the wall."],
        ["Does the tub price include tile and surround work?",
         "No. The catalog tub tasks cover setting the fixture, connecting drain and overflow, and testing. Tile, surrounds, drywall and finish are other trades and should appear as their own lines in a remodel budget."],
        ["Why does a freestanding tub cost more to install than a drop-in?",
         "Placement and drainage. A drop-in sets into a framed deck with forgiving tolerances; a freestanding tub's drain and filler positions are exposed and exact, and the fixture itself carries a higher material figure."],
        ["What is an anti-scald valve and is it required?",
         "A pressure-balancing or thermostatic valve that keeps shower temperature safe when a toilet flushes or a washer fills. Current plumbing code requires that protection on shower valve replacements."],
    ],
    "sources_extra": ["IPC 2021 Chapter 4 (fixtures, including scald protection for showers); manufacturer pan, liner and valve instructions."],
    "tests": [
        {"in": {"scope": "4.5|850", "labor_rate": 125, "material_markup": 35, "trip_fee": 89},
         "out": _out(562.5, 1147.5, 1710, 1799, 2248.75, 2698.5), "tol": 0.005,
         "note": "Freestanding soaker tub: 4.5 hrs x $125; $850 x 1.35; Good = base + $89."},
        {"in": {"scope": "4|450", "labor_rate": 125, "material_markup": 35, "trip_fee": 89},
         "out": _out(500, 607.5, 1107.5, 1196.5, 1495.625, 1794.75), "tol": 0.005,
         "note": "Drop-in acrylic tub: 4 hrs and $450 material at default rates."},
        {"in": {"scope": "1.5|85", "labor_rate": 125, "material_markup": 35, "trip_fee": 89},
         "out": _out(187.5, 114.75, 302.25, 391.25, 489.0625, 586.875), "tol": 0.005,
         "note": "Valve cartridge only: 1.5 hrs and $85 material at default rates."},
    ],
})

# ---------------------------------------------------------------- page 12
SPECS.append({
    "slug": "garbage-disposal-installation-cost",
    "title": "Garbage Disposal Installation Cost",
    "meta": "What garbage disposal installation costs for a 1/2 HP or 3/4 HP quiet unit, or an unjam-and-clear visit, from Plumb Pro catalog hours and materials.",
    "summary": "Price a disposal swap by horsepower and sound rating, or the short unjam visit that solves many 'dead' disposals.",
    "mode": "options",
    "scope_label": "Disposal scope",
    "options": [["1.5|140", "1/2 HP replacement"], ["1.75|230", "3/4 HP quiet"],
                ["0.75|15", "Unjam & clear only"]],
    "names": {"1.5|140": "1/2 HP garbage disposal replacement (Plumb Pro catalog task)",
              "1.75|230": "3/4 HP quiet garbage disposal replacement (Plumb Pro catalog task)",
              "0.75|15": "Garbage disposal unjam & clear only (Plumb Pro catalog task)"},
    "intro": ("A disposal job is usually one of three things: a like-for-like replacement of a failed "
              "unit, an upgrade to a larger and quieter model, or no replacement at all — just a "
              "jam cleared and the unit reset. This page prices all three catalog tasks so the "
              "difference is visible before anyone sells you a unit you may not need. The unjam task "
              "exists on this page deliberately: a disposal that hums or sits silent is very often "
              "jammed or tripped, not dead."),
    "how": ("Choose unjam and clear when the unit hums, trips its reset or stopped on something hard — "
            "the fix is freeing the flywheel and clearing the chamber. Choose a replacement when the "
            "body leaks, the motor is burned out or the unit is at end of life. The 3/4 HP quiet "
            "model carries more material and slightly more time for its size and insulation. Every "
            "replacement includes mounting, discharge connection, dishwasher inlet where fitted, and "
            "a leak and operation test."),
    "inputs_text": ("Material separates the tasks: $140 for the 1/2 HP unit, $230 for the 3/4 HP quiet "
                    "unit, $15 for an unjam. Hours run 1.5, 1.75 and 0.75 in the same order. What the "
                    "starters assume is an existing disposal with a sound mounting flange and a working "
                    "electrical supply. A first-time installation where none existed — new wiring, new "
                    "mounting, drain rework — is a bigger job than a replacement and should never be "
                    "quoted from this page's replacement figures."),
    "rules_text": ("Disposals connect to the sanitary drainage through a trap like any fixture, and the "
                   "dishwasher discharge must loop up to the countertop or an air gap where required, "
                   "so dishwasher water cannot siphon back. Electrical supply is either a cord or "
                   "hardwired depending on local code. Fibrous and starchy waste jams and clogs more "
                   "disposals than hardware failure does; cold water and a full stream while grinding "
                   "is the operating rule that keeps the replacement you just bought alive."),
    "example": ("<p>1/2 HP replacement at the default rates: labor 1.5 hrs &times; $125 = $187.50; "
                "materials $140 &times; 1.35 = $189.00; base $376.50; Good $465.50; Better $581.88; "
                "Best $698.25.</p>"),
    "faq": [
        ["My disposal hums but does not grind. Is it dead?",
         "Probably jammed, not dead. The unjam and clear task — 0.75 hours and $15 of material — exists for exactly that symptom. A burned-out motor or a leaking body is what justifies a replacement."],
        ["Is 3/4 HP worth it over 1/2 HP?",
         "For larger households and heavier use, the bigger motor jams less and the quiet insulation is a real difference under an open-plan kitchen. The catalog difference is $90 of material and a quarter hour — decide on use, not on salesmanship."],
        ["Can a disposal be installed where there was none?",
         "Yes, but it is not the replacement priced here. A first install can need electrical work, mounting and drain changes. Get it quoted as its own job with those lines named."],
        ["What should never go in a disposal?",
         "Grease, coffee grounds in quantity, fibrous skins and husks, and starchy loads like pasta and potato peels are the classic clog and jam list. Cold water, run before and after grinding, is the simple rule."],
    ],
    "sources_extra": ["Manufacturer installation instructions for garbage disposals; local electrical code for cord vs hardwired supply."],
    "tests": [
        {"in": {"scope": "1.5|140", "labor_rate": 125, "material_markup": 35, "trip_fee": 89},
         "out": _out(187.5, 189, 376.5, 465.5, 581.875, 698.25), "tol": 0.005,
         "note": "1/2 HP replacement: 1.5 hrs x $125; $140 x 1.35; Good = base + $89."},
        {"in": {"scope": "1.75|230", "labor_rate": 125, "material_markup": 35, "trip_fee": 89},
         "out": _out(218.75, 310.5, 529.25, 618.25, 772.8125, 927.375), "tol": 0.005,
         "note": "3/4 HP quiet: 1.75 hrs and $230 material at default rates."},
        {"in": {"scope": "0.75|15", "labor_rate": 125, "material_markup": 35, "trip_fee": 89},
         "out": _out(93.75, 20.25, 114, 203, 253.75, 304.5), "tol": 0.005,
         "note": "Unjam & clear only: 0.75 hrs and $15 material at default rates."},
    ],
})

# ---------------------------------------------------------------- page 13
SPECS.append({
    "slug": "water-line-replacement-cost",
    "title": "Water Line Replacement Cost",
    "meta": "What a trenchless water main replacement costs from Plumb Pro catalog hours and materials, with shutoff valve and pressure test add-ons.",
    "summary": "Price a trenchless main water line replacement, plus the shutoff valve and pressure test that belong with it.",
    "mode": "options",
    "scope_label": "Water line scope",
    "options": [["8|850", "Trenchless main replacement"]],
    "names": {"8|850": "Trenchless main water line replacement (Plumb Pro catalog task)"},
    "addons": [
        {"id": "shutoff_valve", "label": "Add main shutoff ball valve", "value": "2|95",
         "name": "Main shutoff ball valve (Plumb Pro catalog task)", "help": "Catalog starter: 2 hrs, $95 material."},
        {"id": "pressure_test", "label": "Add pressure test & inspection", "value": "0.75|15",
         "name": "Pressure test & inspection (Plumb Pro catalog task)", "help": "Catalog starter: 0.75 hrs, $15 material."},
    ],
    "intro": ("The main water line is the pipe from the meter or well to the house, and when it fails "
              "by age, corrosion or root-crushing pressure from shifting ground, replacement is the "
              "fix. This page prices the catalog's trenchless main replacement — the method that "
              "pulls or bores a new line through the old path with digging concentrated at the two "
              "ends instead of a trench the whole way — plus the two add-ons that belong with it: a "
              "new main shutoff ball valve and a pressure test and inspection of the result."),
    "how": ("The single scope here is deliberate: trenchless replacement is one defined catalog task "
            "at 8 hours and $850 of material, covering the new line pulled or bored in, the end "
            "connections and testing of the run. What moves a real job off the starter is length, "
            "depth, soil and what the line passes under — a driveway or a mature tree costs more "
            "than open lawn. Open-trench replacement is a different method with a different price "
            "shape and is not what this page prices."),
    "inputs_text": ("The shutoff valve add-on, 2 hours and $95, replaces the old gate valve — the kind "
                    "that fails half-closed when you need it most — with a quarter-turn ball valve "
                    "while the water is already off and the line already open. The pressure test "
                    "add-on, 0.75 hours and $15, is the same catalog task sold across this site: "
                    "proof, in writing, that the new line holds. Both are cheapest on the day of the "
                    "replacement and most expensive as separate visits later."),
    "rules_text": ("The service line is permit work, the utility's rules govern the meter connection, "
                   "and buried work gets located and inspected before it is covered. Know which "
                   "portion of the line is yours: in most areas the homeowner owns from the meter to "
                   "the house, and the utility owns the rest — a quote should state where the "
                   "responsibility line falls on your property. Pipe material and burial depth follow "
                   "local code and frost depth, which is why northern quotes carry numbers southern "
                   "ones do not."),
    "example": ("<p>Trenchless main replacement at the default rates: labor 8 hrs &times; $125 = "
                "$1,000.00; materials $850 &times; 1.35 = $1,147.50; base $2,147.50; Good $2,236.50; "
                "Better $2,795.63; Best $3,354.75.</p>"),
    "faq": [
        ["What does trenchless actually mean here?",
         "The new line is pulled or bored through the ground along the old line's path, with excavation concentrated at the entry and exit points instead of an open trench the full length — which is why lawn and driveway restoration largely disappear from the job."],
        ["Why replace the shutoff valve at the same time?",
         "Because the water is off, the line is open and the old valve is exposed. At 2 hours and $95 of material as an add-on, it is the cheapest that valve will ever be to replace, and a working main shutoff is the most useful valve in the house."],
        ["How long will the water be off?",
         "Plan on the working day of the replacement. The catalog's 8 hours are labor hours for the task; the crew should tell you the shutoff window in advance so the house can prepare."],
        ["Is my whole line my responsibility?",
         "Usually from the meter to the house, yes — but the exact responsibility point is set by your utility and municipality. Confirm it before assuming a failure near the street is yours to pay for."],
    ],
    "sources_extra": ["IPC 2021 Chapter 6 (water supply); local utility rules for meter connections and frost-depth burial requirements."],
    "tests": [
        {"in": {"scope": "8|850", "shutoff_valve": "0|0", "pressure_test": "0|0", "labor_rate": 125, "material_markup": 35, "trip_fee": 89},
         "out": _out(1000, 1147.5, 2147.5, 2236.5, 2795.625, 3354.75), "tol": 0.005,
         "note": "Trenchless main replacement: 8 hrs x $125; $850 x 1.35; Good = base + $89."},
        {"in": {"scope": "8|850", "shutoff_valve": "2|95", "pressure_test": "0|0", "labor_rate": 125, "material_markup": 35, "trip_fee": 89},
         "out": _out(1250, 1275.75, 2525.75, 2614.75, 3268.4375, 3922.125), "tol": 0.005,
         "note": "Replacement plus shutoff valve add-on: 10 hrs and $945 material at default rates."},
        {"in": {"scope": "8|850", "shutoff_valve": "0|0", "pressure_test": "0|0", "labor_rate": 200, "material_markup": 50, "trip_fee": 100},
         "out": _out(1600, 1275, 2875, 2975, 3718.75, 4462.5), "tol": 0.005,
         "note": "Replacement at user rates: 8 hrs x $200; $850 x 1.50; Good = base + $100."},
    ],
})

# ---------------------------------------------------------------- page 14
SPECS.append({
    "slug": "backflow-preventer-cost",
    "title": "Backflow Preventer and Backwater Valve Cost",
    "meta": "What a sewer backwater valve install costs, how it differs from a backflow preventer, and what annual backflow testing involves, from Plumb Pro catalog values.",
    "summary": "Price a sewer backwater valve install, understand how it differs from a backflow preventer, and add an annual test visit.",
    "mode": "options",
    "scope_label": "Scope",
    "options": [["5|390", "Sewer backwater valve install"]],
    "names": {"5|390": "Sewer backwater valve install (Plumb Pro catalog task)"},
    "addons": [
        {"id": "annual_test", "label": "Add annual test visit (time-and-report starter)", "value": "1|25",
         "name": "Annual test visit (time-and-report starter)",
         "help": "A time-and-report starter: 1 hr and $25 material. Annual backflow testing is a separate service priced from time on site — see the content below."},
    ],
    "intro": ("Two different devices hide behind similar names, and confusing them wastes money. A "
              "backwater valve sits in your sewer line and stops city sewage from flowing backward "
              "into your basement during a surcharge. A backflow preventer sits on a pressurized "
              "water line and stops your water from being pushed or siphoned back into the public "
              "supply. This page prices the install the catalog carries — the sewer backwater valve "
              "— and treats annual backflow testing as what it is: a separate service."),
    "how": ("The backwater valve install is a 5-hour, $390-material catalog task: excavate or access "
            "the building sewer, cut in the valve with its access box, bed and backfill, and test it. "
            "The annual test visit option is labelled a time-and-report starter — 1 hour and $25 — "
            "because annual backflow testing is a separate service priced from time on site: a "
            "certified tester connects gauges to the assembly, records the readings, files the report "
            "your water authority requires, and the price follows the tester's time and the filing, "
            "not a fixture-style catalog task."),
    "inputs_text": ("The valve's hours assume access to the building sewer where it leaves the house; a "
                    "deep line, a finished floor over the access point, or a line that first needs a "
                    "cleanout all move a real job above the starter. The test visit's single hour is "
                    "a starter for one assembly tested and reported; multiple assemblies, a failed "
                    "test and the repair that follows are additional time. Neither figure includes "
                    "any fee your water authority charges for filing, which varies by city."),
    "rules_text": ("Backflow preventers on pressurized lines — the RPZ and double-check assemblies on "
                   "irrigation, commercial and fire lines — must be tested annually in most "
                   "jurisdictions, by a tester certified for the work, with results filed to the "
                   "water authority. A backwater valve has the opposite maintenance profile: no "
                   "annual certified test, but the flap and seals need periodic inspection and "
                   "cleaning, and the valve must stay accessible — burying its access under a "
                   "finished floor defeats it. Know which device your notice from the city is about "
                   "before you buy either one."),
    "example": ("<p>Sewer backwater valve install at the default rates: labor 5 hrs &times; $125 = "
                "$625.00; materials $390 &times; 1.35 = $526.50; base $1,151.50; Good $1,240.50; "
                "Better $1,550.63; Best $1,860.75.</p>"),
    "faq": [
        ["What is the difference between a backwater valve and a backflow preventer?",
         "A backwater valve protects your house from the sewer: it closes when sewage tries to flow backward into your basement. A backflow preventer protects the public water supply from your house: it stops pressurized water from reversing into the city main. Different pipes, different risks, different devices."],
        ["Why is annual testing priced from time on site?",
         "Because a test is a service visit, not an installation: gauge readings on the assembly, a pass or fail, and a report filed with the water authority. The starter here is 1 hour and $25; the real price follows the tester's time, the number of assemblies and the local filing requirements."],
        ["Does a backwater valve need maintenance?",
         "Yes, but not a certified annual test. The flap and seals should be inspected and cleaned periodically, and the access cover must stay reachable. A valve that cannot be reached cannot be serviced."],
        ["My city sent me a testing notice. Which device do I have?",
         "Testing notices are about backflow preventers on pressurized lines — irrigation, commercial services and similar. If your notice names an assembly and a file-by date, you need a certified tester visit, which is the test option priced on this page."],
    ],
    "sources_extra": ["IPC 2021 backwater valve and backflow provisions (Chapters 7 and 6); local water authority cross-connection control rules and testing requirements."],
    "tests": [
        {"in": {"scope": "5|390", "annual_test": "0|0", "labor_rate": 125, "material_markup": 35, "trip_fee": 89},
         "out": _out(625, 526.5, 1151.5, 1240.5, 1550.625, 1860.75), "tol": 0.005,
         "note": "Backwater valve install: 5 hrs x $125; $390 x 1.35; Good = base + $89."},
        {"in": {"scope": "5|390", "annual_test": "1|25", "labor_rate": 125, "material_markup": 35, "trip_fee": 89},
         "out": _out(750, 560.25, 1310.25, 1399.25, 1749.0625, 2098.875), "tol": 0.005,
         "note": "Valve install plus annual test visit starter: 6 hrs and $415 material at default rates."},
        {"in": {"scope": "5|390", "annual_test": "0|0", "labor_rate": 200, "material_markup": 50, "trip_fee": 100},
         "out": _out(1000, 585, 1585, 1685, 2106.25, 2527.5), "tol": 0.005,
         "note": "Valve install at user rates: 5 hrs x $200; $390 x 1.50; Good = base + $100."},
    ],
})

# ---------------------------------------------------------------- page 15
SPECS.append({
    "slug": "sump-pump-installation-cost",
    "title": "Sump Pump Installation Cost",
    "meta": "What sump pump replacement costs — a 1/2 HP sump pump, a sewage ejector pump, or a battery backup system — from Plumb Pro catalog hours and materials.",
    "summary": "Price a sump or ejector pump replacement, or the battery backup that keeps the pit empty when the power is out.",
    "mode": "options",
    "scope_label": "Pump scope",
    "options": [["2|240", "Sump pump replacement 1/2 HP"], ["3|450", "Sewage ejector pump replacement"],
                ["3|480", "Battery backup system"]],
    "names": {"2|240": "Sump pump replacement 1/2 HP (Plumb Pro catalog task)",
              "3|450": "Sewage ejector pump replacement (Plumb Pro catalog task)",
              "3|480": "Battery backup sump system (Plumb Pro catalog task)"},
    "intro": ("Three different pumps get called 'the sump pump' in most houses. The sump pump moves "
              "groundwater out of the pit before it reaches the floor. The sewage ejector grinds and "
              "lifts waste from a basement bathroom up to the sewer. The battery backup does nothing "
              "at all until the power fails during a storm — which is, of course, exactly when the "
              "pit fills fastest. This page prices each catalog replacement separately so the quotes "
              "you get can be compared like for like."),
    "how": ("Pick the pump that matches the pit. A sump replacement is 2 catalog hours and $240 of "
            "material: swap the pump, set the float, connect the discharge with a check valve and "
            "test through a full cycle. The ejector is 3 hours and $450 — it handles solids, sits in "
            "a sealed, vented basin and connects to a pressurized discharge. The battery backup is "
            "3 hours and $480 for the secondary pump, battery and charger installed alongside the "
            "primary pump, which it does not replace."),
    "inputs_text": ("Material is the story on this page: the ejector costs nearly twice the sump pump "
                    "because it is a heavier machine doing dirtier work, and the backup system's "
                    "figure is mostly battery and charger. Hours assume the pit, discharge piping and "
                    "power are in place and sound. A failed check valve, a discharge that freezes or "
                    "a pit that needs replacing are separate findings a fair quote names on site "
                    "rather than folding silently into the pump price."),
    "rules_text": ("Sump discharge has to go where local code sends it — typically outside, away from "
                   "the foundation, and in many cities never into the sanitary sewer. Ejector basins "
                   "must be sealed and vented, because they hold sewage gas as well as sewage. A check "
                   "valve on the discharge keeps pumped water from running back into the pit. Test any "
                   "pump by filling the pit with water and watching a full cycle before the tech "
                   "leaves; a pump that has not run under your eyes has not been installed, only placed."),
    "example": ("<p>Sump pump replacement 1/2 HP at the default rates: labor 2 hrs &times; $125 = "
                "$250.00; materials $240 &times; 1.35 = $324.00; base $574.00; Good $663.00; Better "
                "$828.75; Best $994.50.</p>"),
    "faq": [
        ["How long should a sump pump last?",
         "Roughly seven to ten years in typical service, less in a pit that cycles constantly. Age plus a storm season is the argument for replacing on your schedule instead of the pump's."],
        ["Is a battery backup worth it?",
         "If your pit fills during storms — when outages happen — the backup is the difference between a working system and a flooded basement at the worst moment. It is priced here as its own system: a secondary pump, battery and charger at 3 hours and $480 of material."],
        ["What is the difference between a sump pump and an ejector pump?",
         "A sump pump moves clear groundwater. An ejector pump handles sewage from below-grade fixtures, passing solids and lifting waste to the sewer from a sealed, vented basin — which is why it carries more hours and nearly double the material cost."],
        ["Why did my new pump run constantly after installation?",
         "Usually a float set wrong, a missing or failed check valve letting discharge run back, or a discharge problem — all installation findings, which is why a full witnessed cycle test before the tech leaves matters."],
    ],
    "sources_extra": ["IPC 2021 provisions for sump and ejector pits and discharge; manufacturer pump sizing and installation instructions."],
    "tests": [
        {"in": {"scope": "2|240", "labor_rate": 125, "material_markup": 35, "trip_fee": 89},
         "out": _out(250, 324, 574, 663, 828.75, 994.5), "tol": 0.005,
         "note": "Sump pump replacement: 2 hrs x $125; $240 x 1.35; Good = base + $89."},
        {"in": {"scope": "3|450", "labor_rate": 125, "material_markup": 35, "trip_fee": 89},
         "out": _out(375, 607.5, 982.5, 1071.5, 1339.375, 1607.25), "tol": 0.005,
         "note": "Sewage ejector replacement: 3 hrs and $450 material at default rates."},
        {"in": {"scope": "3|480", "labor_rate": 125, "material_markup": 35, "trip_fee": 89},
         "out": _out(375, 648, 1023, 1112, 1390, 1668), "tol": 0.005,
         "note": "Battery backup system: 3 hrs and $480 material at default rates."},
    ],
})

# ---------------------------------------------------------------- page 16
SPECS.append({
    "slug": "water-softener-installation-cost",
    "title": "Water Softener Installation Cost",
    "meta": "What water treatment installation costs — a whole-house softener, a whole-house carbon filter, or an under-sink RO system — from Plumb Pro catalog values.",
    "summary": "Price the three common water treatment installs by what they actually treat: hardness, taste and chemicals, or one drinking tap.",
    "mode": "options",
    "scope_label": "Treatment scope",
    "options": [["4|750", "Whole-house softener install"], ["3|420", "Whole-house carbon filter"],
                ["2.5|280", "Under-sink RO system"]],
    "names": {"4|750": "Whole-house softener install (Plumb Pro catalog task)",
              "3|420": "Whole-house carbon filter install (Plumb Pro catalog task)",
              "2.5|280": "Under-sink reverse osmosis system install (Plumb Pro catalog task)"},
    "intro": ("Water treatment is three different purchases that get sold as one. A softener removes "
              "hardness — the calcium and magnesium that scale water heaters, spot glass and shorten "
              "appliance life. A whole-house carbon filter treats taste, odor and chlorine for every "
              "tap. An under-sink reverse osmosis system polishes drinking water at one faucet. This "
              "page prices the three catalog installs separately, because the right question is not "
              "which is best but which problem your water actually has."),
    "how": ("Choose by the problem a water test shows. The softener install is 4 hours and $750 of "
            "material: cut into the main, set the bypass, run the drain for regeneration backwash and "
            "program the valve. The carbon filter is 3 hours and $420, plumbed in line on the main "
            "without the drain and brine tank. The RO system is 2.5 hours and $280 under one sink, "
            "with its own faucet, a drain connection and a small storage tank. Sizing follows the "
            "house's flow and, for a softener, the measured hardness."),
    "inputs_text": ("Hours and material step down from softener to carbon to RO in line with how much "
                    "plumbing each involves. What the starters assume is an accessible main with room "
                    "for the equipment and a drain within reach. A softener also needs an electrical "
                    "outlet for its valve. Hose bibbs and irrigation are normally left unsoftened — "
                    "softening outdoor water wastes capacity and adds sodium to the yard — and a good "
                    "install plan states the bypass arrangement in writing."),
    "rules_text": ("Treatment claims should follow a water test, not a sales script: hardness in grains "
                   "per gallon sizes a softener, and contaminant claims belong to certified testing. "
                   "Softener discharge and backwash go to the drain under local rules, and some "
                   "jurisdictions restrict softeners on septic systems or ban certain types outright — "
                   "local amendments govern. Cross-connection rules apply to every drain connection "
                   "here: an air gap where required is not a detail, it is the difference between "
                   "treatment equipment and a contamination path."),
    "example": ("<p>Whole-house softener install at the default rates: labor 4 hrs &times; $125 = "
                "$500.00; materials $750 &times; 1.35 = $1,012.50; base $1,512.50; Good $1,601.50; "
                "Better $2,001.88; Best $2,402.25.</p>"),
    "faq": [
        ["Do I need a softener, a filter, or both?",
         "They treat different things. Hardness — scale, spots, stiff laundry — is the softener's job. Taste, odor and chlorine across the whole house is the carbon filter's. Drinking-water polish at one tap is RO. A water test tells you which problems you actually have."],
        ["Does a softener make water taste better?",
         "Not its job, and softened water is not the same as filtered water. If taste is the complaint, the carbon filter or the RO system is the purchase; if scale is the complaint, the softener is."],
        ["What ongoing costs come with a softener?",
         "Salt for the brine tank, periodic cleaning, and eventual resin replacement. None of that is in the install price here, and a fair quote names the maintenance honestly instead of presenting treatment as fit-and-forget."],
        ["Should outdoor faucets be softened?",
         "Normally no. Softening hose bibbs wastes softener capacity and puts sodium on the garden. The install should bypass outdoor lines, and the plan should say so before the pipe is cut."],
    ],
    "sources_extra": ["Local water quality reports and certified water testing for hardness and contaminants; manufacturer sizing instructions for softeners, carbon filters and RO systems."],
    "tests": [
        {"in": {"scope": "4|750", "labor_rate": 125, "material_markup": 35, "trip_fee": 89},
         "out": _out(500, 1012.5, 1512.5, 1601.5, 2001.875, 2402.25), "tol": 0.005,
         "note": "Whole-house softener: 4 hrs x $125; $750 x 1.35; Good = base + $89."},
        {"in": {"scope": "3|420", "labor_rate": 125, "material_markup": 35, "trip_fee": 89},
         "out": _out(375, 567, 942, 1031, 1288.75, 1546.5), "tol": 0.005,
         "note": "Whole-house carbon filter: 3 hrs and $420 material at default rates."},
        {"in": {"scope": "2.5|280", "labor_rate": 125, "material_markup": 35, "trip_fee": 89},
         "out": _out(312.5, 378, 690.5, 779.5, 974.375, 1169.25), "tol": 0.005,
         "note": "Under-sink RO system: 2.5 hrs and $280 material at default rates."},
    ],
})

# ---------------------------------------------------------------- page 17 (model)
_ROUGHIN_JS = """function compute(v){
var wc=v.water_closets||0; var lav=v.lavatories||0; var ts=v.tub_showers||0; var ks=v.kitchen_sinks||0;
var hrs=wc*4.0+lav*2.5+ts*5.0+ks*3.0; var mat=wc*180+lav*120+ts*260+ks*150;
var parts=[];
if(wc>0){parts.push(wc+' x water closet rough-in');}
if(lav>0){parts.push(lav+' x lavatory rough-in');}
if(ts>0){parts.push(ts+' x tub/shower valve with drain rough-in');}
if(ks>0){parts.push(ks+' x kitchen sink rough-in');}
var labor=hrs*v.labor_rate; var materials=mat*(1+v.material_markup/100);
var base=labor+materials; var good=base+v.trip_fee; var better=good*1.25; var best=good*1.5;
return {labor: labor, materials: materials, base: base, good: good, better: better, best: best,
covers: (parts.length?parts.join('; '):'No fixtures selected')+'. Starter per-fixture estimating values (supply + DWV rough-in combined) shown so you can see the math \\u2014 not published prices; adjustable in the full toolkit.',
verdict: 'ok', verdict_text: 'Starter per-fixture estimating values, not published prices. Finish work, permits and inspection are separate.'};
}"""

SPECS.append({
    "slug": "bathroom-rough-in-cost",
    "title": "Bathroom Rough-In Cost",
    "meta": "What a bathroom rough-in costs per fixture — water closets, lavatories, tub and shower valves, kitchen sinks — using starter per-fixture estimating values.",
    "summary": "Model a rough-in by fixture count with starter per-fixture values for supply and DWV combined, and see where finish work separates.",
    "mode": "custom",
    "model": True,
    "inputs_job": [
        {"id": "water_closets", "label": "Water closets", "type": "number", "unit": "count",
         "default": 1, "step": 1, "min": 0, "group": "The job",
         "help": "Starter per-fixture estimating value: 4.0 hrs and $180 each, supply + DWV rough-in combined. Adjustable in the full toolkit."},
        {"id": "lavatories", "label": "Lavatories", "type": "number", "unit": "count",
         "default": 1, "step": 1, "min": 0, "group": "The job",
         "help": "Starter per-fixture estimating value: 2.5 hrs and $120 each, supply + DWV rough-in combined."},
        {"id": "tub_showers", "label": "Tub/shower valves with drain", "type": "number", "unit": "count",
         "default": 1, "step": 1, "min": 0, "group": "The job",
         "help": "Starter per-fixture estimating value: 5.0 hrs and $260 each, supply + DWV rough-in combined."},
        {"id": "kitchen_sinks", "label": "Kitchen sinks", "type": "number", "unit": "count",
         "default": 0, "step": 1, "min": 0, "group": "The job",
         "help": "Starter per-fixture estimating value: 3.0 hrs and $150 each, supply + DWV rough-in combined."},
    ],
    "compute_js": _ROUGHIN_JS,
    "ref_table": {"caption": "Starter per-fixture estimating values — supply + DWV rough-in combined (estimating values, adjustable in the full toolkit)",
                  "head": ["Fixture", "Labor hrs each", "Material $ each"],
                  "rows": [["Water closet", "4.0", "$180"], ["Lavatory", "2.5", "$120"],
                           ["Tub/shower valve with drain", "5.0", "$260"], ["Kitchen sink", "3.0", "$150"]]},
    "intro": ("A rough-in is the plumbing that disappears into the walls and floor: the supply lines, "
              "drains, waste and vent piping for a new or remodeled bathroom, installed and inspected "
              "before a single fixture is set. This page models it the way estimators build it — per "
              "fixture — using starter per-fixture estimating values that combine supply and DWV "
              "rough-in for each water closet, lavatory, tub or shower and kitchen sink, so an "
              "addition or a remodel can be priced by counting fixtures."),
    "how": ("Enter the fixture counts and the model multiplies each count by its starter hours and "
            "material, then runs the same price math as the rest of the site. A tub or shower carries "
            "the most per fixture because it combines a valve, a drain and an overflow path in the "
            "wall and floor. What the model deliberately leaves out is finish work — setting "
            "fixtures, connecting trim, testing for use — because rough-in and finish are separate "
            "phases, separately inspected and usually separately quoted."),
    "inputs_text": ("The starter values are estimating values, stated openly and adjustable in the full "
                    "toolkit: water closet 4.0 hours and $180, lavatory 2.5 hours and $120, tub or "
                    "shower valve with drain 5.0 hours and $260, kitchen sink 3.0 hours and $150 — "
                    "each combining the supply and the drain-waste-vent rough-in for that fixture. "
                    "Long runs back to existing lines, a new vent through the roof, or tying into "
                    "cast iron instead of plastic all push a real job above the per-fixture starters."),
    "rules_text": ("Rough-in is inspected before it is covered — that inspection, and the permit behind "
                   "it, vary by jurisdiction in fee, timing and what the inspector wants to see "
                   "pressure-tested, so permit and inspection costs are never honestly foldable into "
                   "a universal per-fixture number. Drain sizing and venting follow the fixture-unit "
                   "tables in IPC Chapter 7 and the water supply sizing in Chapter 6. Dimensions "
                   "matter before walls close: a water closet flange set at the wrong rough-in "
                   "distance is a cheap fix now and a floor tear-out later."),
    "example": ("<p>One water closet, one lavatory and one tub/shower at the default rates: hours "
                "4.0 + 2.5 + 5.0 = 11.5 &times; $125 = $1,437.50 labor; material $180 + $120 + $260 = "
                "$560 &times; 1.35 = $756.00; base $2,193.50; Good $2,282.50; Better $2,853.13; Best "
                "$3,423.75. Starter estimating values — not published prices.</p>"),
    "faq": [
        ["What is the difference between rough-in and finish work?",
         "Rough-in is the hidden piping — supply, drain, waste and vent — installed and inspected before walls close. Finish work is setting the fixtures, connecting traps and supplies, and fitting trim after the surfaces are done. They are separate phases and are usually quoted separately."],
        ["Why is the tub or shower the most expensive fixture to rough in?",
         "It combines the most systems in one place: hot and cold supply to a valve set at an exact height, a drain, an overflow on a tub, and venting — 5.0 starter hours and $260 of material against 2.5 hours and $120 for a lavatory."],
        ["Are permits and inspection included in these figures?",
         "No, and they cannot honestly be: permit fees, inspection scheduling and test requirements vary by jurisdiction. A real rough-in quote should name the permit as its own line with the local fee attached."],
        ["Can I use this model for a whole new bathroom addition?",
         "Yes, as a starting model — count the fixtures and you have the shape of the price. Then adjust for the addition's realities the model cannot see: distance to the existing lines, vent routing, and whether the existing system can take the added load."],
    ],
    "sources_extra": ["IPC 2021 Chapter 6 (water supply sizing) and Chapter 7 (sanitary drainage, fixture units and venting)."],
    "tests": [
        {"in": {"water_closets": 1, "lavatories": 1, "tub_showers": 1, "kitchen_sinks": 0, "labor_rate": 125, "material_markup": 35, "trip_fee": 89},
         "out": _out(1437.5, 756, 2193.5, 2282.5, 2853.125, 3423.75), "tol": 0.005,
         "note": "Model hand-check: 11.5 hrs (4.0+2.5+5.0) x $125; $560 material ($180+$120+$260) x 1.35; Good = base + $89."},
        {"in": {"water_closets": 2, "lavatories": 2, "tub_showers": 1, "kitchen_sinks": 1, "labor_rate": 125, "material_markup": 35, "trip_fee": 89},
         "out": _out(2625, 1363.5, 3988.5, 4077.5, 5096.875, 6116.25), "tol": 0.005,
         "note": "Model hand-check: 21 hrs and $1,010 material from the per-fixture starter values."},
        {"in": {"water_closets": 0, "lavatories": 0, "tub_showers": 0, "kitchen_sinks": 1, "labor_rate": 125, "material_markup": 35, "trip_fee": 89},
         "out": _out(375, 202.5, 577.5, 666.5, 833.125, 999.75), "tol": 0.005,
         "note": "Kitchen sink only: 3.0 hrs x $125; $150 x 1.35."},
    ],
})

# ---------------------------------------------------------------- page 18
SPECS.append({
    "slug": "service-call-cost",
    "title": "Service Call and Trip Fee Cost",
    "meta": "What a plumbing service call costs, what a trip or diagnostic fee actually pays for, and how flat-rate shops roll it into the job price.",
    "summary": "An explainer with a calculator: price four common first-visit tasks and see exactly what share of the price the trip fee is.",
    "mode": "options",
    "trip_share": True,
    "scope_label": "First-visit task",
    "options": [["1|25", "Emergency leak isolation call"], ["0.75|15", "Pressure test & inspection"],
                ["1.25|45", "Camera inspection"], ["0.75|25", "Flapper/fill valve repair"]],
    "names": {"1|25": "Emergency leak isolation call (Plumb Pro catalog task)",
              "0.75|15": "Pressure test & inspection (Plumb Pro catalog task)",
              "1.25|45": "Camera inspection (Plumb Pro catalog task)",
              "0.75|25": "Flapper/fill valve repair (Plumb Pro catalog task)"},
    "intro": ("Every plumbing bill starts with a truck rolling, and this page explains what that "
              "costs and why — with a calculator attached. A trip fee, also sold as a diagnostic or "
              "service call fee, is the charge for getting a licensed plumber and a stocked truck to "
              "your door and finding out what is actually wrong. Below, four common first-visit "
              "catalog tasks are priced the same way as everywhere on this site, and the verdict line "
              "under the results shows exactly what share of the Good price the trip fee is."),
    "how": ("The fee exists because of unbillable drive time math. A tech who completes five jobs in "
            "a day may spend two or more hours driving between them — hours no customer is working "
            "in front of, but which the shop still pays for in wages, fuel, insurance and the truck "
            "itself. Spread honestly across the day's jobs, that is the trip fee. Flat-rate shops "
            "handle it the second way: they roll it into the job price, so the quoted price for the "
            "repair already contains the visit. On this site that is exactly how the math runs — "
            "the trip fee is already inside every Good price, added once to the base, never twice."),
    "inputs_text": ("The four tasks are real first-visit work: isolating an emergency leak (1 hour, "
                    "$25), a pressure test and inspection (0.75 hours, $15), a camera inspection "
                    "(1.25 hours, $45) and a flapper and fill valve repair (0.75 hours, $25). Change "
                    "the trip fee under Your rates and watch the verdict line: on a small task the "
                    "fee is a large share of the Good price, and on a large job it nearly disappears "
                    "— which is why the same fee feels steep on a flapper and invisible on a repipe."),
    "rules_text": ("Judge a fee by what it buys and what is credited. A fair service call fee buys a "
                   "real diagnosis and a written, itemized price for the repair before work starts. "
                   "Ask whether the fee is credited toward the repair if you proceed — many flat-rate "
                   "shops roll it in so completely that the question answers itself, because the fee "
                   "is inside the quoted price rather than added on top. What is never fair is paying "
                   "the fee twice: once as a line and again buried in a repair price built to include "
                   "it. The numbers on this page let you check which one you are being offered."),
    "example": ("<p>Emergency leak isolation call at the default rates: labor 1 hr &times; $125 = "
                "$125.00; materials $25 &times; 1.35 = $33.75; base $158.75; Good $247.75 — of which "
                "the $89 trip fee is 35.9%. Better $309.69; Best $371.63.</p>"),
    "faq": [
        ["Why do plumbers charge just to come out?",
         "Because the drive is real cost: wages for unbillable travel time, fuel, insurance and a stocked truck. The fee spreads that cost across the day's jobs honestly instead of hiding it inside inflated repair prices."],
        ["Is the trip fee separate from the repair price?",
         "It depends on the shop's model. Time-and-material shops often charge it as a line, sometimes credited toward the repair. Flat-rate shops roll it into the job price — and on this site it is already inside every Good price, so it is never charged twice."],
        ["What share of a small job is the trip fee?",
         "A large one. At the defaults on this page, the $89 fee is about 36 percent of the $247.75 Good price for an emergency leak isolation call. Use the verdict line under the results to see the share for any task and fee you enter."],
        ["Can I avoid the fee by describing the problem on the phone?",
         "You can narrow it, and a good shop will try. But many problems cannot be priced honestly unseen — the fee buys the diagnosis that makes the written quote possible, which protects you from a phone guess that doubles on site."],
    ],
    "sources_extra": ["Plumb Pro catalog tasks for first-visit and diagnostic work, as listed in the scope menu on this page."],
    "tests": [
        {"in": {"scope": "1|25", "labor_rate": 125, "material_markup": 35, "trip_fee": 89},
         "out": _out(125, 33.75, 158.75, 247.75, 309.6875, 371.625), "tol": 0.005,
         "note": "Emergency leak isolation: 1 hr x $125; $25 x 1.35; Good = base + $89 (trip fee is 35.9% of Good)."},
        {"in": {"scope": "0.75|15", "labor_rate": 125, "material_markup": 35, "trip_fee": 89},
         "out": _out(93.75, 20.25, 114, 203, 253.75, 304.5), "tol": 0.005,
         "note": "Pressure test & inspection: 0.75 hrs and $15 material at default rates."},
        {"in": {"scope": "0.75|25", "labor_rate": 125, "material_markup": 35, "trip_fee": 89},
         "out": _out(93.75, 33.75, 127.5, 216.5, 270.625, 324.75), "tol": 0.005,
         "note": "Flapper/fill valve repair: 0.75 hrs and $25 material at default rates."},
    ],
})

PAGES = [_build(s) for s in SPECS]

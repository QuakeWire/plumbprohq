# -*- coding: utf-8 -*-
"""Homeowner tools for Plumb Pro HQ (Dec 18, 2026 additions 20-23).

Four interactive pages under /tools/, rendered through hubs.render():
  /tools/                       Homeowner Tools hub
  /tools/guess-the-repair/      price-guess game priced from this site's own
                                cost guides (Good price at default rates,
                                computed by running calcs/costs.py compute
                                functions - see BUILD-NOTES.md)
  /tools/home-health-score/     16-item plumbing maintenance checklist,
                                weights sum to 100, N/A answers renormalized
  /tools/diy-or-call-a-pro/     20-scenario verdict game, safety-first rules
  /tools/water-heater-clock/    age vs published life range (DOE Energy
                                Saver), ranges and editorial bands only -
                                never a failure probability or a date

Everything runs in the visitor's browser; GA events are count-only
(gtag('event', name) with no values). JS is ES5 throughout.
"""
import json

STYLE = """
<style>
.htool .big{font-size:1.5rem;font-weight:800;color:var(--navy)}
.htool .price{font-size:1.7rem;font-weight:800;color:var(--copper-d)}
.htool .muted{color:var(--muted);font-size:.92rem}
.htool .badge{display:inline-block;border-radius:6px;padding:4px 12px;font-weight:700;color:#fff}
.htool .b-diy{background:var(--good)} .htool .b-caution{background:var(--warn)} .htool .b-pro{background:var(--bad)}
.htool .hh-item{border:1px solid var(--line);border-radius:8px;padding:10px 12px;margin:10px 0;background:#fff}
.htool .hh-item label{font-weight:600;display:block;margin-bottom:4px}
.htool .hh-item select{width:100%;max-width:340px;padding:8px;font-size:1rem;border:1px solid #b9c7d2;border-radius:6px}
.htool .chk{display:block;margin:6px 0;font-weight:400}
.htool table.board{width:100%;border-collapse:collapse}
.htool table.board td{padding:5px 8px;border-bottom:1px solid var(--line)}
@media print{.htool .noprint{display:none}}
</style>
"""

TRACK = ("<script>function track(n){try{gtag('event',n);}catch(e){}}"
         "function money(n){var s=(Math.round(n*100)/100).toFixed(2);"
         "var parts=s.split('.');parts[0]=parts[0].replace(/\\B(?=(\\d{3})+(?!\\d))/g,',');"
         "return '$'+parts.join('.');}"
         "function todayIso(){var d=new Date();function z(x){return (x<10?'0':'')+x;}"
         "return d.getFullYear()+'-'+z(d.getMonth()+1)+'-'+z(d.getDate());}</script>")


def _chrome(h, path, body, title, meta):
    prefix = h["rel_prefix"](path)
    return (h["head"](title, meta, path, "") + "<body>" + h["header_at"](prefix) +
            '<main><div class="wrap">' + body + "</div></main>" +
            h["footer_at"](prefix) + "</body></html>")


def _sources(items):
    out = ['<section><h2>Sources</h2><ul>']
    for s in items:
        out.append("<li>%s</li>" % s)
    out.append("</ul>"
               '<p class="stamp">Every result on this page is an estimate for planning. '
               "Your local code edition and amendments govern any real installation, and "
               "licensed work should be done or checked by a licensed plumber.</p></section>")
    return "".join(out)


# ---------------------------------------------------------------- hub
def _hub(h):
    path = "tools/"
    prefix = h["rel_prefix"](path)
    tools = [
        ("guess-the-repair/", "Guess the Repair",
         "The price-guess game. Five plumbing jobs a week, priced from this site's own cost "
         "guides — guess the Good price, then see how close you came and why."),
        ("home-health-score/", "Home Health Score",
         "A 16-point plumbing check-up for your house. Answer what is up to date and what is "
         "overdue and get a 0–100 score with your top three fixes."),
        ("diy-or-call-a-pro/", "DIY or Call a Pro?",
         "Twenty real plumbing scenarios. Call each one — do it yourself or call a pro — then "
         "see the verdict and the safety reasoning behind it."),
        ("water-heater-clock/", "Your Water Heater's Clock",
         "How old is your water heater, and where does that put it in its published service "
         "life? Ranges and planning bands from the U.S. Department of Energy — no fake "
         "failure dates."),
    ]
    body = ["<h1>Homeowner Tools</h1>",
            '<p class="lede">Four free tools built for the person who owns the pipes, not '
            "just the person who wrenches them. A price game, a whole-house plumbing "
            "check-up, a safety-first judgment game, and a water heater age checker — each "
            "one built on the same published sources and the same cost-guide math as the "
            "rest of this site.</p>",
            "<p>Most plumbing sites aimed at homeowners do one of two things: they quote a "
            "national average price with no math behind it, or they turn every question into "
            "a sales call. These tools take the other route. The prices in Guess the Repair "
            "are not averages and they are not invented for the game — each one is the Good "
            "price from this site's own <a href=\"%scosts/\">job cost guides</a>, computed "
            "from the Plumb Pro flat-rate catalog at the guides' default rates ($125 an hour "
            "labor, 35 percent material markup, $89 trip fee), and every reveal links to the "
            "guide so you can change the rates to your market and watch the price rebuild. "
            "The water heater life ranges come from the U.S. Department of Energy's Energy "
            "Saver guidance, quoted as ranges because that is how the source states them. "
            "Where a tool uses judgment instead of a table — the health score's weights, "
            "the risk bands, the DIY verdicts — the page prints the rules it used and "
            "labels them as this site's editorial rules, so you can argue with them.</p>"
            % prefix,
            "<p>Who are they for? Anyone who has ever stood in a mechanical room wondering "
            "whether the water heater is living on borrowed time, anyone who has been handed "
            "a quote and wanted a fair way to sanity-check it before signing, and anyone "
            "deciding whether this weekend's project is a satisfying hour with a wrench or a "
            "job that genuinely belongs to a licensed plumber. That last line matters: the "
            "DIY game is deliberately safety-first. Gas lines, the main sewer, slab leaks, "
            "water heater installation and backflow work are always Call a Pro here, and "
            "the page says why in plain terms — those are the jobs where a mistake is not a "
            "leak you mop up but a hazard you cannot see.</p>",
            "<p>Everything on these four pages runs entirely in your browser. Nothing you "
            "type — a guess, a checklist answer, a heater's age — is sent anywhere or "
            "stored on a server. Scores and streaks are kept in your own browser's local "
            "storage, on this device only, and the pages say so where it happens. There is "
            "no sign-up, no email gate, and no leaderboard of strangers: the only board is "
            "your own, in your own browser.</p>",
            '<div class="cards">']
    for slug, name, blurb in tools:
        body.append('<div class="tcard"><h3><a href="%s">%s</a></h3><p>%s</p></div>'
                    % (slug, name, blurb))
    body.append("</div>")
    body.append("<p>If you are pricing real work rather than playing, start with the "
                "<a href=\"%scosts/\">job cost guides</a> and the "
                "<a href=\"%scalculators/\">calculators</a> — the tools above are the "
                "front door, those are the workshop. And if you maintain your own home, "
                "the free <a href=\"%sfield-reference/\">field reference sheet</a> is the "
                "one-page companion to the Home Health Score checklist.</p>"
                % (prefix, prefix, prefix))
    return path, _chrome(h, path, "".join(body), "Homeowner Tools",
                         "Four free homeowner plumbing tools: Guess the Repair price game, the Home Health Score checklist, DIY or Call a Pro?, and Your Water Heater's Clock — all running in your browser."), "0.8"


# ---------------------------------------------------------------- 20: Guess the Repair
GR_DECK = [
    {"n": "Water heater replacement", "s": "A 40-gallon gas tank water heater is swapped like-for-like, the old unit drained and removed from its setting.", "p": 1579.50, "u": "water-heater-replacement-cost"},
    {"n": "Tankless water heater installation", "s": "An indoor condensing tankless unit is installed as the primary job, isolation valves included for future descaling.", "p": 3129.00, "u": "tankless-installation-cost"},
    {"n": "Whole-house repipe", "s": "A one-bathroom house gets a full PEX supply repipe from the main shutoff to every fixture, no hose bibbs added.", "p": 2986.50, "u": "whole-house-repipe-cost"},
    {"n": "Drain cleaning", "s": "A kitchen sink line is cleared with an auger in one pass and water runs freely afterward.", "p": 234.25, "u": "drain-cleaning-cost"},
    {"n": "Hydro jetting", "s": "A residential main line is hydro jetted to scour grease and sludge off the pipe wall.", "p": 516.25, "u": "hydro-jetting-cost"},
    {"n": "Leak detection", "s": "Electronic detection equipment pinpoints a slab leak before anyone opens the floor.", "p": 501.00, "u": "leak-detection-cost"},
    {"n": "Toilet installation", "s": "A standard toilet is replaced — new wax ring, new supply line, set and tested.", "p": 582.00, "u": "toilet-installation-cost"},
    {"n": "Faucet installation", "s": "A kitchen single-handle faucet is installed on an existing sink with working shutoffs.", "p": 492.50, "u": "faucet-installation-cost"},
    {"n": "Garbage disposal installation", "s": "A 1/2 HP garbage disposal is replaced with a like unit under the same sink.", "p": 465.50, "u": "garbage-disposal-installation-cost"},
    {"n": "Sump pump installation", "s": "A 1/2 HP sump pump is replaced in an existing pit and tested through a full cycle.", "p": 663.00, "u": "sump-pump-installation-cost"},
    {"n": "Water softener installation", "s": "A whole-house water softener is installed at the main, drain and brine lines included.", "p": 1601.50, "u": "water-softener-installation-cost"},
    {"n": "Service call", "s": "An emergency call isolates an active leak and leaves the house safe and dry.", "p": 247.75, "u": "service-call-cost"},
]

GR_JS = """
<script>
"use strict";
var GR_DECK = __DECK__;
var GR_PREFIX = "__PREFIX__";
/* === GR ENGINE START === */
function grScore(guess, actual){var err=Math.abs(guess-actual)/actual*100;var pts=100-Math.round(err);if(pts<0)pts=0;return{err:err,points:pts};}
function grIsoWeek(iso){var p=String(iso).split("-");var d=new Date(Date.UTC(+p[0],+p[1]-1,+p[2]));var day=(d.getUTCDay()+6)%7;d.setUTCDate(d.getUTCDate()-day+3);var ft=new Date(Date.UTC(d.getUTCFullYear(),0,4));var fd=(ft.getUTCDay()+6)%7;ft.setUTCDate(ft.getUTCDate()-fd+3);return 1+Math.round((d-ft)/(7*86400000));}
function grWeeklyIndices(iso,count,len){var y=+String(iso).split("-")[0];var seed=y*53+grIsoWeek(iso);var start=(seed*count)%len;if(start<0)start+=len;var out=[],i;for(i=0;i<count;i++)out.push((start+i)%len);return out;}
/* === GR ENGINE END === */
var grOrder=[],grPos=0,grTotal=0,grMode="weekly",grFired=false;
function grBoard(){try{return JSON.parse(localStorage.getItem("pphq_guess_board_v1")||"[]");}catch(e){return[];}}
function grSaveBoard(score,max){var b=grBoard();b.push({score:score,max:max,date:todayIso()});b.sort(function(a,c){return c.score-a.score;});b=b.slice(0,5);try{localStorage.setItem("pphq_guess_board_v1",JSON.stringify(b));}catch(e){}grShowBoard();}
function grShowBoard(){var b=grBoard(),el=document.getElementById("grBoard");if(!b.length){el.innerHTML="<p class='muted'>No finished rounds yet in this browser. Finish a round and your top five scores live here.</p>";return;}var s="<table class='board'>";for(var i=0;i<b.length;i++){s+="<tr><td>"+(i+1)+".</td><td><b>"+b[i].score+" / "+b[i].max+"</b></td><td>"+b[i].date+"</td></tr>";}el.innerHTML=s+"</table>";}
function grStart(mode){grMode=mode;grPos=0;grTotal=0;grFired=false;if(mode==="weekly")grOrder=grWeeklyIndices(todayIso(),5,GR_DECK.length);else{grOrder=[];for(var i=0;i<GR_DECK.length;i++)grOrder.push(i);}document.getElementById("grEnd").style.display="none";grShowCard();}
function grShowCard(){var job=GR_DECK[grOrder[grPos]];document.getElementById("grCard").style.display="block";document.getElementById("grProgress").textContent=(grMode==="weekly"?"This week's round":"Free play")+" \\u00b7 Job "+(grPos+1)+" of "+grOrder.length;document.getElementById("grName").textContent=job.n;document.getElementById("grScenario").textContent=job.s;document.getElementById("grGuess").value="";document.getElementById("grReveal").style.display="none";document.getElementById("grGuessRow").style.display="block";document.getElementById("grStatus").textContent="Round score so far: "+grTotal+" points.";}
function grReveal(){var job=GR_DECK[grOrder[grPos]];var g=parseFloat(document.getElementById("grGuess").value);if(!(g>0)){document.getElementById("grStatus").textContent="Enter a dollar guess first — any number, that is the game.";return;}var r=grScore(g,job.p);grTotal+=r.points;var rv=document.getElementById("grReveal");rv.innerHTML="<p style='margin-top:0'>The Good price on this site's cost guide: <span class='price'>"+money(job.p)+"</span></p><table class='out'><tr><td>Your guess</td><td class='val'>"+money(g)+"</td></tr><tr><td>Off by</td><td class='val'>"+r.err.toFixed(1)+"%</td></tr><tr><td>Points</td><td class='val'>"+r.points+" / 100</td></tr></table><p style='margin:6px 0'>That price is the guide's Good tier at the default rates — $125/hr labor, 35% material markup, $89 trip fee. Change the rates on the guide and the price rebuilds for your market: <a href='"+GR_PREFIX+"costs/"+job.u+"/'>see the full "+job.n.toLowerCase()+" cost guide</a>.</p><button type='button' class='btn' id='grNextBtn'>"+(grPos+1>=grOrder.length?"See my score":"Next job")+"</button>";rv.style.display="block";document.getElementById("grGuessRow").style.display="none";document.getElementById("grStatus").textContent="Round score so far: "+grTotal+" points.";document.getElementById("grNextBtn").addEventListener("click",function(){grPos++;if(grPos>=grOrder.length)grFinish();else grShowCard();});}
function grFinish(){document.getElementById("grCard").style.display="none";var max=grOrder.length*100;var end=document.getElementById("grEnd");var line=grTotal>=max*0.8?"You price work like you have written quotes for a living.":(grTotal>=max*0.5?"Solid instincts — the guides will sharpen the rest.":"Plumbing prices surprise almost everyone. That is exactly what the cost guides are for.");end.innerHTML="<p class='big' style='margin-top:0'>You scored "+grTotal+" of "+max+".</p><p>"+line+"</p><div class='btnrow'><button type='button' class='btn' id='grCardBtn'>Make my share card</button> <button type='button' class='btn secondary' id='grAgainBtn'>Play again</button></div>";end.style.display="block";document.getElementById("grStatus").textContent=(grMode==="weekly"?"This week's round complete — a new five lands Monday.":"Free play complete.");if(!grFired){grFired=true;track("guess_repair_completed");}grSaveBoard(grTotal,max);document.getElementById("grCardBtn").addEventListener("click",function(){grCard(grTotal,max);});document.getElementById("grAgainBtn").addEventListener("click",function(){grStart(grMode);});}
function grCard(score,max){var cv=document.createElement("canvas");cv.width=1000;cv.height=1500;var c=cv.getContext("2d");c.fillStyle="#eef3f7";c.fillRect(0,0,1000,1500);c.fillStyle="#0b2e4f";c.fillRect(0,0,1000,300);c.fillStyle="#ffffff";c.font="bold 62px Verdana";c.fillText("PLUMB PRO HQ",60,130);c.font="34px Verdana";c.fillText("plumbprohq.com",60,200);c.fillStyle="#9c4715";c.font="bold 110px Verdana";c.fillText(score+" / "+max,60,560);c.fillStyle="#1c2733";c.font="bold 50px Verdana";c.fillText("in Guess the Repair",60,650);c.font="38px Verdana";c.fillText("Prices from real cost guides,",60,760);c.fillText("not guesses about guesses.",60,815);c.font="34px Verdana";c.fillStyle="#5a6a78";c.fillText(todayIso(),60,1330);var a=document.createElement("a");a.download="plumb-pro-guess-the-repair.png";a.href=cv.toDataURL("image/png");a.click();}
document.getElementById("grWeeklyBtn").addEventListener("click",function(){grStart("weekly");});
document.getElementById("grFreeBtn").addEventListener("click",function(){grStart("free");});
document.getElementById("grRevealBtn").addEventListener("click",grReveal);
grShowBoard();
</script>
"""


def _guess(h):
    path = "tools/guess-the-repair/"
    prefix = h["rel_prefix"](path)
    deck = json.dumps(GR_DECK)
    js = GR_JS.replace("__DECK__", deck).replace("__PREFIX__", prefix)
    body = ["<h1>Guess the Repair</h1>",
            '<p class="lede">A price-guess game with honest prices. Every job below is priced '
            "from this site's own cost guides — the Good tier, computed from the Plumb Pro "
            "flat-rate catalog at the guides' default rates. Guess the price, then see how "
            "close you came.</p>",
            '<div class="htool">',
            '<section class="card tool"><h2>Play</h2>'
            "<p><strong>The scoring rule, printed:</strong> points = 100 − your percentage "
            "error, rounded, with a floor of zero. Guess within 10 percent of the Good price "
            "and you bank at least 90 points; miss by double and the card scores zero. This "
            "week's round is five jobs, seeded by the calendar week — the same five for "
            "every visitor this week. Free play deals all twelve.</p>"
            '<div class="btnrow noprint"><button type="button" class="btn" id="grWeeklyBtn">Play this week\'s round (5 jobs)</button>'
            '<button type="button" class="btn secondary" id="grFreeBtn">Free play (all 12 jobs)</button></div>'
            '<p class="muted" id="grStatus">Pick a mode to start. Guesses live on this page only — nothing is uploaded.</p>'
            '<div id="grCard" style="display:none"><p class="muted" id="grProgress"></p>'
            '<p class="big" id="grName" style="margin:2px 0"></p><p id="grScenario" style="margin:2px 0"></p>'
            '<div id="grGuessRow"><div class="field"><label for="grGuess">Your guess for the Good price <span class="unit">($)</span></label>'
            '<input type="number" id="grGuess" min="1" step="1"></div>'
            '<button type="button" class="btn" id="grRevealBtn">Reveal the price</button></div>'
            '<div class="results" id="grReveal" style="display:none"></div></div>'
            '<div class="results" id="grEnd" style="display:none"></div></section>',
            '<section class="card"><h2>Your leaderboard — this browser only</h2>'
            '<p class="muted">A static site has no accounts and no server to rank strangers '
            "against, so the board is personal: your own top five finished rounds, stored "
            "in this browser on this device. Clear your browser data and it clears too.</p>"
            '<div id="grBoard"></div></section>',
            "<section><h2>Where the prices come from</h2>"
            "<p>Each card's price was produced by running the matching cost guide's own "
            "calculator at its default settings: $125 an hour labor, 35 percent material "
            "markup, $89 trip fee, and the guide's first — most standard — scope of work. "
            "The labor hours and material dollars behind those prices are the Plumb Pro "
            "catalog's starter values, printed in full on every guide, and the guides "
            "cross-check against Angi's published 2026 national data (average plumbing "
            "repair $341 across 94,386 projects). Nothing was invented for the game: if a "
            "price here ever disagreed with its guide, the guide would win and the card "
            "would be wrong — the build tests exactly that, card by card, before the site "
            "ships.</p>"
            "<p>That matters because plumbing prices are genuinely hard to guess. The work "
            "mixes a licensed tradesperson's time, materials with real markup economics, and "
            "a trip fee that spreads very differently over a $234 drain clearing than over "
            "a $3,129 tankless install. Most homeowners anchor on the last bill they paid or "
            "on a neighbour's story from another state and another decade. Playing a few "
            "rounds against prices with their math showing recalibrates that anchor better "
            "than any single average could — and when a real quote lands, the linked guide "
            "lets you rebuild its price at your market's rates and compare line by line.</p>"
            "<h2>How to use this before a real job</h2>"
            "<p>Play the weekly round, then open the guides for the two jobs you missed by "
            "the most. On each guide, change the labor rate to what shops actually charge "
            "where you live — Angi's published range runs $45 to $200 an hour by licence "
            "level and region — and watch which part of the price moves: labor-heavy jobs "
            "like repipes swing hard with the rate, while material-heavy jobs like a "
            "tankless install barely notice it. That is the real lesson of the game. A fair "
            "quote is not a number that matches a website; it is a number whose parts you "
            "can see. Every result on this page is an estimate for planning, not a quote "
            "for your house.</p></section>",
            _sources(["Plumb Pro HQ job cost guides (this site): the Good price of each guide at its default rates — $125/hr labor, 35% material markup, $89 trip fee — computed from the Plumb Pro flat-rate catalog starter values printed on each guide.",
                      "Angi 2026 national plumbing data (public cross-check): average plumbing repair $341 across 94,386 projects; plumber hourly rates $45–$200 by licence level."]),
            "</div>", TRACK, js]
    return path, _chrome(h, path, "".join(body), "Guess the Repair — the Plumbing Price Game",
                         "Guess the Good price of real plumbing jobs — water heaters, repipes, drain cleaning and more — priced live from Plumb Pro HQ's own cost guides, with the scoring rule printed."), "0.8"


# ---------------------------------------------------------------- 21: Home Health Score
HH_ITEMS = [
    {"c": "Water heating", "t": "Water heater flushed in the last year", "w": 8, "fix": "Flush the water heater: a hose, a drain valve and an hour clears the sediment that shortens tank life."},
    {"c": "Water heating", "t": "Anode rod checked in the last 3–5 years", "w": 7, "fix": "Have the anode rod inspected; a spent rod means the tank itself is corroding instead."},
    {"c": "Water heating", "t": "T&P relief valve tested this year", "w": 6, "fix": "Lift the T&P test lever briefly (bucket under the discharge pipe) — a valve that will not reseat needs replacing."},
    {"c": "Water heating", "t": "Expansion tank checked (firm tap tone, correct precharge)", "w": 5, "fix": "Check the expansion tank: a waterlogged tank lets pressure spikes hammer every fixture in the house."},
    {"c": "Supply", "t": "Main shutoff valve located, labelled and exercised", "w": 8, "fix": "Find the main shutoff, label it, and turn it once a year so it moves on the day you actually need it."},
    {"c": "Supply", "t": "Washing-machine hoses inspected — braided, no bulges, under 5 years old", "w": 7, "fix": "Replace rubber washer hoses with braided steel; a burst washer hose is one of the most expensive leaks in a house."},
    {"c": "Supply", "t": "Under-sink supply lines and shutoffs checked for corrosion and drips", "w": 5, "fix": "Run a dry hand over every under-sink connection; green crust or a damp cabinet floor means a slow leak is already there."},
    {"c": "Supply", "t": "Water pressure checked and inside the 20–80 psi fixture range", "w": 5, "fix": "Screw a gauge on a hose bibb: pressure persistently over 80 psi calls for a pressure-reducing valve, not patience."},
    {"c": "Supply", "t": "Whole-house leak check done in the last year (meter test or pressure check)", "w": 8, "fix": "Do the meter test: no water running for two hours, then check whether the meter's leak dial moved."},
    {"c": "Drains & sewer", "t": "All drains run freely — no slow, gurgling or smelly drains", "w": 7, "fix": "A slow drain that keeps coming back is a symptom, not a cleaning schedule — it earns a camera look, not another bottle of opener."},
    {"c": "Drains & sewer", "t": "Sewer cleanout located and accessible", "w": 5, "fix": "Locate the cleanout and keep it reachable; the cheapest main-line visit starts with a cleanout the tech can actually open."},
    {"c": "Drains & sewer", "t": "Sump pump tested this season (float cycles, pit clears)", "w": 7, "fix": "Pour a bucket of water into the pit: the float should start the pump and the pit should empty without strain."},
    {"c": "Drains & sewer", "t": "Septic tank pumped on schedule (if the house is on septic)", "w": 6, "fix": "Check the pumping record against your tank size and household — most systems need pumping every 3–5 years."},
    {"c": "Fixtures", "t": "Toilet flappers pass the dye test — no silent tank leaks", "w": 6, "fix": "Food colouring in the tank, wait 20 minutes: colour in the bowl means the flapper is leaking around the clock."},
    {"c": "Fixtures", "t": "No running toilets, dripping faucets or damp fixture bases", "w": 5, "fix": "Fix the drips you can hear: a running toilet can waste more water in a week than the family drinks in a month."},
    {"c": "Seasonal", "t": "Outdoor faucets winterized — hoses off, interiors drained or freeze-proof", "w": 5, "fix": "Disconnect hoses before the first hard freeze and close interior shutoffs to hose bibbs where they exist."},
]

HH_JS = """
<script>
"use strict";
var HH_ITEMS = __ITEMS__;
var HH_PREFIX = "__PREFIX__";
/* === HH ENGINE START === */
function hhBand(score){if(score>=85)return "Well kept";if(score>=65)return "Mostly sound";if(score>=45)return "Falling behind";return "At risk";}
function hhScore(answers){var earned=0,applicable=0,i;var rows=[];for(i=0;i<HH_ITEMS.length;i++){var a=answers[i];if(a==="na")continue;var w=HH_ITEMS[i].w;applicable+=w;var got=a==="up"?w:(a==="unsure"?w/2:0);earned+=got;rows.push({idx:i,got:got,w:w});}var score=applicable>0?Math.round(100*earned/applicable):0;rows.sort(function(x,y){if(x.got!==y.got)return x.got-y.got;return y.w-x.w;});var pri=[];for(i=0;i<rows.length&&pri.length<3;i++){if(rows[i].got<rows[i].w)pri.push(rows[i].idx);}return{score:score,earned:earned,applicable:applicable,priorities:pri,band:hhBand(score)};}
/* === HH ENGINE END === */
function hhAnswers(){var out=[],i;for(i=0;i<HH_ITEMS.length;i++){var el=document.getElementById("hh_"+i);out.push(el?el.value:"up");}return out;}
function hhRender(){var wrap=document.getElementById("hhList");var s="",cat="";for(var i=0;i<HH_ITEMS.length;i++){var it=HH_ITEMS[i];if(it.c!==cat){cat=it.c;s+="<h3>"+cat+"</h3>";}s+="<div class='hh-item'><label for='hh_"+i+"'>"+it.t+" <span class='muted'>("+it.w+" points)</span></label><select id='hh_"+i+"'><option value='up'>Up to date</option><option value='over'>Overdue or never</option><option value='unsure'>Not sure</option><option value='na'>Doesn't apply</option></select></div>";}wrap.innerHTML=s;}
function hhRun(){var ans=hhAnswers();var r=hhScore(ans);var el=document.getElementById("hhResult");var s="<p style='margin-top:0'>Your Home Health Score: <span class='price'>"+r.score+" / 100</span> — <b>"+r.band+"</b></p><p class='muted'>Scored on "+r.applicable+" applicable points (Doesn't-apply items excluded, score renormalized to 100). These bands are this site's editorial bands, not a code or an inspection grade.</p>";if(r.priorities.length){s+="<h3 style='margin-top:0'>Your top "+r.priorities.length+" priority fixes</h3><ol>";for(var i=0;i<r.priorities.length;i++){var it=HH_ITEMS[r.priorities[i]];s+="<li><b>"+it.t+"</b> — "+it.fix+"</li>";}s+="</ol>";}else{s+="<p>Nothing scored below full marks. Keep the rhythm — most of this list is annual.</p>";}el.innerHTML=s;el.style.display="block";try{localStorage.setItem("pphq_health_v1",JSON.stringify({answers:ans,score:r.score,date:todayIso()}));}catch(e){}track("home_health_scored");}
function hhIcs(){var d=new Date();d.setMonth(d.getMonth()+6);function z(x){return (x<10?"0":"")+x;}var dt=""+d.getFullYear()+z(d.getMonth()+1)+z(d.getDate());var ics="BEGIN:VCALENDAR\\r\\nVERSION:2.0\\r\\nPRODID:-//Plumb Pro HQ//Home Health//EN\\r\\nBEGIN:VEVENT\\r\\nUID:pphq-health-"+dt+"@plumbprohq.com\\r\\nDTSTART;VALUE=DATE:"+dt+"\\r\\nSUMMARY:Re-check your home plumbing health score - Plumb Pro HQ\\r\\nDESCRIPTION:Re-run the Home Health Score at https://plumbprohq.com/tools/home-health-score/ and flush the water heater if it is due.\\r\\nEND:VEVENT\\r\\nEND:VCALENDAR";var blob=new Blob([ics],{type:"text/calendar"});var a=document.createElement("a");a.href=URL.createObjectURL(blob);a.download="plumb-pro-health-recheck.ics";a.click();}
hhRender();
(function(){try{var saved=JSON.parse(localStorage.getItem("pphq_health_v1")||"null");if(saved&&saved.answers){for(var i=0;i<HH_ITEMS.length;i++){var el=document.getElementById("hh_"+i);if(el&&saved.answers[i])el.value=saved.answers[i];}document.getElementById("hhLast").textContent="Last scored in this browser: "+saved.score+" / 100 on "+saved.date+". Your answers are filled in below — update what has changed and score again.";}}catch(e){}})();
document.getElementById("hhScoreBtn").addEventListener("click",hhRun);
document.getElementById("hhIcsBtn").addEventListener("click",hhIcs);
document.getElementById("hhPrintBtn").addEventListener("click",function(){window.print();});
</script>
"""


def _health(h):
    path = "tools/home-health-score/"
    prefix = h["rel_prefix"](path)
    js = HH_JS.replace("__ITEMS__", json.dumps(HH_ITEMS)).replace("__PREFIX__", prefix)
    body = ["<h1>Home Health Score</h1>",
            '<p class="lede">Sixteen plumbing maintenance items, weighted to 100 points. '
            "Answer honestly — up to date, overdue, not sure, or doesn't apply — and get a "
            "score, a plain-English band, and the three fixes that would move your house "
            "most.</p>",
            '<div class="htool">',
            '<section class="card tool"><h2>The checklist</h2>'
            '<p class="muted" id="hhLast"></p><div id="hhList"></div>'
            '<div class="btnrow noprint"><button type="button" class="btn" id="hhScoreBtn">Score my house</button>'
            '<button type="button" class="btn secondary" id="hhPrintBtn">Print the checklist</button></div>'
            '<div class="results" id="hhResult" style="display:none"></div>'
            "<h3>Stay on schedule — without giving us your email</h3>"
            "<p>This site will not email you reminders, and this page does not ask for an "
            "address. Instead, put the re-check on your own calendar: the button below "
            "builds a calendar file (.ics) for six months from today, generated in your "
            "browser, that any calendar app can import. Pair it with the free "
            "<a href=\"%sfield-reference/\">field reference sheet</a>, which carries the "
            "same maintenance rhythm on one printable page.</p>"
            '<div class="btnrow noprint"><button type="button" class="btn secondary" id="hhIcsBtn">Download a calendar reminder (.ics)</button></div>'
            "</section>" % prefix,
            "<section><h2>How the scoring works — the whole method</h2>"
            "<p>Each item carries a weight, and the sixteen weights sum to exactly 100. "
            "<strong>Up to date</strong> earns the item's full weight. <strong>Not sure</strong> "
            "earns half — not knowing whether your anode rod has ever been checked is itself "
            "half the problem. <strong>Overdue or never</strong> earns zero. <strong>Doesn't "
            "apply</strong> removes the item entirely and the score is renormalized: your "
            "earned points are divided by the weight of the items that do apply to your "
            "house, then scaled to 100. A house with no basement, no septic and no sump pump "
            "is scored only on what it actually has, which is the only fair way to score "
            "houses that differ this much.</p>"
            "<p>The weights are this site's editorial judgment about consequence, and they "
            "are printed next to every item so you can disagree with them. The heavy items "
            "share a trait: they are cheap to keep up and expensive to neglect. A main "
            "shutoff that will not turn (8 points) turns a burst hose into a flooded floor. "
            "Washer hoses (7) and the whole-house leak check (8) guard against the leaks "
            "that do the most damage precisely because nobody is watching when they start. "
            "The water heater cluster — flush (8), anode rod (7), T&amp;P test (6), "
            "expansion tank (5) — guards the single most expensive appliance in the "
            "mechanical room, and every one of those tasks is an hour or less. The bands "
            "are editorial too: 85 and up is Well kept, 65–84 Mostly sound, 45–64 Falling "
            "behind, and under 45 At risk. They are not a code grade and not a home "
            "inspection — they are a triage tool, and the priority list matters more than "
            "the number: it sorts your weakest applicable items first, biggest weight "
            "breaking ties, and gives you the three that buy the most house-health per "
            "hour of effort.</p>"
            "<h2>What a good rhythm looks like</h2>"
            "<p>Almost everything on this list is annual or slower. Flush the water heater "
            "and test its T&amp;P valve once a year; check the anode rod every three to "
            "five; exercise the main shutoff and test the sump pump with the seasons; walk "
            "the under-sink cabinets with a dry hand twice a year; run the dye test when a "
            "toilet starts cycling on its own. None of it needs a service contract, and "
            "most of it needs no tools beyond a bucket, a hose and a food-colouring bottle. "
            "Your answers and score are saved in this browser only, so a return visit "
            "shows your last score and date — nothing you answer here is sent anywhere.</p>"
            "</section>",
            _sources(["Plumb Pro HQ field reference sheet (this site): water heater maintenance rhythm — flush yearly, anode rod check every 3–5 years, T&P valve test yearly — and the 20–80 psi fixture pressure range.",
                      "U.S. Department of Energy, Energy Saver: storage water heater maintenance and service-life guidance.",
                      "Checklist weights and score bands are Plumb Pro HQ editorial values, printed on the page with the scoring method."]),
            "</div>", TRACK, js]
    return path, _chrome(h, path, "".join(body), "Home Health Score — a Plumbing Check-Up for Your House",
                         "Score your home's plumbing maintenance 0–100 across 16 weighted items — water heater, supply lines, drains, fixtures, septic and seasonal prep — with your top 3 priority fixes."), "0.8"


# ---------------------------------------------------------------- 22: DIY or Call a Pro?
DP_DECK = [
    {"s": "A toilet is clogged and the plunger is already in your hand.", "v": "diy", "why": "Plunging is the first and safest move for a simple clog — steady strokes, no chemicals, nothing to damage. If two toilets back up together, stop: that pattern points past the fixture."},
    {"s": "A toilet refills on its own every hour or so, and the flapper looks worn and curled.", "v": "diy", "why": "A flapper swap is two clips and a chain adjustment, no tools and no shutoff drama beyond the fixture valve. It is the classic first plumbing repair for a reason."},
    {"s": "Your showerhead is tired, sprays sideways and dribbles at the threads.", "v": "diy", "why": "Showerheads thread on by hand with fresh tape. Worst realistic outcome is a drip you can see and redo — nothing hidden, nothing hazardous."},
    {"s": "A bathroom faucet has slowed to a trickle and the aerator unscrews gritty and clogged.", "v": "diy", "why": "Cleaning an aerator is a rinse and a toothbrush. It is also the right first check before blaming pressure or pipes."},
    {"s": "The caulk line around the tub is cracked, lifting and black at the edges.", "v": "diy", "why": "Re-caulking is patience work, not plumbing risk: strip the old bead fully, let the joint dry, and run a clean new one. Surface water protection, no pipes opened."},
    {"s": "A toilet rocks slightly when you sit, and the base bolts feel loose.", "v": "diy", "why": "Snugging the flange bolts — gently, evenly, a quarter-turn past snug — is fine. What is NOT a DIY tweak is re-setting the toilet on a new wax ring; if it still rocks, leaks at the base or smells, that bigger job earns a pro."},
    {"s": "A bathroom sink drains slowly and the pop-up stopper lifts out matted with hair.", "v": "diy", "why": "Cleaning the stopper and, if needed, the trap with a bucket underneath is beginner-safe: hand-tight fittings, visible parts, no pressure. Keep chemical openers out of it."},
    {"s": "A garbage disposal hums but will not spin, and the power is off at the switch.", "v": "diy", "why": "With power off, the hex wrench in the bottom socket and the reset button are the manufacturer-designed fix for a jam. Hands never go in the chamber — ever. If it trips again immediately, the unit is telling you it is done."},
    {"s": "A dead garbage disposal is being replaced with the identical model, and the old one is hard-wired, not plugged in.", "v": "caution", "why": "The plumbing half is a like-for-like swap. The caution is electrical: a hard-wired unit means breaker off, connections verified dead, and honest self-assessment — comfortable with that, it is a DIY with caution; anything less, the electrical half alone justifies a pro."},
    {"s": "A kitchen faucet is being swapped for the same footprint, and both under-sink shutoffs turn and hold.", "v": "caution", "why": "Doable for a careful homeowner — and the caution is real: supply connections must be leak-checked under pressure, and if a shutoff weeps or a supply line is corroded, the scope quietly becomes plumbing work. Budget the extra hour and check every joint dry-handed before you close up."},
    {"s": "A tub drains slowly, you own a hand auger, and no chemical opener has been poured in.", "v": "caution", "why": "A hand auger on a single fixture's branch is reasonable, worked gently — old traps and thin drain arms punish force. But if the toilet gurgles when the tub drains, the problem is downstream of anything your auger reaches, and continuing is how small bills become big ones."},
    {"s": "A 50-gallon gas water heater is being replaced with a new one.", "v": "pro", "why": "Call a pro — always. This job joins a gas line, a vent that must draft combustion gases out of the house, and a permit in most jurisdictions. A gas or venting mistake is invisible and can fill a home with carbon monoxide; that is not a learning-on-the-job risk."},
    {"s": "A new gas line is being run across the basement for a stove.", "v": "pro", "why": "Call a pro — always. Gas piping is sized from the NFPA 54 tables, pressure-tested, and permitted. The hazard is not a drip you can see; it is an invisible, explosive leak, which is why this category never has a DIY answer on this site."},
    {"s": "Water keeps surfacing through a floor seam, and the leak is somewhere under the slab.", "v": "pro", "why": "Call a pro — always. Slab work starts with electronic detection, then concrete, then the repair itself, often with rerouting as the smarter fix. Guessing wrong with a jackhammer is the most expensive way to find a pipe."},
    {"s": "Tree roots have collapsed a section of the main sewer line between the house and the street.", "v": "pro", "why": "Call a pro — always. The main sewer is excavation, bedding and slope work under permit, with sewage exposure throughout. There is no partial credit version of this job for a homeowner."},
    {"s": "A backflow preventer is being installed on the water service and needs its first certified test.", "v": "pro", "why": "Call a pro — always. Backflow devices protect the public water supply from contamination, most jurisdictions require a licensed installer and a certified tester, and the test results are filed — paperwork a homeowner legally cannot self-certify."},
    {"s": "Every supply pipe in a house is being replaced in a whole-house repipe.", "v": "pro", "why": "Call a pro. A repipe is permit-and-inspection work in every jurisdiction we know of, with pressure testing before walls close. It is also weeks of production knowledge compressed into days — the definition of licensed work."},
    {"s": "A sewage ejector pump in a basement pit has failed, and there is sewage standing in the pit.", "v": "pro", "why": "Call a pro. Raw sewage is a pathogen exposure, the pit can hold hazardous gases, and the replacement has to match the basin and check-valve setup. This is protective-equipment work, not a Saturday project."},
    {"s": "A pipe has burst inside a wall, and the ceiling below is stained and soft.", "v": "pro", "why": "Call a pro. Shut the water off yourself — that part is yours and it is urgent — but the repair now includes opening the wall, drying the structure, and documenting damage for insurance. A fitting you can reach is the small half of this job."},
    {"s": "The main shutoff valve at the meter is leaking and will not close fully.", "v": "pro", "why": "Call a pro. The meter-side valve sits on a live main and often needs the utility to shut the street side down; forcing a failing valve can turn a leak into an uncontrolled one with no way to stop it."},
]

DP_JS = """
<script>
"use strict";
var DP_DECK = __DECK__;
/* === DP ENGINE START === */
function dpCorrect(call, verdict){return call===verdict||(verdict==="caution"&&call==="diy");}
function dpDayNumber(iso){var p=String(iso).split("-");return Math.floor(Date.UTC(+p[0],+p[1]-1,+p[2])/86400000);}
function dpDailyIndices(iso,count,len){var start=(dpDayNumber(iso)*count)%len;if(start<0)start+=len;var out=[],i;for(i=0;i<count;i++)out.push((start+i)%len);return out;}
function dpGrade(calls){var correct=0,streak=0,best=0,i;for(i=0;i<calls.length;i++){if(dpCorrect(calls[i].call,DP_DECK[calls[i].idx].v)){correct++;streak++;if(streak>best)best=streak;}else streak=0;}return{answered:calls.length,correct:correct,streak:streak,best:best};}
/* === DP ENGINE END === */
var dpOrder=[],dpPos=0,dpCalls=[],dpMode="daily",dpFired=false;
function dpStart(mode){dpMode=mode;dpPos=0;dpCalls=[];dpFired=false;if(mode==="daily")dpOrder=dpDailyIndices(todayIso(),5,DP_DECK.length);else{dpOrder=[];for(var i=0;i<DP_DECK.length;i++)dpOrder.push(i);}document.getElementById("dpEnd").style.display="none";dpShowCard();}
function dpShowCard(){var sc=DP_DECK[dpOrder[dpPos]];document.getElementById("dpCard").style.display="block";document.getElementById("dpProgress").textContent=(dpMode==="daily"?"Today's round":"Free play")+" \\u00b7 Scenario "+(dpPos+1)+" of "+dpOrder.length;document.getElementById("dpScenario").textContent=sc.s;document.getElementById("dpReveal").style.display="none";document.getElementById("dpVoteBtns").style.display="block";var g=dpGrade(dpCalls);document.getElementById("dpStatus").textContent="Score so far: "+g.correct+" correct of "+g.answered+" answered \\u00b7 current streak "+g.streak+".";}
function dpVote(call){var idx=dpOrder[dpPos],sc=DP_DECK[idx];dpCalls.push({idx:idx,call:call});var right=dpCorrect(call,sc.v);var badge=sc.v==="pro"?"<span class='badge b-pro'>CALL A PRO</span>":(sc.v==="caution"?"<span class='badge b-caution'>DIY WITH CAUTION</span>":"<span class='badge b-diy'>DIY</span>");var rv=document.getElementById("dpReveal");rv.innerHTML="<p style='margin-top:0'>"+badge+" "+(right?"<b style='color:var(--good)'>You called it right.</b>":"<b style='color:var(--bad)'>Not this time.</b>")+"</p><p style='margin:6px 0'>"+sc.why+"</p><button type='button' class='btn' id='dpNextBtn'>"+(dpPos+1>=dpOrder.length?"See my score":"Next scenario")+"</button>";rv.style.display="block";document.getElementById("dpVoteBtns").style.display="none";var g=dpGrade(dpCalls);document.getElementById("dpStatus").textContent="Score so far: "+g.correct+" correct of "+g.answered+" answered \\u00b7 current streak "+g.streak+".";document.getElementById("dpNextBtn").addEventListener("click",function(){dpPos++;if(dpPos>=dpOrder.length)dpFinish();else dpShowCard();});}
function dpFinish(){document.getElementById("dpCard").style.display="none";var g=dpGrade(dpCalls),end=document.getElementById("dpEnd");var line=g.correct===g.answered?"Perfect judgment — including knowing where your lane ends.":(g.correct>=Math.ceil(g.answered*0.6)?"Sound judgment. The misses are the expensive teachers — reread those reveals.":"The pattern to steal: anything with gas, sewage, a slab or a permit is never a DIY story.");end.innerHTML="<p class='big' style='margin-top:0'>You scored "+g.correct+" of "+g.answered+".</p><p>Best streak: "+g.best+". "+line+"</p><div class='btnrow'><button type='button' class='btn' id='dpCardBtn'>Make my share card</button> <button type='button' class='btn secondary' id='dpAgainBtn'>Play again</button></div>";end.style.display="block";document.getElementById("dpStatus").textContent=(dpMode==="daily"?"Today's round complete.":"Free play complete.")+" A new five lands tomorrow.";if(!dpFired){dpFired=true;track("diy_verdict_completed");}document.getElementById("dpCardBtn").addEventListener("click",function(){dpCard(g);});document.getElementById("dpAgainBtn").addEventListener("click",function(){dpStart(dpMode);});}
function dpCard(g){var cv=document.createElement("canvas");cv.width=1000;cv.height=1500;var c=cv.getContext("2d");c.fillStyle="#eef3f7";c.fillRect(0,0,1000,1500);c.fillStyle="#0b2e4f";c.fillRect(0,0,1000,300);c.fillStyle="#ffffff";c.font="bold 62px Verdana";c.fillText("PLUMB PRO HQ",60,130);c.font="34px Verdana";c.fillText("plumbprohq.com",60,200);c.fillStyle="#9c4715";c.font="bold 110px Verdana";c.fillText(g.correct+" / "+g.answered,60,560);c.fillStyle="#1c2733";c.font="bold 50px Verdana";c.fillText("in DIY or Call a Pro?",60,650);c.font="38px Verdana";c.fillText("Best streak: "+g.best,60,760);c.fillText("Gas, sewer, slab: always a pro.",60,815);c.font="34px Verdana";c.fillStyle="#5a6a78";c.fillText(todayIso(),60,1330);var a=document.createElement("a");a.download="plumb-pro-diy-or-pro.png";a.href=cv.toDataURL("image/png");a.click();}
document.getElementById("dpDailyBtn").addEventListener("click",function(){dpStart("daily");});
document.getElementById("dpFreeBtn").addEventListener("click",function(){dpStart("free");});
document.getElementById("dpDiyBtn").addEventListener("click",function(){dpVote("diy");});
document.getElementById("dpProBtn").addEventListener("click",function(){dpVote("pro");});
</script>
"""


def _diy(h):
    path = "tools/diy-or-call-a-pro/"
    prefix = h["rel_prefix"](path)
    js = DP_JS.replace("__DECK__", json.dumps(DP_DECK))
    body = ["<h1>DIY or Call a Pro?</h1>",
            '<p class="lede">Twenty plumbing scenarios. For each one, make the call — do it '
            "yourself, or call a pro — then read the verdict and the reasoning. The game is "
            "scored, but the reveals are the point.</p>",
            '<div class="htool">',
            '<section class="card tool"><h2>Play</h2>'
            "<p><strong>The safety-first rules, printed:</strong> anything involving gas "
            "lines, the main sewer line, slab leaks, water heater installation or "
            "replacement, backflow preventers, or work your jurisdiction requires a permit "
            "or licence for is <strong>Call a Pro — always</strong>, no exceptions and no "
            "experience discount. A few scenarios land in between: DIY with caution, and a "
            "caution card counts as correct when you call it DIY, because the honest answer "
            "was 'yes, carefully.' Today's round is five scenarios, the same five for every "
            "visitor today; free play deals all twenty.</p>"
            '<div class="btnrow noprint"><button type="button" class="btn" id="dpDailyBtn">Play today\'s round (5 scenarios)</button>'
            '<button type="button" class="btn secondary" id="dpFreeBtn">Free play (all 20)</button></div>'
            '<p class="muted" id="dpStatus">Pick a mode to start. Your score lives on this page only — nothing is uploaded.</p>'
            '<div id="dpCard" style="display:none"><p class="muted" id="dpProgress"></p>'
            '<p class="big" id="dpScenario" style="margin:2px 0"></p>'
            '<div class="btnrow noprint" id="dpVoteBtns"><button type="button" class="btn" id="dpDiyBtn">DIY — I\'d do it</button>'
            '<button type="button" class="btn secondary" id="dpProBtn">Call a pro</button></div>'
            '<div class="results" id="dpReveal" style="display:none"></div></div>'
            '<div class="results" id="dpEnd" style="display:none"></div></section>',
            "<section><h2>Why the line sits where it sits</h2>"
            "<p>The genuine DIY wins share a shape: the parts are visible, the water can be "
            "shut off at the fixture, nothing is under pressure once it is, and the worst "
            "realistic failure is a drip you can see and redo. Plunging, flappers, "
            "showerheads, aerators, caulk — an hour, a few dollars, and a skill you keep. "
            "The caution cards break one of those comforts without breaking safety: a "
            "hard-wired disposal adds an electrical disconnect, a faucet swap can quietly "
            "become supply-line work, a hand auger can punish old pipe. They are winnable "
            "by a careful homeowner who reads the reveal and respects the condition in it.</p>"
            "<p>The pro cards break the rule that matters: a mistake is invisible, "
            "hazardous, or illegal. Gas work can leak what you cannot smell in time and "
            "vent carbon monoxide into a bedroom. Sewage carries pathogens and pit gases. "
            "A slab leak punishes guessing with a jackhammer. A backflow preventer protects "
            "the whole street's drinking water, which is why its testing is certified and "
            "filed. And permit work is not bureaucracy for its own sake — the inspection is "
            "the second set of eyes on the work nobody will see once the wall closes. Every "
            "pro reveal names which of those is at stake, because 'call a pro' without the "
            "reason is just an upsell, and this site does not do upsells.</p>"
            "<h2>The honest middle</h2>"
            "<p>Real judgment also includes the jobs you could do but should not start: the "
            "one that needs a part your store run cannot guess, the one under a house with "
            "one exit, the one that has to be finished tonight because the water is off. "
            "Calling a pro for a small job is not losing; the fee buys the diagnosis, the "
            "warranty and the truck full of parts. What this game trains is the only "
            "question that matters at the shelf and at the sink alike: if this goes wrong, "
            "what does wrong look like? If the answer is a wet towel, play on. If the answer "
            "is a hazard, a fine, or a flooded room — you already know the verdict.</p>"
            "</section>",
            _sources(["NFPA 54 (National Fuel Gas Code): gas piping sizing, testing and the licensed-work basis for all gas verdicts.",
                      "IPC 2021: permit and inspection requirements for water heater installation, repipes and backflow assemblies; local amendments govern.",
                      "Verdict rules and the DIY / DIY-with-caution / Call-a-Pro split are Plumb Pro HQ editorial judgments, printed in full on this page."]),
            "</div>", TRACK, js]
    return path, _chrome(h, path, "".join(body), "DIY or Call a Pro? — the Plumbing Judgment Game",
                         "Twenty plumbing scenarios: plunge it or permit it? Call DIY or Call a Pro on each, then read the safety-first verdict — gas, sewer, slab and backflow are always a pro."), "0.8"


# ---------------------------------------------------------------- 23: Water Heater's Clock
WH_JS = """
<script>
"use strict";
var WH_PREFIX = "__PREFIX__";
/* === WH ENGINE START === */
function whRange(type){if(type==="tankless_gas"||type==="tankless_electric")return{lo:20,hi:25,kind:"tankless"};return{lo:10,hi:15,kind:"tank"};}
function whClock(type,year,maint,signs,currentYear){var r=whRange(type);var age=currentYear-year;if(age<0)age=0;var remLo=r.lo-age;var remHi=r.hi-age;var agePts=age<r.lo*0.5?0:(age<r.lo?1:(age<r.hi?2:3));var maintPts=maint==="yearly"?0:(maint==="never"?2:1);var signPts=0,i;var base=false;for(i=0;i<signs.length;i++){if(signs[i]==="base"){base=true;}else if(signs[i]==="rusty"||signs[i]==="rumbling"||signs[i]==="temps"){signPts++;}}if(signPts>2)signPts=2;var total=agePts+maintPts+signPts+(base?2:0);var band=total<=1?"Low":(total<=3?"Watch":(total<=5?"Elevated":"Plan now"));if(base&&age>=r.hi)band="Plan now";else if(base&&band==="Low")band="Watch";else if(base&&(band==="Watch"))band="Elevated";return{age:age,lo:r.lo,hi:r.hi,kind:r.kind,remLo:remLo,remHi:remHi,band:band,baseLeak:base,points:total};}
/* === WH ENGINE END === */
function whTypeName(t){return{"gas_tank":"Gas tank","electric_tank":"Electric tank","heatpump_tank":"Heat pump tank","tankless_gas":"Tankless (gas)","tankless_electric":"Tankless (electric)"}[t]||t;}
function whRun(){var type=document.getElementById("whType").value;var yv=document.getElementById("whYear").value;var el=document.getElementById("whResult");if(!yv){el.innerHTML="<p style='margin-top:0'><b>One thing first: the year.</b> If you do not know the install year, use the manufacture year from the rating plate — the metal label on the tank or tankless cabinet with the model and serial numbers, usually on the side near the top. The serial number's first digits encode the build year on most major brands. Pick that year and run the clock again.</p>";el.style.display="block";return;}var signs=[];var boxes=document.getElementsByName("whSign");for(var i=0;i<boxes.length;i++){if(boxes[i].checked&&boxes[i].value!=="none")signs.push(boxes[i].value);}var maint=document.getElementById("whMaint").value;var r=whClock(type,parseInt(yv,10),maint,signs,new Date().getFullYear());var rem;if(r.remHi<0){rem="It is <b>past the published range</b> — plan on your schedule, not its.";}else{rem="Typically <b>"+Math.max(0,r.remLo)+"–"+r.remHi+" years left</b> in the published range.";}var rangeLabel=r.kind==="tankless"?"the 20–25 year planning window this page uses for tankless units (a planning window, labelled as such — the DOE figure is 'more than 20 years')":"the U.S. DOE Energy Saver range of 10–15 years for storage tank water heaters";var s="<p style='margin-top:0'>Your "+whTypeName(type).toLowerCase()+" is <span class='price'>"+r.age+" years old</span> — year "+r.age+" of "+rangeLabel+".</p><p>"+rem+"</p><p>Risk band: <b>"+r.band+"</b> <span class='muted'>(from this page's printed editorial rules: age in range, maintenance history, warning signs)</span></p>";if(r.baseLeak){s+="<p><b>Water around the base changes everything:</b> a leak at the base means the tank itself is done — that is a replace, don't repair, situation on a tank unit, and on any unit it means the clock stops being the question. Budget and schedule the replacement now.</p>";}s+="<p class='muted'>No tool can date a failure, and this one does not try: ranges and bands only, never a probability and never a date.</p>";el.innerHTML=s;el.style.display="block";track("water_heater_clock_checked");}
(function(){var sel=document.getElementById("whYear");var now=new Date().getFullYear();var o=document.createElement("option");o.value="";o.text="Not sure — see the rating-plate note below";sel.appendChild(o);for(var y=now;y>=1990;y--){var op=document.createElement("option");op.value=""+y;op.text=""+y;sel.appendChild(op);}})();
document.getElementById("whBtn").addEventListener("click",whRun);
</script>
"""


def _clock(h):
    path = "tools/water-heater-clock/"
    prefix = h["rel_prefix"](path)
    js = WH_JS.replace("__PREFIX__", prefix)
    body = ["<h1>Your Water Heater's Clock</h1>",
            '<p class="lede">Tell the clock what kind of water heater you have, when it was '
            "installed, and how it has been kept. It places the heater inside its published "
            "service-life range and gives you a planning band — never a failure date, because "
            "nobody honest has one.</p>",
            '<div class="htool">',
            '<section class="card tool"><h2>Run the clock</h2><form autocomplete="off">'
            '<div class="field"><label for="whType">Heater type</label>'
            '<select id="whType"><option value="gas_tank">Gas tank</option>'
            '<option value="electric_tank">Electric tank</option>'
            '<option value="heatpump_tank">Heat pump tank</option>'
            '<option value="tankless_gas">Tankless (gas)</option>'
            '<option value="tankless_electric">Tankless (electric)</option></select></div>'
            '<div class="field"><label for="whYear">Install year</label><select id="whYear"></select>'
            '<div class="help">Unknown? Use the manufacture year from the rating plate — the metal '
            "label on the unit with the model and serial numbers, usually on the side near the top. "
            "On most major brands the serial number's first digits encode the build year.</div></div>"
            '<div class="field"><label for="whMaint">Maintenance history</label>'
            '<select id="whMaint"><option value="yearly">Flushed / descaled about yearly</option>'
            '<option value="sometimes">Sometimes — every few years</option>'
            '<option value="never">Never, as far as I know</option>'
            '<option value="unknown">Don\'t know</option></select></div>'
            '<fieldset><legend>Warning signs (tick any you have)</legend>'
            '<label class="chk"><input type="checkbox" name="whSign" value="rusty"> Rusty or discolored hot water</label>'
            '<label class="chk"><input type="checkbox" name="whSign" value="rumbling"> Rumbling or popping from the tank</label>'
            '<label class="chk"><input type="checkbox" name="whSign" value="base"> Water around the base of the unit</label>'
            '<label class="chk"><input type="checkbox" name="whSign" value="temps"> Inconsistent temperatures — hot, then not</label>'
            '<label class="chk"><input type="checkbox" name="whSign" value="none"> None of these</label></fieldset>'
            '</form><div class="btnrow noprint"><button type="button" class="btn" id="whBtn">Check the clock</button></div>'
            '<div class="results" id="whResult" style="display:none"></div></section>',
            "<section><h2>The ranges, and where they come from</h2>"
            "<p>The U.S. Department of Energy's Energy Saver guidance puts a storage tank "
            "water heater's typical service life at <strong>10–15 years</strong>, and a "
            "tankless water heater at <strong>more than 20 years</strong>. Those are the "
            "only life figures this page uses. Tank units — gas, electric, and heat pump, "
            "which follows the storage-tank range because it stores water the same way — "
            "are placed on the 10–15 year range. Tankless units are modelled on a "
            "<strong>20–25 year planning window</strong>, and the page calls it exactly "
            "that: a planning window built around the DOE's 'more than 20 years,' not a "
            "DOE figure in itself. Your heater does not know these numbers. Individual "
            "units fail at year seven and others are still working at year twenty-two; "
            "water quality, usage, and maintenance move any single heater around inside "
            "its range, which is why the output is a position in a range and a planning "
            "band — and why this page will never print a failure probability or an exact "
            "failure date. No tool can date a failure.</p>"
            "<h2>How the risk band is built — the printed rules</h2>"
            "<p>The band combines three things, with points you can audit. <strong>Age:</strong> "
            "under half the range scores 0; inside the first half, 1; past the bottom of the "
            "range, 2; past the top, 3. <strong>Maintenance:</strong> yearly flushing or "
            "descaling scores 0, sometimes or unknown scores 1, never scores 2 — sediment "
            "and scale are the two slow killers a homeowner can actually prevent. "
            "<strong>Warning signs:</strong> rusty water, rumbling, and temperature swings "
            "score a point each, capped at two. Water around the base scores two on its own "
            "and overrides upward — and on a tank unit it carries the plain verdict printed "
            "in the result: a leak at the base means the tank is done, replace, don't "
            "repair. Totals map to bands: 0–1 Low, 2–3 Watch, 4–5 Elevated, 6 or more Plan "
            "now. The bands are this site's editorial rules, printed here in full — they "
            "sort your planning urgency; they do not predict anything.</p>"
            "<h2>What to do with the answer</h2>"
            "<p><strong>Low or Watch:</strong> get on the maintenance rhythm — flush a tank "
            "yearly, check the anode rod every three to five years, test the T&amp;P valve "
            "yearly; descale a tankless unit about yearly, more often in hard water. The "
            "<a href=\"%sfield-reference/\">field reference sheet</a> carries the same "
            "rhythm on one page. <strong>Elevated:</strong> do the maintenance now, learn "
            "where your shutoff and drain are while nothing is urgent, and start a "
            "replacement fund — a planned replacement on a weekday costs less than the "
            "same heater at 9 p.m. on a Sunday. <strong>Plan now:</strong> price the job "
            "before it prices you: the <a href=\"%scosts/water-heater-replacement-cost/\">"
            "water heater replacement cost guide</a> and the "
            "<a href=\"%scosts/tankless-installation-cost/\">tankless installation cost "
            "guide</a> compute the Good, Better and Best tiers from the catalog at your "
            "own rates. Nothing you enter here leaves your browser.</p></section>"
            % (prefix, prefix, prefix),
            _sources(["U.S. Department of Energy, Energy Saver (energy.gov): storage tank water heaters typically last 10–15 years; tankless water heaters more than 20 years.",
                      "Tankless 20–25 year window and all risk-band rules are Plumb Pro HQ planning/editorial constructs, labelled as such on this page — not DOE figures.",
                      "Plumb Pro HQ field reference sheet: flush yearly, anode rod check every 3–5 years, T&P valve test yearly."]),
            "</div>", TRACK, js]
    return path, _chrome(h, path, "".join(body), "Your Water Heater's Clock — Age vs Published Service Life",
                         "How old is your water heater against the DOE's published life ranges — 10–15 years for tanks, 20+ for tankless? Get a planning band, never a fake failure date."), "0.8"


def render(h, pages):
    return [_hub(h), _guess(h), _health(h), _diy(h), _clock(h)]

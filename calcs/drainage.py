# Plumb Pro HQ — drainage cluster calculators.
# All constants come from the published code tables named in each page's
# sources list (IPC 2021 / UPC 2021). See FORMAT.md for the schema.

PAGES = [
  {
    "slug": "drainage-fixture-unit-calculator",
    "title": "Drainage Fixture Unit (DFU) Calculator",
    "cluster": "drainage",
    "kind": "calculator",
    "meta": "Add up drainage fixture units (DFU) for a fixture list under IPC Table 709.1 or UPC Table 702.1, private or public use, and see the total load.",
    "summary": "Total the DFU load of any fixture list under IPC or UPC, private or public.",
    "inputs": [
      {"id": "code", "label": "Plumbing code", "type": "select",
       "options": [["ipc", "IPC (International Plumbing Code)"], ["upc", "UPC (Uniform Plumbing Code)"]],
       "default": "ipc",
       "help": "Pick the code your jurisdiction has adopted. The two codes assign different values to several fixtures."},
      {"id": "occupancy", "label": "Use type", "type": "select",
       "options": [["private", "Private (residential / individual use)"], ["public", "Public (general / assembly use)"]],
       "default": "private",
       "help": "Public-use fixtures get higher DFU values because they are used more often and by more people."},
      {"id": "bath_group", "label": "Bathroom groups (WC, lavatory, tub or shower)", "type": "number",
       "unit": "count", "default": 0, "step": 1, "min": 0,
       "help": "IPC private use only: one group counts 5 DFU with a 1.6 gpf water closet. Under UPC, or for public use, leave this at zero and count the individual fixtures instead."},
      {"id": "wc_16", "label": "Water closets, 1.6 gpf gravity tank", "type": "number",
       "unit": "count", "default": 0, "step": 1, "min": 0, "help": "Standard modern tank-type toilet, 1.6 gallons per flush or less."},
      {"id": "wc_high", "label": "Water closets, over 1.6 gpf gravity tank", "type": "number",
       "unit": "count", "default": 0, "step": 1, "min": 0, "help": "Older high-volume tank toilets flushing more than 1.6 gallons."},
      {"id": "wc_flush", "label": "Water closets, flushometer tank", "type": "number",
       "unit": "count", "default": 0, "step": 1, "min": 0, "help": "Tank-type water closet supplied by a flushometer (pressure-assist style tank system listed in the tables)."},
      {"id": "urinal", "label": "Urinals, 1 gpf or less", "type": "number",
       "unit": "count", "default": 0, "step": 1, "min": 0, "help": "Wall or stall urinals flushing 1 gallon or less."},
      {"id": "lavatory", "label": "Lavatories (bathroom sinks)", "type": "number",
       "unit": "count", "default": 0, "step": 1, "min": 0, "help": "Each lavatory counts 1 DFU in both codes for private use."},
      {"id": "bidet", "label": "Bidets", "type": "number",
       "unit": "count", "default": 0, "step": 1, "min": 0, "help": "Note the code split: IPC counts a bidet at 1 DFU either way; UPC counts 1 private and 2 public."},
      {"id": "bathtub", "label": "Bathtubs (with or without shower head)", "type": "number",
       "unit": "count", "default": 0, "step": 1, "min": 0, "help": "A tub-shower combination counts once, as a bathtub."},
      {"id": "shower_low", "label": "Showers, 5.7 gpm or less total flow", "type": "number",
       "unit": "count", "default": 0, "step": 1, "min": 0, "help": "Total flow is the sum of all heads and body sprays running at once. UPC rates showers per head at 2 DFU."},
      {"id": "shower_high", "label": "Showers, over 5.7 up to 12.3 gpm total flow", "type": "number",
       "unit": "count", "default": 0, "step": 1, "min": 0, "help": "IPC raises these to 3 DFU. UPC still rates a shower at 2 DFU per head, so this row also counts 2 under UPC."},
      {"id": "kitchen_sink", "label": "Kitchen sinks", "type": "number",
       "unit": "count", "default": 0, "step": 1, "min": 0, "help": "Domestic kitchen sink, with or without a food waste disposer, counts 2 DFU."},
      {"id": "dishwasher", "label": "Dishwashers (domestic)", "type": "number",
       "unit": "count", "default": 0, "step": 1, "min": 0, "help": "Counted separately from the kitchen sink it drains through or beside."},
      {"id": "washer", "label": "Clothes washers (domestic)", "type": "number",
       "unit": "count", "default": 0, "step": 1, "min": 0, "help": "A classic code difference: IPC counts a clothes washer at 2 DFU, UPC counts it at 3 DFU."},
      {"id": "laundry_tray", "label": "Laundry trays / utility sinks", "type": "number",
       "unit": "count", "default": 0, "step": 1, "min": 0, "help": "Single-compartment laundry tray counts 2 DFU in both codes."},
      {"id": "service_sink", "label": "Service sinks (mop sinks)", "type": "number",
       "unit": "count", "default": 0, "step": 1, "min": 0, "help": "IPC lists 2 DFU. UPC Table 702.1 lists a service sink for public use at 3 DFU and does not list a private value; this tool uses 3 for UPC private as well."},
      {"id": "floor_drain", "label": "Floor drains", "type": "number",
       "unit": "count", "default": 0, "step": 1, "min": 0, "help": "Standard floor drains count 2 DFU. Emergency-only floor drains are often excluded by the local code; check your amendments."}
    ],
    "outputs": [
      {"id": "total_dfu", "label": "Total drainage load", "unit": "DFU", "decimals": 0},
      {"id": "heaviest", "label": "Heaviest contributor", "type": "text"}
    ],
    "compute_js": "function compute(v){ var rows=[['bath_group','Bathroom group',5,0,0,0],['wc_16','Water closet 1.6 gpf',3,4,3,4],['wc_high','Water closet over 1.6 gpf',4,6,4,6],['wc_flush','Water closet, flushometer tank',4,4,3,4],['urinal','Urinal',2,2,2,2],['lavatory','Lavatory',1,1,1,1],['bidet','Bidet',1,1,1,2],['bathtub','Bathtub',2,2,2,2],['shower_low','Shower, 5.7 gpm or less',2,2,2,2],['shower_high','Shower, over 5.7 gpm',3,3,2,2],['kitchen_sink','Kitchen sink',2,2,2,2],['dishwasher','Dishwasher',2,2,2,2],['washer','Clothes washer',2,2,3,3],['laundry_tray','Laundry tray',2,2,2,2],['service_sink','Service sink',2,2,3,3],['floor_drain','Floor drain',2,2,2,2]]; var col=0; if(v.code==='ipc'&&v.occupancy==='public')col=1; if(v.code==='upc'&&v.occupancy==='private')col=2; if(v.code==='upc'&&v.occupancy==='public')col=3; var total=0,best='',bestVal=-1; for(var i=0;i<rows.length;i++){ var n=v[rows[i][0]]||0; var sub=n*rows[i][2+col]; total+=sub; if(n>0&&sub>bestVal){bestVal=sub;best=rows[i][1]+' — '+n+' x '+rows[i][2+col]+' DFU = '+sub+' DFU';} } if(bestVal<0)best='No fixtures entered yet.'; return {total_dfu: total, heaviest: best}; }",
    "formula_html": "<p>Total DFU = sum over every fixture of (fixture count &times; DFU value from the table). Values come from <strong>IPC Table 709.1</strong> or <strong>UPC Table 702.1</strong>, using the private or public column that matches the building. DFU is a probability-based load unit, not a flow rate: it estimates how much drainage load a fixture is likely to put on the system at the same time as other fixtures.</p>",
    "example_html": "<p>A two-bath house under IPC private use: 2 water closets at 1.6 gpf (2 &times; 3 = 6), 2 lavatories (2), a bathtub (2), a shower (2), a kitchen sink (2) and a dishwasher (2) totals <strong>16 DFU</strong>. The same house under UPC private use also totals 16 DFU, but the parts differ once a clothes washer is added: IPC counts it at 2, UPC at 3.</p>",
    "content": {
      "intro": "Every drain pipe, stack and building sewer is sized from one number: the total drainage fixture units, or DFU, of everything connected to it. This calculator adds up that load for a fixture list under either of the two model codes used in the United States, the International Plumbing Code (IPC) or the Uniform Plumbing Code (UPC), and for either private or public use. It is built for plumbers roughing in a remodel, designers laying out a small commercial restroom, and inspectors doing a quick plan check. Enter how many of each fixture you have, pick your code and use type, and the tool applies the exact table value for every fixture, shows the total, and names the fixture group contributing the most load so you can see at a glance what is driving the pipe size.",
      "how": "The method is simple addition, but the values are not guesses. Each fixture type carries a DFU value published in IPC Table 709.1 or UPC Table 702.1. Those values are weighted: a water closet counts far more than a lavatory because it dumps a large volume in a few seconds and is used in bursts, while a lavatory drains slowly. The tables also split most fixtures into private and public columns. Public fixtures, in a restaurant, school or office, are used more frequently and by more people, so the same water closet that counts 3 DFU in a house counts 4 DFU in public use under both codes. The calculator holds all four columns for every fixture, picks the one column your two selections point to, multiplies each count by its value, and adds the products. There is no rounding and no diversity factor to apply afterwards; the total that comes out is the number the sizing tables downstream are built to receive.",
      "inputs": "The code selector chooses IPC Table 709.1 or UPC Table 702.1, and the use selector chooses the private or public column; both choices change real values, so set them before counting. The bathroom group row is a shortcut found in the IPC for private dwellings: a water closet, lavatory and tub or shower in one room count 5 DFU together instead of 6 counted separately. It only applies to IPC private work, so under UPC or public use the row contributes zero and you should count the parts. The remaining rows are straight fixture counts. Watch the split rows: water closets are divided by flush volume and tank style because the tables rate them differently, and showers are divided by total flow rate under the IPC, while the UPC rates showers at 2 DFU per head. The service sink row carries a known gap: UPC lists it for public use only, so the tool uses the public value of 3 for private work too, and says so in the field help.",
      "rules": "DFU totals feed the sizing tables in IPC Chapter 7 or UPC Chapter 7, and those tables, plus your local amendments, govern the final pipe sizes. Always confirm which code and which edition your jurisdiction has adopted, because states and cities amend these tables; a few jurisdictions rate public water closets for assembly use higher still, at 6 DFU under the UPC. Do not mix columns: a building with both private and public areas is normally calculated for the more demanding use on shared piping. This tool covers the common fixture list in the two tables; fixtures not listed here, such as commercial equipment, continuous-flow devices or fixtures with unusual discharge rates, must be assigned values from the full table or by the authority having jurisdiction. The total is a design load for sizing drainage piping only. It is not a water supply fixture unit (WSFU) total, and the two systems of units must never be interchanged."
    },
    "faq": [
      ["Why do IPC and UPC give different totals for the same building?", "The two codes publish separate tables written by separate organizations. Most values agree, but a few fixtures differ: a clothes washer is 2 DFU under IPC Table 709.1 and 3 DFU under UPC Table 702.1, a bidet in public use is 1 under IPC and 2 under UPC, and a flushometer-tank water closet in private use is 4 under IPC and 3 under UPC. On a small house the totals often land within a unit or two; on a laundry-heavy building they can diverge enough to change a pipe size."],
      ["When should I use the bathroom group instead of counting fixtures?", "Only for IPC private (dwelling) work. The group value of 5 DFU covers one water closet at 1.6 gpf, one lavatory and one bathtub or shower in the same bathroom, saving 1 DFU over counting the parts at 6. If the water closet flushes more than 1.6 gallons, or the bathroom has extra fixtures such as a second lavatory or a bidet, count the individual fixtures instead so nothing is missed."],
      ["Does the DFU total tell me the pipe size directly?", "Not by itself. The total is the input to the sizing tables: IPC Table 710.1 for building drains, branches and stacks, or the matching UPC tables. The same 40 DFU load can call for different pipe sizes depending on whether the pipe is a near-flat building drain at minimum slope or a vertical stack. Use the drain pipe sizing calculator on this site with your total to get the size for each application."],
      ["What about fixtures that are not on this list?", "Both tables list more fixtures than this tool carries, including items like drinking fountains, dental cuspidors and commercial sinks, and both codes let the building official assign values to unlisted fixtures based on their trap size and discharge pattern. Add the closest listed fixture as a placeholder for a rough estimate, but get the official value before final sizing on permitted work."]
    ],
    "sources": ["IPC 2021 Table 709.1 (drainage fixture units for fixtures)", "UPC 2021 Table 702.1 (drainage fixture unit values)", "IPC 2021 Section 709 (fixture unit method of sizing drainage systems)"],
    "ref_table": {"caption": "Selected DFU values used by this calculator", "head": ["Fixture", "IPC private", "IPC public", "UPC private", "UPC public"],
      "rows": [["Water closet, 1.6 gpf gravity", "3", "4", "3", "4"], ["Water closet, over 1.6 gpf", "4", "6", "4", "6"], ["Clothes washer", "2", "2", "3", "3"], ["Bidet", "1", "1", "1", "2"], ["Lavatory", "1", "1", "1", "1"], ["Bathtub or shower (standard)", "2", "2", "2", "2"]]},
    "tests": [
      {"in": {"code": "ipc", "occupancy": "private", "bath_group": 0, "wc_16": 2, "wc_high": 0, "wc_flush": 0, "urinal": 0, "lavatory": 2, "bidet": 0, "bathtub": 1, "shower_low": 1, "shower_high": 0, "kitchen_sink": 1, "dishwasher": 1, "washer": 0, "laundry_tray": 0, "service_sink": 0, "floor_drain": 0},
       "out": {"total_dfu": 16}, "tol": 0.01, "note": "IPC Table 709.1 private: 2 WC x 3 + 2 lav x 1 + tub 2 + shower 2 + kitchen 2 + dishwasher 2 = 16"},
      {"in": {"code": "upc", "occupancy": "private", "bath_group": 0, "wc_16": 2, "wc_high": 0, "wc_flush": 0, "urinal": 0, "lavatory": 2, "bidet": 0, "bathtub": 1, "shower_low": 1, "shower_high": 0, "kitchen_sink": 1, "dishwasher": 1, "washer": 0, "laundry_tray": 0, "service_sink": 0, "floor_drain": 0},
       "out": {"total_dfu": 16}, "tol": 0.01, "note": "UPC Table 702.1 private: same list also totals 16 (WC 3 each, all other values match IPC here)"},
      {"in": {"code": "ipc", "occupancy": "public", "bath_group": 0, "wc_16": 10, "wc_high": 0, "wc_flush": 0, "urinal": 0, "lavatory": 0, "bidet": 0, "bathtub": 0, "shower_low": 0, "shower_high": 0, "kitchen_sink": 0, "dishwasher": 0, "washer": 0, "laundry_tray": 0, "service_sink": 0, "floor_drain": 0},
       "out": {"total_dfu": 40}, "tol": 0.01, "note": "IPC Table 709.1 public water closet 1.6 gpf = 4 DFU; 10 x 4 = 40"},
      {"in": {"code": "upc", "occupancy": "public", "bath_group": 0, "wc_16": 10, "wc_high": 0, "wc_flush": 0, "urinal": 0, "lavatory": 0, "bidet": 0, "bathtub": 0, "shower_low": 0, "shower_high": 0, "kitchen_sink": 0, "dishwasher": 0, "washer": 0, "laundry_tray": 0, "service_sink": 0, "floor_drain": 0},
       "out": {"total_dfu": 40}, "tol": 0.01, "note": "UPC Table 702.1 public water closet 1.6 gpf gravity = 4 DFU; 10 x 4 = 40"},
      {"in": {"code": "upc", "occupancy": "private", "bath_group": 0, "wc_16": 0, "wc_high": 0, "wc_flush": 0, "urinal": 0, "lavatory": 0, "bidet": 0, "bathtub": 0, "shower_low": 0, "shower_high": 0, "kitchen_sink": 0, "dishwasher": 0, "washer": 1, "laundry_tray": 0, "service_sink": 0, "floor_drain": 0},
       "out": {"total_dfu": 3}, "tol": 0.01, "note": "UPC Table 702.1 clothes washer = 3 DFU (IPC value is 2) — the classic IPC/UPC split"}
    ],
    "related": ["drain-pipe-sizing", "building-drain-capacity", "grease-interceptor-sizing"]
  },
  {
    "slug": "drain-pipe-sizing",
    "title": "Drain Pipe Sizing Calculator (DFU to Pipe Size)",
    "cluster": "drainage",
    "kind": "calculator",
    "meta": "Find the minimum drain pipe size for a DFU load under IPC Table 710.1 for building drains, horizontal branches and stacks, with minimum slope.",
    "summary": "Turn a DFU load into a minimum pipe size for drains, branches and stacks.",
    "inputs": [
      {"id": "dfu", "label": "Drainage load", "type": "number",
       "unit": "DFU", "default": 36, "step": 1, "min": 0,
       "help": "Total drainage fixture units connected to this pipe. Use the DFU calculator first if you have a fixture list."},
      {"id": "application", "label": "Pipe application", "type": "select",
       "options": [["building_drain", "Building drain or building sewer"], ["branch", "Horizontal fixture branch"], ["stack3", "Soil or waste stack, 3 branch intervals or fewer"], ["stack_over3", "Soil or waste stack, more than 3 branch intervals"]],
       "default": "building_drain",
       "help": "Each application has its own column in IPC Table 710.1. Vertical stacks carry far more DFU than flat drains of the same size."},
      {"id": "slope", "label": "Slope (building drain only)", "type": "select",
       "options": [["0.125", "1/8 in per ft"], ["0.25", "1/4 in per ft"], ["0.5", "1/2 in per ft"]],
       "default": "0.125",
       "help": "Steeper slope raises a building drain's DFU capacity. Ignored for branches and stacks, which use fixed table values."},
      {"id": "serves_wc", "label": "Does this building drain serve a water closet?", "type": "select",
       "options": [["yes", "Yes"], ["no", "No"]],
       "default": "yes",
       "help": "Any building drain or branch serving a water closet is minimum 3 inch, no matter how small the DFU load is."}
    ],
    "outputs": [
      {"id": "min_size", "label": "Minimum pipe size", "type": "text"},
      {"id": "capacity", "label": "DFU capacity of that size", "unit": "DFU", "decimals": 0},
      {"id": "min_slope", "label": "Code minimum slope for that size", "type": "text"}
    ],
    "compute_js": "function compute(v){ var load=v.dfu; var app=v.application; var sizes=[1.25,1.5,2,2.5,3,4,6]; var names={'1.25':'1-1/4 in','1.5':'1-1/2 in','2':'2 in','2.5':'2-1/2 in','3':'3 in','4':'4 in','6':'6 in'}; var bd={'1.25':[0,1,1],'1.5':[0,3,3],'2':[0,21,26],'2.5':[0,24,31],'3':[36,42,50],'4':[180,216,250],'6':[700,840,1000]}; var branch={'1.5':3,'2':6,'2.5':12,'3':20,'4':160}; var st3={'1.5':4,'2':10,'2.5':20,'3':48,'4':240}; var stO={'1.5':8,'2':24,'2.5':42,'3':72,'4':500}; var si=0; if(v.slope==='0.25')si=1; if(v.slope==='0.5')si=2; function slopeFor(s){ if(s<=2.5)return '1/4 in per ft (IPC Table 704.1)'; if(s<=6)return '1/8 in per ft (IPC Table 704.1)'; return '1/16 in per ft (IPC Table 704.1)'; } var i,s,cap; if(app==='building_drain'){ for(i=0;i<sizes.length;i++){ s=sizes[i]; cap=bd[String(s)][si]; if(cap<=0)continue; if(cap>=load){ if(v.serves_wc==='yes'&&s<3)continue; return {min_size: names[String(s)], capacity: cap, min_slope: slopeFor(s), verdict:'ok', verdict_text: names[String(s)]+' building drain carries '+cap+' DFU at the selected slope, covering your '+load+' DFU load.'}; } } return {min_size:'Over the table limit — larger than 6 in required', capacity: 1000, min_slope:'See IPC Table 704.1', verdict:'bad', verdict_text:'Load exceeds the 6 in row of the sizing subset. Consult the full IPC Table 710.1(1).'}; } var table=branch; if(app==='stack3')table=st3; if(app==='stack_over3')table=stO; var keys=[1.5,2,2.5,3,4]; for(i=0;i<keys.length;i++){ s=keys[i]; cap=table[String(s)]; if(cap>=load){ var sl=(app==='branch')?slopeFor(s):'Vertical stack — slope rule does not apply'; return {min_size: names[String(s)], capacity: cap, min_slope: sl, verdict:'ok', verdict_text: names[String(s)]+' is the smallest size in IPC Table 710.1(2) that covers '+load+' DFU for this application.'}; } } return {min_size:'Over the table limit — larger than 4 in required', capacity: table['4'], min_slope:'See IPC Table 710.1(2)', verdict:'bad', verdict_text:'Load exceeds the largest size in this subset. Consult the full IPC Table 710.1(2).'}; }",
    "formula_html": "<p>The tool looks the load up in <strong>IPC Table 710.1(1)</strong> (building drains and sewers, by slope) or <strong>Table 710.1(2)</strong> (horizontal fixture branches and stacks) and returns the smallest listed size whose maximum DFU is greater than or equal to your load. Minimum slope comes from <strong>IPC Table 704.1</strong>: 1/4 in per ft for pipe 2-1/2 in and smaller, 1/8 in per ft for 3 in through 6 in, and 1/16 in per ft for 8 in and larger.</p>",
    "example_html": "<p>A building drain carrying 36 DFU at 1/8 in per ft slope: Table 710.1(1) gives a 3 in drain a capacity of exactly 36 DFU at that slope, so <strong>3 in</strong> is the minimum size. Raise the load to 200 DFU at the same slope and 4 in (180 DFU) falls short, so the answer jumps to <strong>6 in</strong> (700 DFU) — there is no 5 in row in the table.</p>",
    "content": {
      "intro": "Once you know the drainage fixture unit load on a pipe, the code sizing tables turn that load into a minimum pipe size. This calculator does that lookup for the four most common applications: a building drain or building sewer laid at a chosen slope, a horizontal fixture branch, and a soil or waste stack serving either three branch intervals or fewer, or more than three. It is aimed at plumbers and designers who already have a DFU total, from the DFU calculator on this site or from a fixture schedule, and need a fast, table-accurate size without flipping through the code book. Along with the size, it reports the DFU capacity of that size and the minimum slope the code allows for it, which are the two numbers an inspector will check first.",
      "how": "IPC Table 710.1 is really two tables. Table 710.1(1) rates building drains and building sewers, and the rating depends on slope because a steeper pipe moves water and solids faster: a 4 in drain is good for 180 DFU at 1/8 in per foot, 216 at 1/4, and 250 at 1/2. Table 710.1(2) rates horizontal fixture branches and stacks with fixed values that do not depend on slope. Stacks carry surprisingly large loads because falling water entrains air and hugs the pipe wall, leaving the center open; a 4 in stack serving more than three branch intervals is rated at 500 DFU, while a 4 in horizontal branch is rated at only 160. The calculator walks the correct table from the smallest size upward and stops at the first size whose rating covers your load, which is exactly how a manual table lookup works. It never interpolates between rows, because the code does not allow interpolation.",
      "inputs": "The DFU load is the total of every fixture draining through the section of pipe you are sizing; size each section with only the load that actually passes through it, which usually gets smaller as you move upstream. The application selector picks the table and column, and it matters more than any other input: the same 100 DFU load needs 4 in as a stack but cannot be carried by any horizontal branch in the subset table. The slope selector only affects building drains, where it selects the capacity column; branches are sized at their fixed values and are normally installed at the minimum slope for their size. The water closet question enforces the standing rule that any building drain or horizontal branch serving a water closet is at least 3 inch, even when the DFU math alone would allow 2 inch. Leave it set to yes unless the drain truly serves no toilet anywhere downstream.",
      "rules": "Sizes here are minimums from IPC 2021 Table 710.1; nothing stops you from going one size larger, and experienced plumbers often do on long, flat building drains where future added fixtures or marginal fall are concerns. A building drain can never be smaller than the largest branch connecting to it, and a stack can never be smaller than the largest horizontal branch it receives. Reductions in the direction of flow are prohibited in drainage piping. This subset table stops at 6 in for building drains and 4 in for branches and stacks; larger commercial work must be sized from the full published table. UPC jurisdictions use their own sizing tables in UPC Chapter 7, which are organized differently and give different values, so do not use these results for a UPC permit. Local amendments govern in every case, and several jurisdictions amend minimum slopes upward for small pipe."
    },
    "faq": [
      ["Why does slope change the size of a building drain but not a branch?", "Table 710.1(1) was built from flow tests on near-level drains, where slope is the main thing moving solids along, so capacity is published at three slopes. Table 710.1(2) rates branches and stacks with single conservative values; branches are short and stacks are vertical, so a slope column would add little. You still must install the branch at or above its minimum slope from Table 704.1, which this tool reports with the result."],
      ["Why is a stack allowed to carry so much more than a horizontal pipe?", "In a vertical stack, waste water falls as a sheet around the inside wall and the middle of the pipe stays open as an air core, so the stack rarely runs full and pressure swings stay manageable. A horizontal pipe of the same size must move the same water as a shallow, slow stream that can easily surge and block the vent path, so its rating is much lower. That is why the table splits stacks by branch intervals as well."],
      ["My load is just over a table value. Can I round down?", "No. The table values are maximums, not targets. A 3 in building drain at 1/8 slope is rated 36 DFU; a 37 DFU load requires the next size, a steeper slope if the site allows it (42 DFU at 1/4 slope), or splitting the load between two drains. Rounding down is one of the most common plan-review corrections on drainage drawings."],
      ["Does the 3-inch minimum for water closets apply to branches too?", "Yes. The rule that drainage piping serving a water closet must be at least 3 inch applies to horizontal fixture branches as well as building drains, because a water closet discharge needs the full bore to pass solids reliably. A 2 inch branch may serve a shower, lavatory and tub group with capacity to spare on DFU, but the moment a toilet connects to it, 3 inch becomes the floor."]
    ],
    "sources": ["IPC 2021 Table 710.1(1) (building drain and building sewer maximum DFU by slope)", "IPC 2021 Table 710.1(2) (horizontal fixture branches and stacks)", "IPC 2021 Table 704.1 (slope of horizontal drainage pipe)"],
    "ref_table": {"caption": "IPC Table 710.1(1) — building drain maximum DFU by slope (subset)", "head": ["Size (in)", "1/8 in/ft", "1/4 in/ft", "1/2 in/ft"],
      "rows": [["3", "36", "42", "50"], ["4", "180", "216", "250"], ["6", "700", "840", "1,000"]]},
    "tests": [
      {"in": {"dfu": 36, "application": "building_drain", "slope": "0.125", "serves_wc": "yes"},
       "out": {"capacity": 36}, "tol": 0.01, "note": "IPC Table 710.1(1): 3 in building drain at 1/8 in/ft slope = 36 DFU exactly"},
      {"in": {"dfu": 200, "application": "building_drain", "slope": "0.125", "serves_wc": "yes"},
       "out": {"capacity": 700}, "tol": 0.01, "note": "4 in at 1/8 slope = 180 DFU, short of 200; next table size is 6 in at 700 DFU (no 5 in row)"},
      {"in": {"dfu": 14, "application": "branch", "slope": "0.25", "serves_wc": "no"},
       "out": {"capacity": 20}, "tol": 0.01, "note": "IPC Table 710.1(2) horizontal branch: 2-1/2 in = 12 DFU (short), 3 in = 20 DFU"},
      {"in": {"dfu": 100, "application": "stack_over3", "slope": "0.25", "serves_wc": "no"},
       "out": {"capacity": 500}, "tol": 0.01, "note": "Stack over 3 intervals: 3 in = 72 DFU (short), 4 in = 500 DFU"},
      {"in": {"dfu": 10, "application": "building_drain", "slope": "0.25", "serves_wc": "yes"},
       "out": {"capacity": 42}, "tol": 0.01, "note": "Water closet rule forces 3 in minimum even though 2 in carries 21 DFU at 1/4 slope; 3 in at 1/4 = 42 DFU"}
    ],
    "related": ["drainage-fixture-unit-calculator", "building-drain-capacity", "drain-slope-calculator"]
  },
  {
    "slug": "building-drain-capacity",
    "title": "Building Drain Capacity Calculator",
    "cluster": "drainage",
    "kind": "calculator",
    "meta": "Check an existing or planned building drain against IPC Table 710.1(1): maximum DFU at each slope, percent of capacity used and headroom left.",
    "summary": "See how much of a building drain's DFU capacity a load uses, and what is left.",
    "inputs": [
      {"id": "size", "label": "Pipe size", "type": "select",
       "options": [["1.5", "1-1/2 in"], ["2", "2 in"], ["2.5", "2-1/2 in"], ["3", "3 in"], ["4", "4 in"], ["6", "6 in"]],
       "default": "4",
       "help": "Nominal size of the building drain or building sewer being checked."},
      {"id": "slope", "label": "Installed slope", "type": "select",
       "options": [["0.125", "1/8 in per ft"], ["0.25", "1/4 in per ft"], ["0.5", "1/2 in per ft"]],
       "default": "0.25",
       "help": "Capacity rises with slope. Note that 1-1/2, 2 and 2-1/2 in drains have no rating at 1/8 slope because Table 704.1 requires 1/4 in per ft minimum for those sizes."},
      {"id": "dfu", "label": "Connected load", "type": "number",
       "unit": "DFU", "default": 108, "step": 1, "min": 0,
       "help": "Total drainage fixture units draining through this pipe, including anything you plan to add."}
    ],
    "outputs": [
      {"id": "capacity", "label": "Maximum capacity (Table 710.1(1))", "unit": "DFU", "decimals": 0},
      {"id": "pct_used", "label": "Capacity used", "unit": "%", "decimals": 1},
      {"id": "headroom", "label": "Headroom remaining", "unit": "DFU", "decimals": 0}
    ],
    "compute_js": "function compute(v){ var table={'1.5':[0,3,3],'2':[0,21,26],'2.5':[0,24,31],'3':[36,42,50],'4':[180,216,250],'6':[700,840,1000]}; var si=0; if(v.slope==='0.25')si=1; if(v.slope==='0.5')si=2; var cap=table[v.size][si]; var load=v.dfu; if(cap<=0){ return {capacity: 0, pct_used: 0, headroom: 0-load, verdict:'bad', verdict_text:'This size has no capacity rating at 1/8 in per ft — IPC Table 704.1 requires at least 1/4 in per ft for pipe 2-1/2 in and smaller.'}; } var pct=load/cap*100; var head=cap-load; var verd='ok',txt='Within capacity — '+head+' DFU of headroom left.'; if(pct>100){verd='bad';txt='Over capacity by '+(0-head)+' DFU. Upsize the drain, steepen the slope, or split the load.';} else if(pct>=85){verd='warn';txt='Legal but tight — between 85% and 100% of the table capacity. Leave room for future fixtures if you can.';} return {capacity: cap, pct_used: pct, headroom: head, verdict: verd, verdict_text: txt}; }",
    "formula_html": "<p>Capacity is read directly from <strong>IPC Table 710.1(1)</strong> at the pipe size and slope. Percent used = connected DFU &divide; capacity &times; 100. Headroom = capacity &minus; connected DFU. Sizes 2-1/2 in and smaller have no rating at 1/8 in per ft because <strong>Table 704.1</strong> sets their minimum slope at 1/4 in per ft.</p>",
    "example_html": "<p>A 4 in building drain at 1/4 in per ft is rated 216 DFU in Table 710.1(1). Connect 108 DFU of load and the drain is at exactly <strong>50% of capacity</strong>, with 108 DFU of headroom — enough for a substantial future addition before the drain needs attention.</p>",
    "content": {
      "intro": "Sizing a new drain is one job; checking a drain that already exists, or one already drawn on a plan, is another. This calculator answers the second question: given a pipe size, its installed slope and the DFU load connected to it, how much of the code capacity is used up and how much headroom is left? It is the tool you want before tying a new bathroom group into an older building drain, before finishing a basement on a marginal sewer, or when a plan reviewer asks what percentage of capacity a design uses. The answer comes straight from IPC Table 710.1(1), the building drain and building sewer table, with a plain verdict: comfortable, tight, or over.",
      "how": "The table rates a building drain by two things only, its diameter and its slope, because on a near-level pipe the slope is what keeps water moving fast enough to carry solids. Read across the row for your size to the column for your slope and you have the maximum DFU the code allows on that pipe. The calculator then divides your connected load by that capacity to get the percentage used, and subtracts to get headroom in DFU, which is the useful planning number: you can translate it back into fixtures, since a bathroom group is 5 to 6 DFU and a water closet is 3 to 4. Notice the empty corner of the table: sizes 2-1/2 inch and smaller are not rated at 1/8 inch per foot at all, because Table 704.1 forbids running them that flat. If you select that combination the tool tells you instead of inventing a number.",
      "inputs": "Pipe size is the nominal size of the drain being checked, not the size you wish it were; on existing work, verify it at a cleanout or exposed section rather than trusting an old plan. Slope is the installed fall per foot, and it is worth measuring honestly on existing work, because a drain installed at 1/8 that has settled to nearly level in one section performs like the flattest section, not the average. If you are between slope columns, use the flatter one; the table does not allow interpolation. The connected load is every DFU draining through that point, including fixtures you are proposing to add, which is the usual reason for running this check. Loads from the DFU calculator on this site drop straight in.",
      "rules": "The verdict bands are planning guidance layered on top of the code table: under 85 percent is shown as sound, 85 to 100 percent is legal but tight, and over 100 percent fails Table 710.1(1) outright. The code itself only draws the line at 100 percent, but designing to 99 percent leaves nothing for the fixture someone adds later, and drainage is the most expensive system in the building to upsize after the fact. This table applies to building drains and building sewers under the IPC; horizontal branches and stacks use Table 710.1(2) with different values, and UPC jurisdictions use their own tables entirely. Remember also that a building drain serving a water closet must be at least 3 inch regardless of load, and that capacity says nothing about condition: a 6 inch clay sewer at 30 percent of capacity can still be the wrong pipe to add load to if it is cracked, root-bound or back-pitched. Local amendments govern."
    },
    "faq": [
      ["My drain is at 95% of capacity. Is that a code violation?", "No. Table 710.1(1) sets a maximum, and anything at or under it complies. The warning band in this tool is practical advice, not code: at 95 percent you have almost no room for added fixtures, and any error in the load count or a section of pipe that has lost slope puts you over. If the building program might grow, upsize now while the trench or ceiling is open."],
      ["Why is there no capacity for a 2 inch drain at 1/8 slope?", "Because the code does not permit that installation. IPC Table 704.1 sets the minimum slope for pipe 2-1/2 inch and smaller at 1/4 inch per foot; small pipe laid flatter lets water outrun the solids and plugs. Table 710.1(1) therefore leaves those cells blank rather than rating a prohibited slope. If you find an existing 2 inch drain laid at 1/8, that is a defect to correct, not a rating to use."],
      ["Can I gain capacity by steepening the slope instead of upsizing?", "Often, yes, and the table shows exactly how much: a 3 inch drain gains from 36 DFU at 1/8 to 42 at 1/4 and 50 at 1/2 inch per foot. Whether you can use that gain depends on the site: steepening the upstream end means either raising the fixtures or lowering the downstream end, and the invert at the sewer connection is usually fixed. Check the available fall with the drain slope calculator before counting on it."],
      ["Does headroom in DFU tell me how many bathrooms I can add?", "Roughly, yes. Divide the headroom by the DFU of what you plan to add: a full bathroom with a 1.6 gpf water closet counts about 6 DFU counted fixture by fixture, or 5 as an IPC private bathroom group. Fifty DFU of headroom is therefore on the order of eight bathrooms of load, though the branch piping to reach the drain must be sized separately and the water closet 3-inch minimum still applies to new branches."]
    ],
    "sources": ["IPC 2021 Table 710.1(1) (building drain and building sewer maximum DFU by slope)", "IPC 2021 Table 704.1 (minimum slope of horizontal drainage pipe)"],
    "ref_table": {"caption": "IPC Table 710.1(1) — building drain maximum DFU (subset used here)", "head": ["Size (in)", "1/8 in/ft", "1/4 in/ft", "1/2 in/ft"],
      "rows": [["1-1/2", "—", "3", "3"], ["2", "—", "21", "26"], ["2-1/2", "—", "24", "31"], ["3", "36", "42", "50"], ["4", "180", "216", "250"], ["6", "700", "840", "1,000"]]},
    "tests": [
      {"in": {"size": "4", "slope": "0.25", "dfu": 108},
       "out": {"capacity": 216, "pct_used": 50, "headroom": 108}, "tol": 0.01, "note": "Table 710.1(1): 4 in at 1/4 slope = 216 DFU; 108/216 = 50%, headroom 108"},
      {"in": {"size": "3", "slope": "0.125", "dfu": 36},
       "out": {"capacity": 36, "pct_used": 100, "headroom": 0}, "tol": 0.01, "note": "3 in at 1/8 slope = 36 DFU; load equals capacity exactly"},
      {"in": {"size": "3", "slope": "0.5", "dfu": 25},
       "out": {"capacity": 50, "pct_used": 50, "headroom": 25}, "tol": 0.01, "note": "3 in at 1/2 slope = 50 DFU; 25/50 = 50%"},
      {"in": {"size": "2", "slope": "0.25", "dfu": 30},
       "out": {"capacity": 21, "headroom": -9}, "tol": 0.01, "note": "2 in at 1/4 slope = 21 DFU; a 30 DFU load is 9 DFU over capacity"},
      {"in": {"size": "6", "slope": "0.125", "dfu": 350},
       "out": {"capacity": 700, "pct_used": 50, "headroom": 350}, "tol": 0.01, "note": "6 in at 1/8 slope = 700 DFU; 350/700 = 50%"}
    ],
    "related": ["drain-pipe-sizing", "drainage-fixture-unit-calculator", "drain-slope-calculator"]
  },
  {
    "slug": "drain-slope-calculator",
    "title": "Drain Slope Calculator (Minimum Pitch and Total Fall)",
    "cluster": "drainage",
    "kind": "calculator",
    "meta": "Get the code minimum slope for a drain size under IPC Table 704.1 or UPC rules, plus total fall over any run length and the percent grade.",
    "summary": "Minimum pitch by pipe size and code, total fall over the run, and grade.",
    "inputs": [
      {"id": "size", "label": "Pipe size", "type": "select",
       "options": [["1.25", "1-1/4 in"], ["1.5", "1-1/2 in"], ["2", "2 in"], ["2.5", "2-1/2 in"], ["3", "3 in"], ["4", "4 in"], ["5", "5 in"], ["6", "6 in"], ["8", "8 in"], ["10", "10 in"], ["12", "12 in"]],
       "default": "3",
       "help": "Nominal pipe size. The minimum slope steps down as size goes up."},
      {"id": "length", "label": "Run length", "type": "number",
       "unit": "ft", "default": 40, "step": 1, "min": 0,
       "help": "Horizontal length of the run, inlet to outlet, in feet."},
      {"id": "code", "label": "Plumbing code", "type": "select",
       "options": [["ipc", "IPC"], ["upc", "UPC"]],
       "default": "ipc",
       "help": "The codes disagree at 3 inch: IPC allows 1/8 in per ft, UPC requires 1/4 in per ft. Pick the code your jurisdiction enforces."}
    ],
    "outputs": [
      {"id": "min_slope", "label": "Minimum slope", "unit": "in per ft", "decimals": 4},
      {"id": "fall_in", "label": "Total fall over the run", "unit": "inches", "decimals": 2},
      {"id": "fall_ft", "label": "Total fall over the run", "unit": "ft", "decimals": 3},
      {"id": "grade", "label": "Slope as grade", "unit": "%", "decimals": 2},
      {"id": "note", "label": "Code note", "type": "text"}
    ],
    "compute_js": "function compute(v){ var s=parseFloat(v.size); var len=v.length; var slope, note; if(v.code==='ipc'){ if(s<=2.5){slope=0.25;note='IPC Table 704.1: pipe 2-1/2 in and smaller requires 1/4 in per ft.';} else if(s<=6){slope=0.125;note='IPC Table 704.1: pipe 3 in through 6 in requires 1/8 in per ft.';} else {slope=0.0625;note='IPC Table 704.1: pipe 8 in and larger requires 1/16 in per ft.';} } else { if(s<=3){slope=0.25;note='UPC: 1/4 in per ft required. Note the split at 3 in — the UPC does not allow the 1/8 in per ft the IPC permits at this size.';} else if(s<=6){slope=0.25;note='UPC: 1/4 in per ft standard. For 4 in and larger, 1/8 in per ft is permitted where approved by the authority having jurisdiction.';} else {slope=0.125;note='UPC: 1/8 in per ft shown for 8 in and larger where approved by the authority having jurisdiction; otherwise use 1/4 in per ft.';} } var fall=slope*len; return {min_slope: slope, fall_in: fall, fall_ft: fall/12, grade: slope/12*100, note: note}; }",
    "formula_html": "<p>Minimum slope is taken from <strong>IPC Table 704.1</strong> or the UPC slope rules by pipe size. Total fall = minimum slope (in per ft) &times; run length (ft). Grade percent = slope &divide; 12 &times; 100, so 1/4 in per ft is a 2.08% grade and 1/8 in per ft is 1.04%.</p>",
    "example_html": "<p>A 3 inch drain running 40 ft: under the IPC the minimum slope is 1/8 in per ft, giving <strong>5 inches of total fall</strong>, a 1.04% grade. The identical pipe under the UPC needs 1/4 in per ft, giving <strong>10 inches of fall</strong> — the best-known disagreement between the two codes, and it decides whether many basement drains reach the sewer.</p>",
    "content": {
      "intro": "Slope is the cheapest capacity a drain has, and the one most often got wrong in the field. Too flat and solids settle out and plug the line; the code minimums exist because each pipe size needs a certain water velocity to carry what is flushed into it. This calculator gives the minimum slope for a pipe size under either the IPC or the UPC, then works out the total fall that slope produces over your run length, in inches and in feet, plus the slope expressed as a percent grade for talking to excavators and site crews who think in grade rather than inches per foot. Use it when you are checking whether a basement bathroom can reach a shallow sewer by gravity, setting a building drain in a trench, or verifying that an installed line actually meets the minimum.",
      "how": "IPC Table 704.1 sets three tiers: pipe 2-1/2 inch and smaller needs 1/4 inch per foot, 3 inch through 6 inch needs 1/8 inch per foot, and 8 inch and larger needs 1/16 inch per foot. Bigger pipe can run flatter because the same flow fills it to a shallower depth and still reaches carrying velocity. The UPC starts from a general rule of 1/4 inch per foot for horizontal drainage and holds that line at 3 inch, where the IPC has already relaxed to 1/8. For 4 inch and larger, the UPC allows 1/8 inch per foot where the authority having jurisdiction approves it, which many do for building sewers with documented fall constraints. The arithmetic after the table lookup is one multiplication: slope times length equals total fall. That total fall is the number that decides feasibility, because the outlet elevation is usually fixed by the sewer tap or septic tank inlet, and the fixtures at the top cannot move down.",
      "inputs": "Pipe size is the nominal drain size; if a run changes size along its length, check each section with its own size, because the flattest allowed section governs the layout. Run length is the horizontal distance from the highest fixture connection to the outlet, measured along the pipe, not the straight-line distance across the building. The code selector is not a formality: at 3 inch, the most common building drain size in residential work, IPC and UPC answers differ by a factor of two, and using the wrong one either fails inspection or throws away five inches of fall on a 40 foot run that you may not have. If your jurisdiction amends the model code, and many do on exactly this point, the amended number wins over anything this tool shows.",
      "rules": "Minimum slope is a floor, not a target to exceed wildly: extremely steep horizontal drains are legal, but near-vertical drops are handled as stacks, and very steep runs into a flat building drain can leave solids behind at the transition if the geometry is poor. Never run below the minimum anywhere in the run; a single bellied section at half the required slope is a defect even if the end-to-end fall averages out, because solids settle at the flat spot. These values are for gravity drainage piping only, not for vent piping (which has its own, much flatter minimums for drainage of condensate), not for storm leaders sized by rainfall tables, and not for pressurized ejector discharge lines. Where the UPC 1/8 inch option for larger pipe is used, get the approval documented before the trench is covered. Local amendments govern, and several states amend Table 704.1 directly."
    },
    "faq": [
      ["Why do IPC and UPC disagree at 3 inch?", "The IPC relaxed 3 inch pipe to 1/8 inch per foot based on flow research showing a 3 inch water closet discharge still reaches scouring velocity at that slope. The UPC kept the traditional 1/4 inch per foot for everything up through 3 inch, allowing 1/8 only for 4 inch and larger with approval. Neither is a misprint; they are different judgments by the two code bodies, which is why the first step on any job is confirming which code your permit is under."],
      ["Is more slope always better?", "Up to a point. Extra slope within reason does no harm and gives insurance against minor settling, which is why many plumbers run small pipe a bit steeper than minimum when fall is available. But slope is spent elevation: every extra inch of fall at the top of a long run is an inch you may need at the sewer connection. On tight sites, design close to the minimum and install carefully rather than burning fall early."],
      ["How do I convert inches per foot to percent grade?", "Divide the slope by 12 and multiply by 100. A quarter inch per foot is 0.25 divided by 12, or 2.08 percent; an eighth is 1.04 percent; a sixteenth is 0.52 percent. Excavation and laser-level crews usually work in percent or in hundredths of a foot per foot, so this conversion is the one to have ready when the plumbing plan meets the site plan."],
      ["My run needs more fall than I have. What are my options?", "Work through them in order: confirm the code really requires that slope for your size (the IPC/UPC difference at 3 inch settles many cases), see whether a larger pipe earns a flatter legal slope, shorten or reroute the run, raise the fixtures on a platform in a basement bath, or accept a sewage ejector and pump up to a drain that does have fall. What you cannot do is install below minimum and hope; flat drains fail slowly and expensively."]
    ],
    "sources": ["IPC 2021 Table 704.1 (slope of horizontal drainage pipe)", "UPC 2021 Sections 707 and 708 (slope of horizontal drainage piping)"],
    "ref_table": {"caption": "Minimum slope by size — where the codes agree and split", "head": ["Size", "IPC 704.1", "UPC"],
      "rows": [["1-1/4 to 2-1/2 in", "1/4 in/ft", "1/4 in/ft"], ["3 in", "1/8 in/ft", "1/4 in/ft"], ["4 to 6 in", "1/8 in/ft", "1/4 in/ft (1/8 where approved)"], ["8 in and larger", "1/16 in/ft", "1/8 in/ft where approved"]]},
    "tests": [
      {"in": {"size": "3", "length": 40, "code": "ipc"},
       "out": {"min_slope": 0.125, "fall_in": 5, "grade": 1.04}, "tol": 0.02, "note": "IPC Table 704.1: 3 in = 1/8 in/ft; 0.125 x 40 ft = 5 in fall; 0.125/12 = 1.04% grade"},
      {"in": {"size": "3", "length": 40, "code": "upc"},
       "out": {"min_slope": 0.25, "fall_in": 10, "grade": 2.08}, "tol": 0.02, "note": "UPC requires 1/4 in/ft at 3 in (no 1/8 allowance); 0.25 x 40 = 10 in fall"},
      {"in": {"size": "2", "length": 20, "code": "ipc"},
       "out": {"min_slope": 0.25, "fall_in": 5}, "tol": 0.02, "note": "IPC Table 704.1: 2 in (2-1/2 and smaller tier) = 1/4 in/ft; 0.25 x 20 = 5 in"},
      {"in": {"size": "8", "length": 32, "code": "ipc"},
       "out": {"min_slope": 0.0625, "fall_in": 2}, "tol": 0.02, "note": "IPC Table 704.1: 8 in and larger = 1/16 in/ft; 0.0625 x 32 = 2 in"},
      {"in": {"size": "8", "length": 24, "code": "upc"},
       "out": {"min_slope": 0.125, "fall_in": 3}, "tol": 0.02, "note": "UPC: 8 in at 1/8 in/ft where approved; 0.125 x 24 = 3 in"}
    ],
    "related": ["drain-pipe-sizing", "building-drain-capacity", "trap-arm-length"]
  },
  {
    "slug": "vent-sizing",
    "title": "Vent Sizing Calculator (Stack Vents and Individual Vents)",
    "cluster": "drainage",
    "kind": "calculator",
    "meta": "Size a stack vent or vent stack from IPC Table 906.1, or an individual and branch vent by the half-diameter rule and the 40 ft upsize rule.",
    "summary": "Minimum vent size for stacks and for individual or branch vents.",
    "inputs": [
      {"id": "mode", "label": "Vent type", "type": "select",
       "options": [["stack", "Stack vent / vent stack (Table 906.1)"], ["individual", "Individual or branch vent (half-diameter rule)"]],
       "default": "stack",
       "help": "Stack vents and vent stacks are sized by DFU and developed length. Individual and branch vents follow the simpler half-diameter rule."},
      {"id": "stack_size", "label": "Soil or waste stack size (stack mode)", "type": "select",
       "options": [["1.25", "1-1/4 in"], ["1.5", "1-1/2 in"], ["2", "2 in"], ["2.5", "2-1/2 in"], ["3", "3 in"]],
       "default": "3",
       "help": "Diameter of the stack being vented. This tool carries the Table 906.1 rows for stacks up to 3 inch."},
      {"id": "dfu", "label": "DFU drained by the stack (stack mode)", "type": "number",
       "unit": "DFU", "default": 20, "step": 1, "min": 0,
       "help": "Total drainage fixture units the stack carries. The table has fixed DFU rows; the tool uses the first row that covers your load."},
      {"id": "drain_size", "label": "Drain size served (individual mode)", "type": "select",
       "options": [["1.25", "1-1/4 in"], ["1.5", "1-1/2 in"], ["2", "2 in"], ["2.5", "2-1/2 in"], ["3", "3 in"], ["4", "4 in"]],
       "default": "2",
       "help": "Size of the fixture drain or branch the vent protects."},
      {"id": "length", "label": "Vent developed length", "type": "number",
       "unit": "ft", "default": 60, "step": 1, "min": 0,
       "help": "Length of vent pipe from the connection to the drain up to where it joins a larger vent or reaches open air, measured along the pipe including fitting allowances."}
    ],
    "outputs": [
      {"id": "vent_size", "label": "Minimum vent size", "type": "text"},
      {"id": "row_dfu", "label": "Table row DFU used (stack mode)", "unit": "DFU", "decimals": 0},
      {"id": "max_length", "label": "Maximum length allowed for chosen vent", "unit": "ft", "decimals": 0},
      {"id": "detail", "label": "How the size was picked", "type": "text"}
    ],
    "compute_js": "function compute(v){ function nm(x){ var m={'1.25':'1-1/4 in','1.5':'1-1/2 in','2':'2 in','2.5':'2-1/2 in','3':'3 in','4':'4 in'}; return m[String(x)]||String(x)+' in'; } var len=v.length; if(v.mode==='individual'){ var nom=[1.25,1.5,2,2.5,3,4]; var d=parseFloat(v.drain_size); var base=d/2; if(base<1.25)base=1.25; var idx=0; for(var i=0;i<nom.length;i++){ if(nom[i]>=base){idx=i;break;} idx=i; } var up=len>40; if(up&&idx<nom.length-1)idx++; return {vent_size: nm(nom[idx]), row_dfu: 0, max_length: 0, detail: 'Half of the '+nm(d)+' drain is '+(d/2)+' in, so the vent starts at '+nm(nom[up?idx-1:idx])+' under IPC 906.2 (never less than 1-1/4 in). '+(up?'Developed length is over 40 ft, so the vent increases one nominal size for the entire run: '+nm(nom[idx])+'.':'Developed length is 40 ft or less, so no upsize applies.'), verdict:'ok', verdict_text:'Individual/branch vent sized by the IPC 906.2 half-diameter rule.'}; } var rows=[[1.25,2,{'1.25':30}],[1.5,8,{'1.25':50,'1.5':150}],[1.5,10,{'1.25':30,'1.5':100,'2':300}],[2,12,{'1.5':30,'2':75,'2.5':200,'3':300}],[2,20,{'1.25':26,'1.5':50,'2':150,'2.5':300}],[2.5,42,{'1.25':26,'1.5':30,'2':100,'2.5':300}],[3,10,{'1.25':42,'1.5':150,'2':360,'2.5':1040}],[3,21,{'1.5':32,'2':110,'2.5':270,'3':810}],[3,102,{'1.5':25,'2':86,'2.5':210,'3':620}]]; var ss=parseFloat(v.stack_size); var row=null; for(var r=0;r<rows.length;r++){ if(rows[r][0]===ss&&rows[r][1]>=v.dfu){row=rows[r];break;} } if(!row){ return {vent_size:'Exceeds this subset table', row_dfu: 0, max_length: 0, detail:'Your DFU load is above the largest Table 906.1 row carried here for a '+nm(ss)+' stack. Consult the full IPC Table 906.1 for the larger rows.', verdict:'bad', verdict_text:'Load exceeds the subset table. Use the full IPC Table 906.1.'}; } var keys=[]; for(var k in row[2])keys.push(parseFloat(k)); keys.sort(function(a,b){return a-b;}); for(var j=0;j<keys.length;j++){ var vs=keys[j]; if(vs<ss/2||vs<1.25)continue; if(row[2][String(vs)]>=len){ return {vent_size: nm(vs), row_dfu: row[1], max_length: row[2][String(vs)], detail:'Table 906.1 row for a '+nm(ss)+' stack at '+row[1]+' DFU: a '+nm(vs)+' vent is allowed up to '+row[2][String(vs)]+' ft of developed length, covering your '+len+' ft.', verdict:'ok', verdict_text:nm(vs)+' vent covers '+len+' ft of developed length at the '+row[1]+' DFU row.'}; } } return {vent_size:'No vent in this row reaches that length', row_dfu: row[1], max_length: 0, detail:'At the '+row[1]+' DFU row for a '+nm(ss)+' stack, even the largest listed vent is too short for '+len+' ft. Consult the full IPC Table 906.1 or shorten the vent run.', verdict:'bad', verdict_text:'Developed length exceeds every vent in this table row.'}; }",
    "formula_html": "<p>Stack vents and vent stacks: <strong>IPC Table 906.1</strong> — find the row for the stack size at or above your DFU load, then read across to the smallest vent diameter whose maximum developed length covers your vent run. The table rows are fixed; the code does not allow interpolation between them. Individual and branch vents: <strong>IPC Section 906.2</strong> — vent diameter at least one-half the drain diameter, never less than 1-1/4 in, and one nominal size larger for the entire run when the developed length exceeds 40 ft.</p>",
    "example_html": "<p>A 3 inch stack draining 20 DFU with a 60 ft vent run: the first 3 inch row covering 20 DFU is the 21 DFU row of Table 906.1. On that row a 1-1/2 inch vent is only good for 32 ft, but a <strong>2 inch vent is allowed 110 ft</strong>, so 2 inch is the minimum vent. Separately, a single 2 inch fixture drain vented 50 ft away needs a 1-1/4 inch vent by the half rule, bumped to <strong>1-1/2 inch</strong> because the run exceeds 40 ft.</p>",
    "content": {
      "intro": "Vents protect trap seals. Every time water rushes down a stack it pushes air ahead of it and pulls air behind it, and without a vent path those pressure swings siphon or blow the water out of traps, letting sewer gas into the building. This calculator sizes the two vent types residential and light commercial work uses most: the stack vent or vent stack that tops off a soil or waste stack, sized from IPC Table 906.1 by stack size, DFU load and developed length; and the individual or branch vent serving a fixture or a small group, sized by the half-diameter rule with its 40 foot upsize. Pick the mode, enter the numbers you have, and the tool returns the minimum vent size plus the table row or rule it came from, so the answer can be checked against the code book in seconds.",
      "how": "Table 906.1 is a lookup, not a formula. Its rows are fixed combinations of stack size and total DFU; you find the first row for your stack whose DFU rating covers your load, then read across the vent diameters to find the longest developed length each vent size can handle at that load. A bigger vent is allowed to run farther because air moves through it with less friction, so length and diameter trade against each other along the row. There is no interpolation: a load of 21 DFU on a 3 inch stack uses the 21 DFU row even if your actual count is 13, and a 60 foot run uses the first vent whose length column reaches 60. The individual vent rule is simpler arithmetic. The vent must be at least half the diameter of the drain it serves and never smaller than 1-1/4 inch; then, because long small vents choke airflow, any developed length over 40 feet bumps the whole run up one nominal size.",
      "inputs": "Mode selects which code path runs, and the unused mode's fields are simply ignored, so you only need to fill in the half of the form that matches your vent. In stack mode, the stack size and the total DFU drained by that stack pick the table row, and developed length picks the vent column. Developed length is measured along the pipe from where the vent connects to the drainage system to where it joins a larger vent or terminates outdoors, and it should include an allowance for fittings, which add resistance just as they do in water piping. In individual mode, the drain size is the fixture drain or branch being vented, and the same developed length input drives the 40 foot rule. When a vent connects several fixtures as a branch vent, size it for the largest drain it serves and measure to the farthest fixture connection.",
      "rules": "This tool carries the Table 906.1 rows for stacks up to 3 inch and up to the DFU rows shown; larger stacks and loads exist in the full table and must be sized from the published table itself, which the tool tells you when your inputs run off its subset. A vent can never be smaller than half the stack or drain it serves, and 1-1/4 inch is the absolute floor for any vent. Wet venting, circuit venting and combination waste-and-vent systems follow their own sections of Chapter 9 with their own sizing rules and are outside what this calculator covers. UPC jurisdictions size vents from UPC Table 703.2 and related sections, which use a different structure of fixture units and lengths, so these results are for IPC work. Termination rules, distances from openings, and frost closure upsizing in cold climates are separate requirements that still apply to whatever size this tool returns. Local amendments govern."
    },
    "faq": [
      ["What is developed length and how do I measure it?", "It is the length of the vent measured along the centerline of the pipe and fittings, from the point where the vent leaves the drainage system to the point where it connects to a larger vent, a vent stack, or open air. Add the straight runs and a reasonable allowance for elbows. It is the friction length the air actually experiences, which is why the table limits it: an undersized vent that is too long cannot pass air fast enough to protect the traps at peak discharge."],
      ["Why does the table jump from one DFU row to the next with nothing between?", "Table 906.1 was built from tested stack loadings, and the published rows are the tested combinations. The code treats them as fixed steps, so a 3 inch stack at 22 DFU does not interpolate; it moves up to the 102 DFU row, where the allowed vent lengths are shorter because the air demand is higher. That step behavior is also why trimming a few DFU off a stack, by moving one bathroom to another stack, sometimes buys a much smaller vent."],
      ["When does the 40 foot upsize apply?", "On individual and branch vents sized by Section 906.2: if the developed length of the vent exceeds 40 feet, the vent must be one nominal size larger than the half-diameter rule gives, for the entire run, not just the part past 40 feet. A 2 inch drain needs a 1-1/4 inch vent at 30 feet but a 1-1/2 inch vent at 50 feet. The rule does not apply to stack vents, which are governed by the length columns of Table 906.1 instead."],
      ["Can a vent ever be smaller than the drain it serves?", "Yes, and it usually is. Air is far less dense than water, so a vent half the drain's diameter moves all the air the drain can displace. What a vent cannot be is smaller than half the drain diameter, or smaller than 1-1/4 inch under any circumstances. The exception mindset runs the other way: vents through a roof in freezing climates are often upsized at the termination to stop frost from closing them, which is a local-climate requirement on top of the sizing rules."]
    ],
    "sources": ["IPC 2021 Table 906.1 (size and developed length of stack vents and vent stacks)", "IPC 2021 Section 906.2 (size of individual and branch vents; 40 ft upsize rule)"],
    "ref_table": {"caption": "IPC Table 906.1 excerpts used by this calculator (3 in stack rows)", "head": ["Stack", "Row DFU", "Vent sizes and max lengths (ft)"],
      "rows": [["3 in", "10", "1-1/4: 42 · 1-1/2: 150 · 2: 360 · 2-1/2: 1,040"], ["3 in", "21", "1-1/2: 32 · 2: 110 · 2-1/2: 270 · 3: 810"], ["3 in", "102", "1-1/2: 25 · 2: 86 · 2-1/2: 210 · 3: 620"]]},
    "tests": [
      {"in": {"mode": "stack", "stack_size": "3", "dfu": 20, "drain_size": "2", "length": 60},
       "out": {"row_dfu": 21, "max_length": 110}, "tol": 0.01, "note": "Table 906.1: 3 in stack, 21 DFU row (first covering 20); 1-1/2 in vent only 32 ft, so 2 in vent at 110 ft governs"},
      {"in": {"mode": "individual", "stack_size": "3", "dfu": 0, "drain_size": "2", "length": 30},
       "out": {"vent_size": "1-1/4 in"}, "tol": 0.01, "note": "IPC 906.2: half of 2 in = 1 in, minimum 1-1/4 in applies; 30 ft is under the 40 ft upsize trigger"},
      {"in": {"mode": "individual", "stack_size": "3", "dfu": 0, "drain_size": "2", "length": 50},
       "out": {"vent_size": "1-1/2 in"}, "tol": 0.01, "note": "Same vent at 50 ft developed length exceeds 40 ft, so one nominal size up: 1-1/2 in"},
      {"in": {"mode": "stack", "stack_size": "1.5", "dfu": 8, "drain_size": "2", "length": 40},
       "out": {"row_dfu": 8, "max_length": 50}, "tol": 0.01, "note": "Table 906.1: 1-1/2 in stack, 8 DFU row; 1-1/4 in vent allowed 50 ft, covering 40 ft"},
      {"in": {"mode": "stack", "stack_size": "2", "dfu": 15, "drain_size": "2", "length": 100},
       "out": {"row_dfu": 20, "max_length": 150}, "tol": 0.01, "note": "2 in stack: 12 DFU row too small, 20 DFU row governs; 1-1/2 in vent only 50 ft, so 2 in vent at 150 ft"}
    ],
    "related": ["drainage-fixture-unit-calculator", "drain-pipe-sizing", "trap-arm-length"]
  },
  {
    "slug": "trap-arm-length",
    "title": "Trap Arm Length Calculator (Trap-to-Vent Distance)",
    "cluster": "drainage",
    "kind": "calculator",
    "meta": "Maximum trap arm length by trap size under IPC Table 909.1 or UPC Table 1002.2 at 1/4 in per ft, with the fall over the arm checked against your layout.",
    "summary": "How far a trap can sit from its vent under IPC or UPC, and the fall involved.",
    "inputs": [
      {"id": "trap_size", "label": "Trap size", "type": "select",
       "options": [["1.25", "1-1/4 in"], ["1.5", "1-1/2 in"], ["2", "2 in"], ["3", "3 in"], ["4", "4 in"]],
       "default": "1.5",
       "help": "Size of the fixture trap and its trap arm. The two codes allow noticeably different distances for the same size."},
      {"id": "code", "label": "Plumbing code", "type": "select",
       "options": [["ipc", "IPC (Table 909.1)"], ["upc", "UPC (Table 1002.2)"]],
       "default": "ipc",
       "help": "UPC distances are shorter across the board. A layout legal under the IPC can fail under the UPC."},
      {"id": "actual", "label": "Your trap arm length", "type": "number",
       "unit": "ft", "default": 4, "step": 0.5, "min": 0,
       "help": "Distance from the trap weir to the vent connection, measured along the arm at the standard 1/4 in per ft slope."}
    ],
    "outputs": [
      {"id": "max_ft", "label": "Maximum allowed trap arm", "unit": "ft", "decimals": 1},
      {"id": "fall_actual", "label": "Fall over your arm (at 1/4 in/ft)", "unit": "inches", "decimals": 2},
      {"id": "fall_max", "label": "Fall over the maximum arm", "unit": "inches", "decimals": 2}
    ],
    "compute_js": "function compute(v){ var ipc={'1.25':5,'1.5':6,'2':8,'3':12,'4':16}; var upc={'1.25':3.5,'1.5':5,'2':6,'3':8,'4':10}; var mx=(v.code==='ipc'?ipc:upc)[v.trap_size]; var fa=v.actual*0.25; var fm=mx*0.25; var d=parseFloat(v.trap_size); var verd='ok',txt='Within the limit: your '+v.actual+' ft arm is inside the '+mx+' ft maximum for this trap size and code.'; if(v.actual>mx){verd='bad';txt='Too far: your '+v.actual+' ft arm exceeds the '+mx+' ft maximum. Move the vent closer, wet vent, or reconfigure the drain.';} else if(v.actual>=mx*0.9){verd='warn';txt='Legal but close to the '+mx+' ft limit. Leave yourself installation tolerance if you can.';} txt+=' Fall over the maximum arm is '+fm+' in against a pipe diameter of '+d+' in; the table distance, not the fall, is the binding limit.'; return {max_ft: mx, fall_actual: fa, fall_max: fm, verdict: verd, verdict_text: txt}; }",
    "formula_html": "<p>Maximum distance from trap weir to vent is read from <strong>IPC Table 909.1</strong> or <strong>UPC Table 1002.2</strong> at a trap arm slope of 1/4 in per ft. Fall over any arm = length (ft) &times; 0.25 in. A long-standing rule of thumb behind the tables is that the fall over the arm should not exceed one pipe diameter, because past that point the arm can act as an S-trap and self-siphon; the published table distance is the binding limit either way.</p>",
    "example_html": "<p>A 1-1/2 inch lavatory trap arm: the IPC allows <strong>6 ft</strong> to the vent, the UPC allows <strong>5 ft</strong>. At 1/4 in per ft, the IPC maximum arm falls 1.5 inches over its length — exactly one pipe diameter — which is the geometric logic the table is built on.</p>",
    "content": {
      "intro": "The trap arm is the short piece of pipe between a fixture trap and its vent connection, and its length is one of the most inspected dimensions in rough-in plumbing. Too long, and the slug of water leaving the fixture can siphon the trap dry or the arm can fail to scour itself; the vent has to be close enough to admit air the moment the fixture discharges. This calculator gives the maximum trap-to-vent distance for each trap size under both the IPC and the UPC, then checks your actual arm length against it and reports the fall over your arm and over the maximum arm at the standard quarter-inch-per-foot slope. It is built for the layout stage, when moving a vent a few inches on paper is still free.",
      "how": "Both codes publish the limit as a table indexed by trap size, at a fixed arm slope of 1/4 inch per foot. IPC Table 909.1 allows 5 ft for 1-1/4 inch, 6 ft for 1-1/2, 8 ft for 2 inch, 12 ft for 3 inch and 16 ft for 4 inch. UPC Table 1002.2 is stricter at every size: 3 ft 6 in, 5 ft, 6 ft, 8 ft and 10 ft for the same sizes. The geometry behind the numbers is the one-diameter rule: a trap arm sloped at a quarter inch per foot drops one full pipe diameter over a run of four times its diameter in feet, and past roughly that distance the arm starts behaving like an S-trap leg, where a full-bore slug of water can pull the trap seal after it. Some table entries sit right at that fall and a few sit beyond it, which is why the honest statement is that the published table distance governs, with the fall figure reported here so you can see how your layout compares.",
      "inputs": "Trap size is the size of the trap and arm, which usually matches the fixture drain: 1-1/4 inch for many lavatories, 1-1/2 for tubs, showers and kitchen sinks, 2 inch and up for larger fixtures and groups. The code selector matters more than usual here because the UPC takes roughly two-thirds of the IPC distance at most sizes; a bathroom laid out to IPC distances will fail a UPC inspection at almost every fixture. Your arm length is measured from the trap weir, the high point inside the trap where water spills over toward the drain, along the arm to the point where the vent connection opens into the arm. Measure along the pipe, including the sweep of the fitting leaving the trap, not as a straight wall-to-wall dimension, and keep the arm at a uniform quarter inch per foot; a steeper arm shortens the legal distance in practice because the fall, not just the tape measurement, is what the geometry cares about.",
      "rules": "The table distance is a maximum with no rounding in your favor: 6 ft 1 in fails where 6 ft passes, and inspectors measure it. The trap arm must also be graded at the slope the table assumes; an arm run flatter than a quarter inch per foot does not earn extra length, it just adds a code violation on top. A trap arm cannot change direction more than the code allows or drop vertically before the vent, and fixtures like water closets follow their own venting rules through the stack and branch rather than this table. If your layout cannot reach a vent within the limit, the standard fixes are moving the vent, wet venting through an adjacent fixture where the code permits it, or using an approved alternative the local code recognizes. UPC and IPC numbers must never be mixed on the same permit. Local amendments govern, and some jurisdictions amend these tables directly."
    },
    "faq": [
      ["Why is the UPC so much stricter than the IPC here?", "The UPC kept the older, more conservative trap-to-vent distances, while the IPC lengthened its table based on later trap-seal research. Both protect the same 2 to 4 inch trap seal; they disagree on how much margin is prudent. In practice it means a UPC layout needs vents noticeably closer to fixtures, which is one reason UPC rough-ins often show more individual vents run in the wall."],
      ["What actually goes wrong if the arm is too long?", "When the fixture discharges, the water fills the arm and acts like a piston. If the vent is too far away, the pressure drop behind the slug pulls on the trap seal and can siphon enough water out to break it, especially at the end of a long discharge like a draining tub. The symptom is a gurgling trap and sewer odor after use. The distance limit keeps the vent close enough to break that suction before the seal is harmed."],
      ["Does the one-pipe-diameter fall rule override the table?", "No. The table distance is the enforceable limit, and the fall rule is the reasoning behind most of its entries. You will notice the arithmetic: a 1-1/2 inch arm at 6 ft falls exactly 1.5 inches, one diameter, while a 3 inch IPC arm at 12 ft falls 3 inches, also one diameter. Where a table value and the rule of thumb seem to conflict, follow the table for the permit and treat the fall number as a design sanity check."],
      ["Can I measure from the fixture instead of the trap weir?", "The legal measurement starts at the trap weir, which sits inside the trap roughly below the fixture outlet. Measuring from the fixture tailpiece adds the drop through the trap itself and overstates your arm, which can push a borderline layout over the limit on paper even when the actual arm complies, or the reverse if you estimate carelessly. On a remodel with an existing trap location, measure the arm you can see and add the trap's internal allowance conservatively."]
    ],
    "sources": ["IPC 2021 Table 909.1 (maximum distance of fixture trap from vent)", "UPC 2021 Table 1002.2 (horizontal length of trap arms)"],
    "ref_table": {"caption": "Maximum trap arm length at 1/4 in per ft slope", "head": ["Trap size", "IPC 909.1", "UPC 1002.2"],
      "rows": [["1-1/4 in", "5 ft", "3 ft 6 in"], ["1-1/2 in", "6 ft", "5 ft"], ["2 in", "8 ft", "6 ft"], ["3 in", "12 ft", "8 ft"], ["4 in", "16 ft", "10 ft"]]},
    "tests": [
      {"in": {"trap_size": "1.5", "code": "ipc", "actual": 6},
       "out": {"max_ft": 6, "fall_actual": 1.5, "fall_max": 1.5}, "tol": 0.01, "note": "IPC Table 909.1: 1-1/2 in trap max 6 ft; fall 6 x 0.25 = 1.5 in, exactly one pipe diameter"},
      {"in": {"trap_size": "1.5", "code": "upc", "actual": 4},
       "out": {"max_ft": 5, "fall_actual": 1, "fall_max": 1.25}, "tol": 0.01, "note": "UPC Table 1002.2: 1-1/2 in trap max 5 ft; fall over 4 ft arm = 1 in, over max = 1.25 in"},
      {"in": {"trap_size": "2", "code": "ipc", "actual": 10},
       "out": {"max_ft": 8, "fall_actual": 2.5}, "tol": 0.01, "note": "IPC 2 in trap max 8 ft, so a 10 ft arm fails; fall over the actual arm = 2.5 in"},
      {"in": {"trap_size": "1.25", "code": "upc", "actual": 3.5},
       "out": {"max_ft": 3.5, "fall_max": 0.875}, "tol": 0.01, "note": "UPC Table 1002.2: 1-1/4 in trap max 3 ft 6 in; fall at max = 3.5 x 0.25 = 0.875 in"},
      {"in": {"trap_size": "4", "code": "ipc", "actual": 12},
       "out": {"max_ft": 16, "fall_actual": 3, "fall_max": 4}, "tol": 0.01, "note": "IPC 4 in trap max 16 ft; fall over 12 ft = 3 in, over the 16 ft max = 4 in"}
    ],
    "related": ["vent-sizing", "drain-slope-calculator", "drain-pipe-sizing"]
  },
  {
    "slug": "septic-tank-sizing",
    "title": "Septic Tank Sizing Calculator (by Bedrooms)",
    "cluster": "drainage",
    "kind": "calculator",
    "meta": "Widely published minimum septic tank sizes by bedroom count, the common 150 gpd per bedroom design flow, and the next standard tank size up.",
    "summary": "Minimum septic tank gallons by bedrooms, design flow, and standard tank pick.",
    "inputs": [
      {"id": "bedrooms", "label": "Bedrooms", "type": "select",
       "options": [["1", "1"], ["2", "2"], ["3", "3"], ["4", "4"], ["5", "5"], ["6", "6"], ["7", "7"]],
       "default": "3",
       "help": "Bedroom count is the standard sizing basis because it tracks the home's likely occupancy and resale size better than current headcount."},
      {"id": "disposal", "label": "Garbage disposal (food waste grinder)?", "type": "select",
       "options": [["no", "No"], ["yes", "Yes"]],
       "default": "no",
       "help": "Many jurisdictions require extra tank capacity when a garbage disposal feeds the tank, because ground food adds solids load. This tool steps the recommendation one standard size up."}
    ],
    "outputs": [
      {"id": "min_gal", "label": "Published minimum tank size", "unit": "gal", "decimals": 0},
      {"id": "design_flow", "label": "Design flow (150 gpd per bedroom)", "unit": "gpd", "decimals": 0},
      {"id": "recommended", "label": "Recommended standard tank size", "unit": "gal", "decimals": 0}
    ],
    "compute_js": "function compute(v){ var mins={'1':750,'2':750,'3':1000,'4':1200,'5':1425,'6':1650,'7':1900}; var std=[750,1000,1250,1500,1750,2000,2500]; var br=parseInt(v.bedrooms,10); var mn=mins[v.bedrooms]; var flow=150*br; var rec=2500; var i; if(v.disposal==='yes'){ for(i=0;i<std.length;i++){ if(std[i]>mn){rec=std[i];break;} rec=2500; } return {min_gal: mn, design_flow: flow, recommended: rec, verdict:'warn', verdict_text:'Garbage disposal fitted: many jurisdictions require extra capacity, so the recommendation steps up to the next standard size above the '+mn+' gal minimum. Confirm the local rule before ordering.'}; } for(i=0;i<std.length;i++){ if(std[i]>=mn){rec=std[i];break;} } return {min_gal: mn, design_flow: flow, recommended: rec, verdict:'ok', verdict_text:'Standard manufactured size at or above the published minimum for '+br+' bedrooms.'}; }",
    "formula_html": "<p>Minimum tank size is read from the widely published bedroom table (1–2 bedrooms: 750 gal; 3: 1,000; 4: 1,200; 5: 1,425; 6: 1,650; 7: 1,900, plus about 250 gal per additional bedroom). Design flow = bedrooms &times; 150 gallons per day, the common design figure behind the table. Recommended size = the smallest standard manufactured tank (750, 1,000, 1,250, 1,500, 1,750, 2,000, 2,500 gal) at or above the minimum, stepped one size up when a garbage disposal is fitted.</p>",
    "example_html": "<p>A 3-bedroom home with no garbage disposal: published minimum <strong>1,000 gal</strong>, design flow 3 &times; 150 = <strong>450 gpd</strong>, and the recommended standard tank is 1,000 gal. A 4-bedroom home with a disposal: minimum 1,200 gal, and the recommendation steps up to the next standard size, <strong>1,250 gal</strong>.</p>",
    "content": {
      "intro": "A septic tank is sized mainly by one number: how many bedrooms the house has. That surprises people, who expect the count of bathrooms or residents to rule, but bedrooms are the sizing basis in nearly every state code because they measure the house's potential occupancy, which is what the system must handle for whoever lives there next. This calculator applies the widely published minimum tank table by bedroom count, shows the design wastewater flow behind it at the common figure of 150 gallons per day per bedroom, and then translates the minimum into an actual manufactured tank size you can order, including the common step-up when a garbage disposal feeds the tank. It is a planning tool for replacements, additions and early design conversations, not a substitute for the permitted design your state and county require.",
      "how": "The bedroom table is built on retention time. A tank must hold roughly two to three days of wastewater flow so solids can settle into a sludge layer, grease can float into a scum layer, and the relatively clear middle layer can flow out to the drainfield without carrying solids with it. At the standard design figure of 150 gallons per day per bedroom, a 3-bedroom home is designed for 450 gallons a day, and its 1,000 gallon minimum tank provides a little over two days of retention at full design flow. The published minimums climb in steps: 750 gallons covers one and two bedrooms, then 1,000, 1,200, 1,425, 1,650 and 1,900 for three through seven bedrooms, with about 250 gallons added per bedroom beyond that. Because tanks are manufactured in standard sizes that do not exactly match the table, the recommendation rounds up to the smallest standard size that meets the minimum, which is the size a health department will actually expect to see on the permit.",
      "inputs": "Bedrooms means rooms that count as bedrooms under your local health code, which is usually any room that could serve as one: a den with a closet and a door often counts whether or not anyone sleeps in it today, and that determination belongs to the local sanitarian, not to this tool. Count the house as it will exist after any addition, because adding a bedroom to a house on an existing tank is one of the most common triggers for a required system upgrade. The garbage disposal question reflects a real rule in many jurisdictions: ground food waste adds a heavy solids and grease load, so the code either requires a percentage increase in tank capacity or simply the next size up. This tool applies the next-standard-size step-up and labels it as a common requirement rather than a universal one, because the exact treatment varies by state and county.",
      "rules": "State and county onsite wastewater rules govern septic sizing, and they vary more than almost any other part of plumbing: some states set their own bedroom tables, minimum tank sizes of 1,000 gallons regardless of bedrooms, two-compartment requirements, effluent filter rules, and separate sizing for the drainfield based on soil testing. This table is the widely published minimum used in EPA guidance and many state codes; treat it as the floor for planning, never as the design. The tank is also only half the system: the drainfield is sized from soil percolation or texture analysis and the same design flow, and an undersized or failed drainfield is not cured by a bigger tank. Homes with high water use features, large soaking tubs drained daily, water treatment backwash routed to the tank, or a home business can all push a design above the bedroom table. Get the permitted design from your local health department before buying a tank, and have the existing system located and evaluated before assuming any part of it can be reused."
    },
    "faq": [
      ["Why bedrooms instead of bathrooms or people?", "Because the system has to serve the house, not the current occupants. A 4-bedroom house sold to a family of six must not overwhelm a tank sized for the couple who lived there before. Bedrooms are also fixed on the property record and easy for a health department to verify, while headcount changes constantly. Bathrooms matter indirectly, since bedroom count and bathroom count usually grow together, but the published tables key on bedrooms."],
      ["Does a garbage disposal really change the tank size?", "In many jurisdictions, yes. A disposal can increase the solids load to the tank substantially, filling the sludge layer faster and sending more grease toward the drainfield. Common responses in state and county rules are a 50 percent capacity increase or stepping up one standard tank size; this tool applies the size step and says so. If your jurisdiction has the percentage rule, its number governs, so confirm locally before ordering the tank."],
      ["Is a bigger tank always safer?", "Within reason, extra retention time is genuinely helpful: solids settle better and the drainfield sees cleaner effluent. But oversizing has limits. A much larger tank costs more, needs a bigger hole, and in cold climates with very low actual flow can run cool and digest poorly. The standard advice is to meet the code minimum for the bedroom count, take the next standard size when it is close or a disposal is fitted, and spend remaining budget on the drainfield and an effluent filter instead."],
      ["My house has more than 7 bedrooms. How do I size it?", "Extend the table: the published pattern adds about 250 gallons of minimum capacity per additional bedroom beyond the listed rows, and design flow keeps climbing at 150 gallons per day per bedroom. At that scale, though, many jurisdictions treat the system as a large or commercial design with engineered plans, possibly multiple tanks in series, so use the extension only for early budgeting and get a designer involved before permitting."]
    ],
    "sources": ["US EPA Onsite Wastewater Treatment Systems guidance (minimum tank sizes by bedroom count)", "Common state onsite sewage codes publishing the 750–1,900 gal bedroom table and 150 gpd per bedroom design flow"],
    "ref_table": {"caption": "Published minimum septic tank size by bedrooms", "head": ["Bedrooms", "Minimum tank (gal)", "Design flow (gpd)"],
      "rows": [["1–2", "750", "150–300"], ["3", "1,000", "450"], ["4", "1,200", "600"], ["5", "1,425", "750"], ["6", "1,650", "900"], ["7", "1,900", "1,050"]]},
    "tests": [
      {"in": {"bedrooms": "3", "disposal": "no"},
       "out": {"min_gal": 1000, "design_flow": 450, "recommended": 1000}, "tol": 0.01, "note": "Published table: 3 BR minimum 1,000 gal; flow 3 x 150 = 450 gpd; standard size 1,000 meets it exactly"},
      {"in": {"bedrooms": "4", "disposal": "yes"},
       "out": {"min_gal": 1200, "design_flow": 600, "recommended": 1250}, "tol": 0.01, "note": "4 BR minimum 1,200 gal; with disposal the recommendation steps to the next standard size, 1,250 gal"},
      {"in": {"bedrooms": "2", "disposal": "no"},
       "out": {"min_gal": 750, "design_flow": 300, "recommended": 750}, "tol": 0.01, "note": "1-2 BR row of the published table: 750 gal minimum; flow 2 x 150 = 300 gpd"},
      {"in": {"bedrooms": "5", "disposal": "no"},
       "out": {"min_gal": 1425, "design_flow": 750, "recommended": 1500}, "tol": 0.01, "note": "5 BR minimum 1,425 gal; smallest standard size at or above is 1,500 gal"},
      {"in": {"bedrooms": "6", "disposal": "yes"},
       "out": {"min_gal": 1650, "design_flow": 900, "recommended": 1750}, "tol": 0.01, "note": "6 BR minimum 1,650 gal; disposal step-up gives next standard size above the minimum, 1,750 gal"}
    ],
    "related": ["drain-pipe-sizing", "drain-slope-calculator", "building-drain-capacity"]
  },
  {
    "slug": "grease-interceptor-sizing",
    "title": "Grease Interceptor Sizing Calculator (Sink Flow and DFU Methods)",
    "cluster": "drainage",
    "kind": "calculator",
    "meta": "Size a hydromechanical grease interceptor two ways: from sink volume and drain time (PDI G 101 style) or from DFU using the UPC sizing table.",
    "summary": "Pick a rated grease interceptor from sink dimensions or from a DFU count.",
    "inputs": [
      {"id": "method", "label": "Sizing method", "type": "select",
       "options": [["sink", "Method A — sink volume and drain time"], ["dfu", "Method B — drainage fixture units (UPC table)"]],
       "default": "sink",
       "help": "Method A suits a known sink or group of sinks. Method B suits a whole kitchen line counted in DFU. Your local code may mandate one method."},
      {"id": "length", "label": "Sink compartment length (Method A)", "type": "number",
       "unit": "inches", "default": 16, "step": 0.5, "min": 0, "help": "Inside length of one compartment, in inches."},
      {"id": "width", "label": "Sink compartment width (Method A)", "type": "number",
       "unit": "inches", "default": 14, "step": 0.5, "min": 0, "help": "Inside width of one compartment, in inches."},
      {"id": "height", "label": "Sink compartment water depth (Method A)", "type": "number",
       "unit": "inches", "default": 10, "step": 0.5, "min": 0, "help": "Depth of water the compartment actually holds, usually a little less than the full bowl depth."},
      {"id": "compartments", "label": "Number of compartments (Method A)", "type": "number",
       "unit": "count", "default": 1, "step": 1, "min": 0, "help": "Total compartments that can drain through the interceptor at the same time."},
      {"id": "drain_period", "label": "Drain period (Method A)", "type": "select",
       "options": [["1", "1 minute"], ["2", "2 minutes"]],
       "default": "1",
       "help": "How fast the sink empties. One minute is the standard PDI assumption; two minutes is used where the local code allows it and gives a smaller unit."},
      {"id": "dfu", "label": "Connected load (Method B)", "type": "number",
       "unit": "DFU", "default": 30, "step": 1, "min": 0,
       "help": "Total drainage fixture units of the fixtures discharging through the interceptor, looked up in the UPC DFU sizing table."}
    ],
    "outputs": [
      {"id": "flow_gpm", "label": "Calculated flow / DFU-implied rating", "unit": "gpm", "decimals": 2},
      {"id": "rating_gpm", "label": "Selected interceptor rating", "unit": "gpm", "decimals": 0},
      {"id": "grease_lb", "label": "Grease capacity of selected unit", "unit": "lb", "decimals": 0}
    ],
    "compute_js": "function compute(v){ var ratings=[4,7,10,15,20,25,35,50,75,100]; if(v.method==='dfu'){ var rows=[[8,15],[13,20],[20,25],[25,35],[35,50],[55,75],[90,100],[172,125],[216,150],[307,200],[342,250],[428,350],[576,500]]; var rate=500; for(var i=0;i<rows.length;i++){ if(v.dfu<=rows[i][0]){rate=rows[i][1];break;} } var over=v.dfu>576; return {flow_gpm: rate, rating_gpm: rate, grease_lb: rate*2, verdict: over?'bad':'ok', verdict_text: over?'DFU load exceeds the largest row of the UPC table carried here (576 DFU). Split the load or use a gravity grease interceptor sized by an engineer.':'UPC DFU table: '+v.dfu+' DFU falls in the row topping out at the next listed load, selecting a '+rate+' gpm unit with '+(rate*2)+' lb of grease capacity.'}; } var vol=v.length*v.width*v.height*(v.compartments||0)*0.75/231; var mins=parseFloat(v.drain_period); var flow=vol/mins; var sel=100; for(var j=0;j<ratings.length;j++){ if(ratings[j]>=flow){sel=ratings[j];break;} } var big=flow>100; return {flow_gpm: flow, rating_gpm: sel, grease_lb: sel*2, verdict: big?'bad':'ok', verdict_text: big?'Calculated flow exceeds the largest standard hydromechanical rating (100 gpm). Split the fixtures between units or move to a gravity interceptor.':'Sink volume at 75% fill is '+vol.toFixed(2)+' gal, draining in '+mins+' min gives '+flow.toFixed(2)+' gpm; the next standard rating up is '+sel+' gpm, holding '+(sel*2)+' lb of grease.'}; }",
    "formula_html": "<p><strong>Method A (PDI G 101 style):</strong> usable sink volume in gallons = (L &times; W &times; H in inches &times; number of compartments &times; 0.75 fill factor) &divide; 231 in&sup3; per gallon. Flow (gpm) = volume &divide; drain period in minutes. Select the smallest standard hydromechanical rating (4, 7, 10, 15, 20, 25, 35, 50, 75, 100 gpm) at or above the flow; grease capacity in pounds = 2 &times; the gpm rating. <strong>Method B:</strong> the UPC DFU table maps total connected DFU to a rated size directly, with grease capacity again at 2 lb per gpm.</p>",
    "example_html": "<p>A single-compartment sink 16 &times; 14 &times; 10 in: volume = 2,240 in&sup3; &times; 0.75 &divide; 231 = <strong>7.27 gal</strong>. Drained in 1 minute that is 7.27 gpm, so the selected unit is the next rating up, <strong>10 gpm, with 20 lb of grease capacity</strong>. By Method B, a 30 DFU kitchen line falls in the table row up to 35 DFU, selecting a <strong>50 gpm</strong> unit.</p>",
    "content": {
      "intro": "A grease interceptor keeps fats, oils and grease out of the building drain and the public sewer, where they cool, harden and cause some of the most expensive blockages a city deals with. Almost every food service permit requires one, and the unit has to be sized by a recognized method or the permit and the local fats-oils-grease program will not accept it. This calculator covers the two methods used most in the field: the sink-volume method in the style of PDI G 101, which works out the actual flow a sink can deliver and picks the next standard rated hydromechanical unit, and the UPC fixture-unit table, which converts a DFU count for the connected fixtures straight into a rated size. It returns the calculated flow, the selected interceptor rating in gallons per minute, and the unit's grease holding capacity in pounds.",
      "how": "The sink method starts from a simple observation: the fastest an interceptor can ever be loaded is the sink draining completely, all at once. Multiply the compartment dimensions to get cubic inches, take 75 percent of that because sinks are never filled to the brim and fixtures and hands displace water, and divide by 231 cubic inches per gallon. Divide that volume by the drain period, one minute in the standard PDI procedure, and you have the design flow in gallons per minute. Hydromechanical interceptors are built and certified in standard flow ratings, so the answer is always the next rating at or above the calculated flow, never a rounded-down one. The grease capacity figure follows the industry convention that a rated unit holds about two pounds of grease per gallon-per-minute of rating, which is also what sets the pumping and cleaning interval. The DFU method skips the geometry: the UPC table was built from typical commercial fixture loads, and you read the rating off the row whose DFU ceiling first covers your count.",
      "inputs": "The method selector decides which half of the form matters; the other half is ignored, so you can leave it at its defaults. For the sink method, measure inside dimensions of one compartment and the water depth it actually holds, count every compartment that can drain simultaneously through the same interceptor, and choose the drain period your jurisdiction uses: one minute is the standard and conservative choice, two minutes is permitted in some codes and roughly halves the required size. Dishwashers and pre-rinse stations that discharge through the interceptor count toward the real load even though this method prices the sink; if a high-temperature dishwasher drains through the unit, many jurisdictions require it to be included or handled separately, so check the local rule. For the DFU method, total the fixture units of everything connected, using the same DFU values as the drainage system sizing, and enter that single number.",
      "rules": "Sizing method is a local decision before it is a math problem: many cities and FOG programs mandate the PDI procedure, the UPC table, or their own worksheet, and some forbid high-temperature dishwasher discharge through hydromechanical units or require gravity interceptors above certain flows. The selected rating must be at or above the calculated load; installing the next size down because it fits the cabinet is a permit failure and an operational one, since an undersized unit passes grease at peak flow exactly when the kitchen is busiest. Grease capacity is a maintenance number as much as a sizing one: the widely used 25 percent rule calls for cleaning before grease and solids occupy a quarter of the unit, so a higher-capacity unit buys interval, not permission to neglect pumping. This tool covers hydromechanical units up to 100 gpm by the sink method and the published UPC rows up to 576 DFU; larger establishments use gravity interceptors sized in gallons by an engineer or the local program. Local amendments and the sewer authority's FOG rules govern in all cases."
    },
    "faq": [
      ["Why the 75 percent fill factor on the sink?", "A sink in service is never filled to the rim, and pots, dishes and the water displaced around them reduce the volume that can actually leave through the drain at once. The PDI procedure settled on 75 percent of the geometric volume as the realistic full-sink discharge. Using 100 percent would oversize every unit by a third; using less would understate the worst case, which is the one event the interceptor exists to handle."],
      ["What does the grease capacity in pounds actually control?", "How much grease the unit can store between cleanings before its separation efficiency falls off. The convention is two pounds per gallon-per-minute of rating, so a 35 gpm unit holds about 70 lb. Kitchens track this because FOG programs commonly require pumping when the combined grease and solids reach 25 percent of capacity; a busier kitchen reaches that point faster on the same unit, which is why two identical restaurants can be on very different pumping schedules."],
      ["The two methods gave me different sizes. Which one wins?", "The one your jurisdiction requires. The methods rest on different assumptions: the sink method prices the worst single discharge event, while the DFU table prices the statistical load of the whole fixture list, so they often differ by one standard size. Where the local code allows either, experienced designers take the larger result for high-grease menus such as fryers and wok lines, and document which method the permit set used."],
      ["Can I put two smaller interceptors in parallel instead of one big one?", "Sometimes, and manufacturers publish parallel and series arrangements for exactly that case, but the split has to be engineered: flow must divide evenly, each unit must be rated for its share, and the local program must accept the arrangement. It is a legitimate fix when a single unit will not fit the space, which this tool flags when calculated flow passes 100 gpm, but it is never a field improvisation with two random units and a wye fitting."]
    ],
    "sources": ["PDI G 101 (Plumbing and Drainage Institute standard for grease interceptor sizing by sink volume)", "UPC 2021 grease interceptor sizing table by drainage fixture units (Chapter 10)", "ASME A112.14.3 (hydromechanical grease interceptors; grease capacity convention of 2 lb per gpm)"],
    "ref_table": {"caption": "UPC DFU sizing rows used by Method B (excerpt)", "head": ["Max DFU", "Rating (gpm)", "Grease capacity (lb)"],
      "rows": [["8", "15", "30"], ["20", "25", "50"], ["35", "50", "100"], ["90", "100", "200"], ["216", "150", "300"], ["576", "500", "1,000"]]},
    "tests": [
      {"in": {"method": "sink", "length": 16, "width": 14, "height": 10, "compartments": 1, "drain_period": "1", "dfu": 0},
       "out": {"flow_gpm": 7.27, "rating_gpm": 10, "grease_lb": 20}, "tol": 0.02, "note": "PDI-style hand calc: 16x14x10 = 2,240 in3 x 0.75 / 231 = 7.27 gal in 1 min = 7.27 gpm; next rating up is 10 gpm, 2 lb per gpm = 20 lb"},
      {"in": {"method": "sink", "length": 16, "width": 14, "height": 10, "compartments": 1, "drain_period": "2", "dfu": 0},
       "out": {"flow_gpm": 3.64, "rating_gpm": 4, "grease_lb": 8}, "tol": 0.02, "note": "Same sink over a 2-minute drain: 7.27/2 = 3.64 gpm; smallest standard rating covering it is 4 gpm, 8 lb"},
      {"in": {"method": "dfu", "length": 16, "width": 14, "height": 10, "compartments": 1, "drain_period": "1", "dfu": 30},
       "out": {"rating_gpm": 50, "grease_lb": 100}, "tol": 0.01, "note": "UPC DFU table: 30 DFU falls in the row with a 35 DFU ceiling, which maps to a 50 gpm rating; grease = 2 x 50 = 100 lb"},
      {"in": {"method": "dfu", "length": 16, "width": 14, "height": 10, "compartments": 1, "drain_period": "1", "dfu": 8},
       "out": {"rating_gpm": 15, "grease_lb": 30}, "tol": 0.01, "note": "UPC DFU table first row: up to 8 DFU selects a 15 gpm unit, 30 lb grease capacity"},
      {"in": {"method": "dfu", "length": 16, "width": 14, "height": 10, "compartments": 1, "drain_period": "1", "dfu": 100},
       "out": {"rating_gpm": 125, "grease_lb": 250}, "tol": 0.01, "note": "UPC DFU table: 100 DFU exceeds the 90 DFU row, so the 172 DFU row governs at 125 gpm, 250 lb"}
    ],
    "related": ["drainage-fixture-unit-calculator", "drain-pipe-sizing", "building-drain-capacity"]
  }
]

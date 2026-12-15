# Plumb Pro HQ - supply cluster calculators.
# Data: IPC 2021 Appendix E Tables E103.3(2) and E103.3(3), UPC 2021
# Tables 610.3 / 610.4 and Section 610.10, PDI WH-201, NFPA orifice
# equation, ASTM B88 / Schedule 40 dimensions via the shared PP tables.

PAGES = [
  {
    "slug": "water-supply-pipe-sizing",
    "title": "Water Supply Pipe Sizing Calculator (WSFU, IPC & UPC)",
    "cluster": "supply",
    "kind": "calculator",
    "meta": "Size a water service and main from fixture counts: total WSFU under IPC Appendix E and UPC Table 610.3, Hunter-curve demand in GPM, and a copper main size.",
    "summary": "Fixture counts to WSFU (IPC and UPC), Hunter demand GPM, and a minimum copper main size.",
    "inputs": [
      {"id": "occupancy", "label": "Occupancy / use", "type": "select",
       "options": [["private", "Private (dwelling / private use)"], ["public", "Public (public / assembly use)"]],
       "default": "private",
       "help": "Both the IPC and UPC tables give separate private and public values for most fixtures. Pick the column that matches how the fixtures are actually used."},
      {"id": "wc_tank", "label": "Water closets - flush tank (gravity)", "type": "number", "unit": "count", "default": 0, "step": 1, "min": 0, "help": "Standard tank-type toilets."},
      {"id": "wc_flushometer", "label": "Water closets - flushometer valve", "type": "number", "unit": "count", "default": 0, "step": 1, "min": 0, "help": "Flush-valve toilets. Counted in the IPC total; excluded from the UPC total because UPC sizes flushometer branches under Section 610.10 instead of a fixed WSFU value."},
      {"id": "wc_flush_tank", "label": "Water closets - flushometer tank", "type": "number", "unit": "count", "default": 0, "step": 1, "min": 0, "help": "Pressure-assist / flushometer-tank water closets."},
      {"id": "urinal_flushometer", "label": "Urinals - flushometer valve (3/4 in)", "type": "number", "unit": "count", "default": 0, "step": 1, "min": 0, "help": "IPC lists the 3/4 in flushometer urinal at 5.0 WSFU for public use; this tool uses 5.0 for private use as well. Excluded from the UPC total (Section 610.10), like the flushometer water closet."},
      {"id": "urinal_tank", "label": "Urinals - flush tank", "type": "number", "unit": "count", "default": 0, "step": 1, "min": 0, "help": "IPC lists the flush-tank urinal at 3.0 WSFU for public use; this tool uses 3.0 for private use as well."},
      {"id": "lavatory", "label": "Lavatories (bathroom sinks)", "type": "number", "unit": "count", "default": 0, "step": 1, "min": 0},
      {"id": "bathtub", "label": "Bathtubs (with or without shower head)", "type": "number", "unit": "count", "default": 0, "step": 1, "min": 0},
      {"id": "shower", "label": "Shower heads (separate showers)", "type": "number", "unit": "count", "default": 0, "step": 1, "min": 0, "help": "Count each shower head. Do not double-count a tub/shower that is already counted as a bathtub."},
      {"id": "bidet", "label": "Bidets", "type": "number", "unit": "count", "default": 0, "step": 1, "min": 0, "help": "Where a table shows no public value, this tool carries the private value into the public column so the fixture is never silently dropped. Confirm against your local code."},
      {"id": "kitchen_sink", "label": "Kitchen sinks (domestic)", "type": "number", "unit": "count", "default": 0, "step": 1, "min": 0},
      {"id": "dishwasher", "label": "Dishwashers (domestic)", "type": "number", "unit": "count", "default": 0, "step": 1, "min": 0},
      {"id": "washing_machine", "label": "Clothes washers / washing machines", "type": "number", "unit": "count", "default": 0, "step": 1, "min": 0},
      {"id": "laundry_tray", "label": "Laundry trays / laundry sinks", "type": "number", "unit": "count", "default": 0, "step": 1, "min": 0},
      {"id": "service_sink", "label": "Service / mop sinks", "type": "number", "unit": "count", "default": 0, "step": 1, "min": 0, "help": "IPC lists the service sink at 3.0 WSFU for public use; this tool uses 3.0 for private use as well."},
      {"id": "drinking_fountain", "label": "Drinking fountains", "type": "number", "unit": "count", "default": 0, "step": 1, "min": 0},
      {"id": "hose_bibb", "label": "Hose bibbs", "type": "number", "unit": "count", "default": 0, "step": 1, "min": 0, "help": "UPC counts a hose bibb at 2.5 WSFU. The IPC does not assign a WSFU value to hose bibbs - it treats them as continuous loads added at their actual GPM - so this tool adds 0 to the IPC total. If hose bibbs can run during peak demand, add their real flow to the IPC demand by hand."}
    ],
    "outputs": [
      {"id": "ipc_wsfu", "label": "Total WSFU - IPC Appendix E", "unit": "WSFU", "decimals": 2},
      {"id": "upc_wsfu", "label": "Total WSFU - UPC Table 610.3", "unit": "WSFU", "decimals": 2},
      {"id": "demand_tank", "label": "Design demand - IPC Hunter, flush tank systems", "unit": "gpm", "decimals": 1},
      {"id": "demand_valve", "label": "Design demand - IPC Hunter, flushometer systems", "unit": "gpm", "decimals": 1},
      {"id": "main_size", "label": "Recommended minimum main - copper Type L", "type": "text"},
      {"id": "main_velocity", "label": "Velocity in that main at tank demand", "unit": "fps", "decimals": 2}
    ],
    "compute_js": """function compute(v){
  var pub = (v.occupancy === 'public');
  var F = {
    wc_tank: [2.2, 5.0, 2.5, 2.5],
    wc_flushometer: [6.0, 10.0, 0, 0],
    wc_flush_tank: [2.0, 2.0, 2.5, 2.5],
    urinal_flushometer: [5.0, 5.0, 0, 0],
    urinal_tank: [3.0, 3.0, 2.0, 2.0],
    lavatory: [0.7, 2.0, 1.0, 1.0],
    bathtub: [1.4, 4.0, 4.0, 4.0],
    shower: [1.4, 4.0, 2.0, 2.0],
    bidet: [2.0, 2.0, 1.0, 1.0],
    kitchen_sink: [1.4, 4.0, 1.5, 1.5],
    dishwasher: [1.4, 1.4, 1.5, 1.5],
    washing_machine: [1.4, 3.0, 4.0, 4.0],
    laundry_tray: [1.4, 1.4, 1.5, 1.5],
    service_sink: [3.0, 3.0, 1.5, 3.0],
    drinking_fountain: [0.25, 0.25, 0.5, 0.5],
    hose_bibb: [0, 0, 2.5, 2.5]
  };
  var ids = ['wc_tank','wc_flushometer','wc_flush_tank','urinal_flushometer','urinal_tank','lavatory','bathtub','shower','bidet','kitchen_sink','dishwasher','washing_machine','laundry_tray','service_sink','drinking_fountain','hose_bibb'];
  var ipc = 0, upc = 0, i, n, f;
  for (i = 0; i < ids.length; i++) {
    n = v[ids[i]] || 0;
    f = F[ids[i]];
    ipc += n * (pub ? f[1] : f[0]);
    upc += n * (pub ? f[3] : f[2]);
  }
  var TANK = [[0,0],[1,3.0],[2,5.0],[3,6.5],[4,8.0],[5,9.4],[6,10.7],[7,11.8],[8,12.8],[9,13.7],[10,14.6],[11,15.4],[12,16.0],[13,16.5],[14,17.0],[15,17.5],[16,18.0],[17,18.4],[18,18.8],[19,19.2],[20,19.6],[25,21.5],[30,23.3],[35,24.9],[40,26.3],[45,27.7],[50,29.1],[60,32.0],[70,35.0],[80,38.0],[90,41.0],[100,43.5],[120,48.0],[140,52.5],[160,57.0],[180,61.0],[200,65.0],[225,70.0],[250,75.0],[275,80.0],[300,85.0],[400,105.0],[500,124.0],[750,170.0],[1000,208.0]];
  var VALVE = [[0,0],[5,15.0],[6,17.4],[7,19.8],[8,22.2],[9,24.6],[10,27.0],[11,27.8],[12,28.6],[13,29.4],[14,30.2],[15,31.0],[16,31.8],[17,32.6],[18,33.4],[19,34.2],[20,35.0],[25,38.0],[30,42.0],[35,44.0],[40,46.0],[45,48.0],[50,50.0],[60,54.0],[70,58.0],[80,61.2],[90,64.3],[100,67.5],[120,73.0],[140,77.0],[160,81.0],[180,85.5],[200,90.0],[225,95.5],[250,101.0],[275,104.5],[300,108.0],[400,127.0],[500,143.0],[750,177.0],[1000,208.0]];
  var dTank = PP.interp(TANK, ipc);
  var dValve = PP.interp(VALVE, ipc);
  var sizes = ['0.5','0.75','1','1.25','1.5','2','2.5','3','4'];
  var labels = {'0.5':'1/2 in','0.75':'3/4 in','1':'1 in','1.25':'1-1/4 in','1.5':'1-1/2 in','2':'2 in','2.5':'2-1/2 in','3':'3 in','4':'4 in'};
  var mainSize = 'No load entered';
  var mainVel = 0;
  if (dTank > 0) {
    mainSize = 'Over 4 in - engineered design required';
    for (i = 0; i < sizes.length; i++) {
      var id = PP.ID.copperL[sizes[i]];
      var vel = PP.velocity(dTank, id);
      mainVel = vel;
      if (vel <= 8) { mainSize = labels[sizes[i]] + ' copper Type L'; break; }
    }
  }
  var verdict, vtext;
  if (dTank <= 0) {
    verdict = 'warn';
    vtext = 'Enter at least one fixture to get a WSFU total and a design demand.';
  } else if (mainSize.indexOf('Over') === 0) {
    verdict = 'bad';
    vtext = 'Tank demand of ' + PP.fmt(dTank, 1) + ' gpm pushes even a 4 in copper main past 8 fps. This load needs an engineered design, not a rule-of-thumb size.';
  } else {
    verdict = 'ok';
    vtext = 'Tank demand of ' + PP.fmt(dTank, 1) + ' gpm runs at ' + PP.fmt(mainVel, 2) + ' fps in a ' + mainSize + ' main, inside the 8 fps ceiling used here. Still check friction loss and available pressure before you commit to the size.';
  }
  return {ipc_wsfu: ipc, upc_wsfu: upc, demand_tank: dTank, demand_valve: dValve, main_size: mainSize, main_velocity: mainVel, verdict: verdict, verdict_text: vtext};
}""",
    "formula_html": "<p><strong>Step 1 - add up fixture units.</strong> Total WSFU = sum of (fixture count x WSFU per fixture), using IPC Table E103.3(2) for the IPC total and UPC Table 610.3 for the UPC total. The two tables assign different values to the same fixture, so the totals are supposed to differ.</p><p><strong>Step 2 - convert WSFU to demand.</strong> The IPC demand figures come from Table E103.3(3), the Hunter curve table: total WSFU in, probable simultaneous demand out, in gallons per minute. There are two columns - one for systems that are mostly flush tanks, one for systems that are mostly flushometer valves. Key rungs (WSFU / tank gpm / valve gpm): 10 / 14.6 / 27.0, 20 / 19.6 / 35.0, 50 / 29.1 / 50.0, 100 / 43.5 / 67.5, 200 / 65.0 / 90.0, 500 / 124.0 / 143.0, 1000 / 208.0 / 208.0. Between rungs this tool interpolates in a straight line; the printed code table is normally read up to the next rung, so the book method can land one step higher.</p><p><strong>Step 3 - sanity-check the main.</strong> Velocity v = 0.408 x Q / d<sup>2</sup>, with Q in gpm and d the inside diameter in inches. The recommended main is the smallest copper Type L size that keeps the flush-tank demand at or under 8 feet per second.</p>",
    "example_html": "<p>Worked example (the published example used to verify this tool): five flush-tank water closets, four lavatories, and one service sink, all public use. IPC total: 5 x 5.0 + 4 x 2.0 + 1 x 3.0 = <strong>36.0 WSFU</strong>. UPC total: 5 x 2.5 + 4 x 1.0 + 1 x 3.0 = <strong>19.5 WSFU</strong>. Same building, two different totals - that is normal, because the two codes weight fixtures differently. Reading 36 WSFU on the IPC Hunter table gives about 25.2 gpm for a flush-tank system (interpolated between the 35 and 40 WSFU rungs) and about 44.4 gpm if the system were flushometer-dominant. At 25.2 gpm, a 1 in copper main would run near 9.8 fps - too fast - so the tool steps up to a 1-1/4 in main at about 6.4 fps.</p>",
    "content": {
      "intro": "This calculator turns a fixture count into the three numbers that start every water service and main sizing job: a total water supply fixture unit (WSFU) load, a probable design demand in gallons per minute, and a first-pass main size. It reports the WSFU total two ways - under IPC Appendix E Table E103.3(2) and under UPC Table 610.3 - because the two model codes weight the same fixtures differently, and the right column depends on which code your jurisdiction has adopted. It is built for plumbers, designers, and estimators who need a fast, defensible starting number for a house, a small commercial tenant space, or a remodel, before they sit down with the full code book, a friction loss calculation, and the local amendments. Enter the fixture counts, pick private or public use, and read the totals, both Hunter-curve demands, and the smallest copper Type L main that keeps velocity at or under 8 feet per second at the flush-tank demand.",
      "how": "The method is the fixture-unit method developed from Roy Hunter's probability work: nobody opens every fixture at once, so each fixture is assigned a weight (its WSFU value) that reflects its flow rate, how long it runs, and how often it is used. You add the weights, then convert the total to a probable simultaneous demand with the Hunter curve - here, IPC Table E103.3(3). Flushometer valves draw a large flow for a few seconds, so a system dominated by flush valves gets its own, higher demand column; a system of gravity tanks uses the lower tank column. This tool interpolates in a straight line between the printed rungs of Table E103.3(3) and says so openly: the traditional book method reads up to the next rung, which is slightly more conservative. Finally, the tool checks copper Type L sizes from 1/2 in through 4 in with the velocity formula v = 0.408 x Q / d squared and reports the first size that holds the tank demand to 8 fps or less, a widely used ceiling for cold-water mains.",
      "inputs": "Occupancy comes first, because both tables publish separate private and public values - a public lavatory is 2.0 WSFU under the IPC against 0.7 in private use, since public fixtures cycle far more often. Then enter a count for each fixture row; leave rows at zero when the fixture is not present. Count shower heads individually and do not count a tub/shower combo twice. Two rows need care. The bathroom group: IPC Table E103.3(2) publishes a group value of 3.6 WSFU for a private bathroom group with a flush-tank water closet (8.0 with a flushometer), which is less than the sum of its parts. This tool deliberately has no group row - you count the water closet, lavatory, and tub or shower individually. That is conservative (it can only oversize, never undersize) and it keeps one counting method for both codes, since the UPC publishes no group value at all; under the UPC a private group adds up to 2.5 + 1.0 + 4.0 = 7.5 WSFU from its parts. The hose bibb row adds 2.5 WSFU per bibb to the UPC total only: the IPC assigns hose bibbs no fixture-unit value and instead treats them as continuous loads to be added at actual flow, so the IPC total here excludes them.",
      "rules": "Three code points decide whether these numbers mean anything. First, IPC Appendix E is an appendix: it is only enforceable where the authority having jurisdiction has specifically adopted it, so confirm that before you design to it - many IPC jurisdictions size by Appendix E, some use the main-body method, and some have their own tables. Second, under the UPC the sizing does not stop at Table 610.3: once you have the UPC total you size the service and branches from UPC Table 610.4, which keys pipe size to fixture units, available pressure, and length - run that step in the code book, because this tool's copper-main recommendation is built on the IPC demand and a velocity ceiling, not on Table 610.4. Third, never mix tables: do not total fixtures with IPC values and then size from UPC Table 610.4, or the reverse. The systems are calibrated as sets. Also note the flushometer gap: UPC Table 610.3 gives no fixed WSFU for flushometer water closets or flushometer urinals, because UPC Section 610.10 sizes those branches by the valve's own flow and pressure requirements - that is why this tool excludes them from the UPC total and why a flushometer-heavy building will show a UPC total that looks far too small. Size those branches under 610.10. Continuous loads (hose bibbs, irrigation, process water, sillcocks left running) are not probability loads at all: add their real gpm on top of the Hunter demand. Local amendments govern over anything on this page, and the final design still needs a friction-loss and pressure check - a main can pass the velocity test and still starve the top floor."
    },
    "faq": [
      ["Why are the IPC and UPC totals different for the same building?", "Because the two codes publish different fixture weights. A public flush-tank water closet is 5.0 WSFU in IPC Table E103.3(2) but 2.5 WSFU in UPC Table 610.3, and a private bathtub is 1.4 under the IPC against 4.0 under the UPC. Neither total is wrong; each is only valid inside its own sizing system. Use the total that belongs to the code your jurisdiction adopted, and never carry a total from one system into the other system's sizing table."],
      ["Which Hunter column should I use, tank or flushometer?", "Use the column that matches the fixtures that dominate the load. A house or small office with gravity-tank toilets uses the flush-tank column. A stadium restroom, school, or commercial washroom built on flushometer valves uses the flushometer column, which is much higher at low and mid-range totals because each valve pulls a large instantaneous flow. Mixed systems are usually read on the column matching the majority of the water closets, and many designers check both and design to the higher figure when the mix is close."],
      ["Why is there no bathroom group row?", "The IPC publishes a discounted group value (3.6 WSFU private with a flush tank) because the fixtures in one bathroom rarely run together. This tool counts the parts instead, for two reasons: the UPC has no group value, so a group row would break the side-by-side comparison, and counting parts is conservative - it can oversize a main slightly but will never undersize it. If you are designing strictly to IPC Appendix E and the group discount matters (for example on a meter size), apply the 3.6 group value in the book and compare."],
      ["Does the recommended main size finish the design?", "No. It is a velocity check only: the smallest copper Type L main that keeps the flush-tank Hunter demand at or under 8 fps. A complete design also needs the developed length, fitting losses, meter and backflow losses, elevation, and the street pressure, so the farthest fixture still gets its required residual pressure. Use the friction loss and pressure budget calculators on this site for that second half of the job, and confirm the size against the sizing table of the code you are actually under."],
      ["What about hose bibbs and irrigation?", "They are continuous or long-cycle loads, not probability loads. The UPC still gives a hose bibb 2.5 WSFU, which this tool includes in the UPC total. The IPC gives it no fixture-unit value and expects you to add its actual flow - commonly 5 gpm or more per open bibb - directly to the design demand when it can run at peak. Irrigation zones, car-wash equipment, and process loads should always be added at their real gpm on top of the Hunter demand, whichever code you are under."]
    ],
    "sources": [
      "IPC 2021 Appendix E, Table E103.3(2) - water supply fixture unit values (private and public)",
      "IPC 2021 Appendix E, Table E103.3(3) - Hunter curve demand table, flush tank and flushometer valve columns",
      "UPC 2021 Table 610.3 - water supply fixture units",
      "UPC 2021 Table 610.4 - sizing by fixture units, pressure and length; UPC 2021 Section 610.10 - flushometer branch sizing",
      "Worked example (36.0 IPC WSFU / 19.5 UPC WSFU) verified against the published Capxule reproduction of the IPC and UPC fixture-unit tables"
    ],
    "ref_table": {
      "caption": "WSFU per fixture as used by this tool - IPC Table E103.3(2) and UPC Table 610.3",
      "head": ["Fixture", "IPC private", "IPC public", "UPC private", "UPC public"],
      "rows": [
        ["Water closet, flush tank", "2.2", "5.0", "2.5", "2.5"],
        ["Water closet, flushometer valve", "6.0", "10.0", "n/a - see 610.10", "n/a - see 610.10"],
        ["Water closet, flushometer tank", "2.0", "2.0", "2.5", "2.5"],
        ["Urinal, flushometer (3/4 in)", "5.0", "5.0", "n/a - see 610.10", "n/a - see 610.10"],
        ["Urinal, flush tank", "3.0", "3.0", "2.0", "2.0"],
        ["Lavatory", "0.7", "2.0", "1.0", "1.0"],
        ["Bathtub", "1.4", "4.0", "4.0", "4.0"],
        ["Shower head", "1.4", "4.0", "2.0", "2.0"],
        ["Bidet", "2.0", "2.0", "1.0", "1.0"],
        ["Kitchen sink, domestic", "1.4", "4.0", "1.5", "1.5"],
        ["Dishwasher, domestic", "1.4", "1.4", "1.5", "1.5"],
        ["Clothes washer", "1.4", "3.0", "4.0", "4.0"],
        ["Laundry tray / sink", "1.4", "1.4", "1.5", "1.5"],
        ["Service / mop sink", "3.0", "3.0", "1.5", "3.0"],
        ["Drinking fountain", "0.25", "0.25", "0.5", "0.5"],
        ["Hose bibb", "0 - continuous load", "0 - continuous load", "2.5", "2.5"]
      ]
    },
    "tests": [
      {"in": {"occupancy": "public", "wc_tank": 5, "lavatory": 4, "service_sink": 1},
       "out": {"ipc_wsfu": 36.0, "upc_wsfu": 19.5, "demand_tank": 25.18, "demand_valve": 44.4},
       "tol": 0.02,
       "note": "Published worked example (Capxule reproduction of IPC E103.3(2) / UPC 610.3): 5x5.0+4x2.0+3.0 = 36.0 IPC; 5x2.5+4x1.0+3.0 = 19.5 UPC. Demands interpolated on IPC Table E103.3(3) between the 35 and 40 WSFU rungs."},
      {"in": {"occupancy": "public", "wc_flushometer": 10},
       "out": {"ipc_wsfu": 100.0, "demand_tank": 43.5, "demand_valve": 67.5, "upc_wsfu": 0},
       "tol": 0.01,
       "note": "Table cell check: 10 x 10.0 = 100 WSFU exactly, and IPC Table E103.3(3) reads 43.5 gpm (tank) and 67.5 gpm (valve) at 100 WSFU. UPC total is 0 because flushometer valves carry no fixed UPC WSFU (Section 610.10)."},
      {"in": {"occupancy": "public", "wc_tank": 2},
       "out": {"ipc_wsfu": 10.0, "demand_tank": 14.6, "demand_valve": 27.0},
       "tol": 0.01,
       "note": "Table cell check: 2 x 5.0 = 10 WSFU; IPC Table E103.3(3) reads 14.6 gpm tank and 27.0 gpm valve at 10 WSFU."},
      {"in": {"occupancy": "private", "wc_tank": 2, "lavatory": 2, "bathtub": 1, "shower": 1, "kitchen_sink": 1, "dishwasher": 1, "washing_machine": 1},
       "out": {"ipc_wsfu": 12.8, "upc_wsfu": 20.0, "demand_tank": 16.4},
       "tol": 0.02,
       "note": "Hand-added from the tables: IPC 2x2.2+2x0.7+1.4+1.4+1.4+1.4+1.4 = 12.8; UPC 2x2.5+2x1.0+4.0+2.0+1.5+1.5+4.0 = 20.0. Tank demand interpolated between 12 WSFU (16.0) and 13 WSFU (16.5)."},
      {"in": {"occupancy": "private", "wc_tank": 1, "lavatory": 1, "shower": 1, "kitchen_sink": 1},
       "out": {"ipc_wsfu": 5.7, "upc_wsfu": 7.0},
       "tol": 0.02,
       "note": "Hand-added small-house check: IPC 2.2+0.7+1.4+1.4 = 5.7; UPC 2.5+1.0+2.0+1.5 = 7.0."}
    ],
    "related": ["pipe-flow-rate", "friction-loss", "pressure-budget"]
  },
  {
    "slug": "pipe-volume",
    "title": "Pipe Volume Calculator",
    "cluster": "supply",
    "kind": "calculator",
    "meta": "How much water is inside a pipe run? Enter material, nominal size, and length to get inside diameter, gallons, liters, and the weight of the water.",
    "summary": "Gallons, liters, and water weight inside a pipe run, from real inside diameters.",
    "inputs": [
      {"id": "material", "label": "Pipe material", "type": "select",
       "options": [["copper", "Copper Type L"], ["pex", "PEX (SDR-9)"], ["pvc", "PVC Schedule 40"], ["steel", "Steel Schedule 40"]],
       "default": "copper",
       "help": "The material sets the inside diameter table. Copper uses ASTM B88 Type L, PEX uses SDR-9 dimensions, and PVC and steel use Schedule 40 dimensions."},
      {"id": "size", "label": "Nominal pipe size", "type": "select",
       "options": [["0.25", "1/4 in"], ["0.375", "3/8 in"], ["0.5", "1/2 in"], ["0.75", "3/4 in"], ["1", "1 in"], ["1.25", "1-1/4 in"], ["1.5", "1-1/2 in"], ["2", "2 in"], ["2.5", "2-1/2 in"], ["3", "3 in"], ["4", "4 in"]],
       "default": "1",
       "help": "Not every size exists in every material - PEX, for example, is not listed here above 2 in, and PVC and steel start at 1/2 in. If a combination is not a real pipe, the tool reports zero and tells you."},
      {"id": "length", "label": "Pipe length", "type": "number", "unit": "feet", "default": 10, "step": 0.1, "min": 0,
       "help": "Straight developed length of the run. Fittings add very little volume and are normally ignored for this calculation."}
    ],
    "outputs": [
      {"id": "id_used", "label": "Inside diameter used", "unit": "inches", "decimals": 3},
      {"id": "gallons", "label": "Water volume", "unit": "US gal", "decimals": 3},
      {"id": "liters", "label": "Water volume", "unit": "liters", "decimals": 2},
      {"id": "weight_lb", "label": "Weight of the water", "unit": "lb", "decimals": 2}
    ],
    "compute_js": """function compute(v){
  var TABLES = {copper: PP.ID.copperL, pex: PP.ID.pex, pvc: PP.ID.pvc40, steel: PP.ID.steel40};
  var table = TABLES[v.material];
  var id = table ? table[v.size] : null;
  if (id == null || !(v.length > 0)) {
    return {id_used: 0, gallons: 0, liters: 0, weight_lb: 0, verdict: 'warn', verdict_text: 'That size is not available in the selected material (or the length is zero). Pick a listed combination - for example PEX stops at 2 in in the SDR-9 table used here.'};
  }
  var gal = Math.PI * Math.pow(id / 2, 2) * (v.length * 12) / 231;
  var liters = gal * 3.78541;
  var weight = gal * PP.densityAt(50);
  return {id_used: id, gallons: gal, liters: liters, weight_lb: weight, verdict: 'ok', verdict_text: 'A ' + v.size + ' in run ' + PP.fmt(v.length, 1) + ' ft long holds ' + PP.fmt(gal, 3) + ' gal (' + PP.fmt(weight, 1) + ' lb of water). Long runs hold more than most people expect - allow for it when you drain down or dose a system.'};
}""",
    "formula_html": "<p>Volume = &pi; x (d/2)<sup>2</sup> x L, worked in inches and converted at 231 cubic inches per US gallon. d is the <em>inside</em> diameter from the published dimension table for the material (copper Type L per ASTM B88, PEX SDR-9, PVC and steel Schedule 40) - never the nominal size, which is just a label. Liters = gallons x 3.78541. Weight = gallons x density at about 50&deg;F, using the standard density table (8.339 lb/gal at 50&deg;F; 8.345 lb/gal is the commonly quoted rounded figure near room temperature).</p>",
    "example_html": "<p>Hand check: 10 ft of 1 in copper Type L. The inside diameter is 1.025 in, so the cross-section is &pi; x (0.5125)<sup>2</sup> = 0.825 in<sup>2</sup>. Times 120 in of length gives 99.0 in<sup>3</sup>, and 99.0 / 231 = <strong>0.43 gal</strong> - about 1.62 liters, weighing about 3.57 lb. Scale that up and a 100 ft run of the same pipe holds roughly 4.3 gallons, which is why a long run to a far bathroom takes time to purge cold and deliver hot.</p>",
    "content": {
      "intro": "This calculator tells you how much water is standing inside a pipe run: the volume in gallons and liters, and what that water weighs. It sounds like a trivia question until you are sizing a recirculation loop, estimating how long a drain-down will take, dosing a system with treatment chemical, figuring purge time before a repair, working out why the far shower takes a minute to get hot, or checking whether a floor or a hanger run can carry a long, large, water-filled main. The tool works from the real inside diameter of the pipe you pick - copper Type L, PEX, PVC Schedule 40, or steel Schedule 40 - because nominal size is only a name. A nominal 1 in pipe is never exactly 1.000 in inside, and the difference between materials at the same nominal size is exactly what this calculator exists to capture.",
      "how": "The math is the volume of a cylinder: cross-sectional area times length. Area comes from the inside diameter, &pi; times the radius squared, and the run length is converted from feet to inches so the product is cubic inches, then divided by 231 cubic inches per US gallon. Liters are a straight conversion at 3.78541 liters per gallon. Weight multiplies the gallons by the density of water at about 50 degrees F from the standard density table - roughly 8.34 pounds per gallon. Two things follow from the geometry and are worth remembering on the job: volume grows with the square of the diameter, so stepping up one size adds far more water than the size step suggests (a 2 in run holds about four times what a 1 in run holds, per foot), and long small runs hold a surprising amount - one hundred feet of 3/4 in PEX holds well over two gallons that have to move before hot water arrives.",
      "inputs": "Material selects the inside diameter table, and it matters: at a nominal 1 in, copper Type L is 1.025 in inside, PVC and steel Schedule 40 are 1.049 in, and PEX is only 0.863 in, because PEX is sized on a copper-tube-size outside diameter with a thick SDR-9 wall. That is why a PEX run holds roughly 30 percent less water than the same nominal copper run. Nominal size is the trade name of the pipe - 1/2 in, 3/4 in, and so on - and the tool looks up the matching inside diameter for you; the result line shows the exact ID used so you can check it against a catalog. Length is the developed length of the run in feet. Measure along the pipe, including vertical runs. Fitting volume is real but tiny next to the pipe volume, and standard practice ignores it for this calculation; if you are totaling a whole system, add each run separately by material and size and add the results.",
      "rules": "Use the dimension table that matches the pipe actually installed. This tool uses copper Type L; Type M is slightly larger inside and Type K slightly smaller, and the difference is small but real on long runs. PVC and steel share Schedule 40 dimensions in the table used here, but Schedule 80 pipe has a smaller bore and holds noticeably less - do not use these results for Schedule 80. PEX dimensions follow SDR-9 (ASTM F876); other SDR ratings differ. The weight figure is the water only, not the pipe - add the pipe's own catalog weight per foot when you are checking hangers, supports, or a floor load, and remember that a filled system under test can weigh far more than the empty piping a helper carried in. Density falls as water gets hotter (about 8.0 lb/gal near 200 degrees F), so for hot systems this tool's 50-degree figure is a slight, safe overestimate. These are planning figures for volume, purging, and dosing - they are not a substitute for the manufacturer's data on a specific product, and local code rules on support spacing and system testing govern the installation itself."
    },
    "faq": [
      ["Why does PEX hold less water than copper at the same nominal size?", "Because the sizing systems differ. PEX tubing is made to a copper-tube-size outside diameter with an SDR-9 wall, so a nominal 1 in PEX tube is 0.863 in inside, while 1 in copper Type L is 1.025 in inside. Area goes with the square of diameter, so the PEX run holds only about 71 percent as much water per foot. It is also why PEX velocities and friction losses run higher than copper at the same flow and nominal size."],
      ["How much water is in 100 ft of 3/4 in copper?", "About 2.4 gallons. The 3/4 in Type L inside diameter is 0.785 in, which works out to roughly 0.024 gallons per foot. The same run in 3/4 in PEX (0.671 in ID) holds about 1.8 gallons. Numbers like these drive hot-water wait times: at a 1.5 gpm faucet, 2.4 gallons standing in the line means well over a minute and a half of purge before hot water arrives, which is the case for a recirculation loop or a point-of-use heater."],
      ["Should I count the water weight when I check hangers and supports?", "Yes - supports carry the filled pipe, not the empty pipe. Add the water weight from this tool to the pipe's catalog weight per foot, plus the weight of insulation and any valves or equipment the span carries, then check the total against the hanger spacing and load rules in your code and the hanger manufacturer's ratings. Water is usually the biggest single part of the load on larger sizes: a filled 4 in steel main carries roughly 5.4 gallons - about 45 lb of water - in every foot."],
      ["Does temperature change the volume or the weight?", "Slightly. Water expands as it heats, so a gallon measured cold occupies a little more space hot, and its density drops from about 8.345 lb/gal near 40-50 degrees F to about 7.96 lb/gal at 212 degrees F. For volume and purge estimates the difference is under 5 percent and normally ignored. For closed heating systems the expansion itself is the whole point - that is what the expansion tank absorbs - but the standing volume this tool computes is still the starting figure for sizing it."]
    ],
    "sources": [
      "ASTM B88 - copper water tube dimensions, Type L inside diameters",
      "ASTM F876 - PEX tubing SDR-9 dimensions; Schedule 40 pipe dimensions for PVC and steel",
      "Standard water density tables (8.345 lb/gal at 32-40 deg F, 8.339 lb/gal at 50 deg F), as tabulated in the site data file",
      "231 cubic inches per US gallon (definition)"
    ],
    "ref_table": {
      "caption": "Inside diameters used by this tool, inches",
      "head": ["Nominal size", "Copper Type L", "PEX SDR-9", "PVC Sch 40", "Steel Sch 40"],
      "rows": [
        ["1/2 in", "0.545", "0.475", "0.622", "0.622"],
        ["3/4 in", "0.785", "0.671", "0.824", "0.824"],
        ["1 in", "1.025", "0.863", "1.049", "1.049"],
        ["1-1/4 in", "1.265", "1.053", "1.380", "1.380"],
        ["1-1/2 in", "1.505", "1.243", "1.610", "1.610"],
        ["2 in", "1.985", "1.629", "2.067", "2.067"],
        ["3 in", "2.945", "-", "3.068", "3.068"],
        ["4 in", "3.905", "-", "4.026", "4.026"]
      ]
    },
    "tests": [
      {"in": {"material": "copper", "size": "1", "length": 10},
       "out": {"id_used": 1.025, "gallons": 0.4286},
       "tol": 0.02,
       "note": "Hand-computed: pi x (1.025/2)^2 x 120 in = 99.0 in3 / 231 = 0.4286 gal, using the ASTM B88 Type L ID of 1.025 in."},
      {"in": {"material": "pex", "size": "0.5", "length": 100},
       "out": {"gallons": 0.9206},
       "tol": 0.02,
       "note": "Hand-computed: PEX 1/2 in ID 0.475 in; pi x (0.2375)^2 x 1200 in / 231 = 0.92 gal."},
      {"in": {"material": "pvc", "size": "2", "length": 10},
       "out": {"gallons": 1.743},
       "tol": 0.02,
       "note": "Hand-computed: PVC Sch 40 2 in ID 2.067 in; pi x (1.0335)^2 x 120 in / 231 = 1.74 gal."},
      {"in": {"material": "copper", "size": "0.75", "length": 100},
       "out": {"gallons": 2.512, "weight_lb": 20.94},
       "tol": 0.02,
       "note": "Hand-computed: ID 0.785 in; pi x (0.3925)^2 x 1200 / 231 = 2.51 gal; weight at 8.339 lb/gal (50 deg F density table) = 20.9 lb."}
    ],
    "related": ["pipe-velocity", "pipe-flow-rate", "thermal-expansion"]
  },
  {
    "slug": "pipe-flow-rate",
    "title": "Pipe Flow Rate Calculator (GPM and Velocity)",
    "cluster": "supply",
    "kind": "calculator",
    "meta": "Convert between flow and velocity: enter the inside diameter and one quantity to get GPM or feet per second, with a verdict against the design band.",
    "summary": "Solve for flow in GPM or velocity in fps from inside diameter, with a noise/erosion verdict.",
    "inputs": [
      {"id": "mode", "label": "Solve for", "type": "select",
       "options": [["velocity", "Velocity - I know the flow (gpm)"], ["flow", "Flow - I know the velocity (fps)"]],
       "default": "velocity",
       "help": "Pick which quantity you want the tool to calculate. Enter that quantity's partner below; the field you are solving for is ignored."},
      {"id": "diameter", "label": "Inside diameter", "type": "number", "unit": "inches", "default": 1.025, "step": 0.001, "min": 0,
       "help": "The true inside diameter, not the nominal size. Examples: 1 in copper Type L = 1.025 in, 1 in PEX = 0.863 in, 3/4 in copper Type L = 0.785 in. The pipe volume page lists the full ID tables."},
      {"id": "flow_gpm", "label": "Flow rate", "type": "number", "unit": "gpm", "default": 10, "step": 0.1, "min": 0,
       "help": "Used when solving for velocity."},
      {"id": "velocity_fps", "label": "Velocity", "type": "number", "unit": "feet per second", "default": 5, "step": 0.1, "min": 0,
       "help": "Used when solving for flow."}
    ],
    "outputs": [
      {"id": "flow_out", "label": "Flow rate", "unit": "gpm", "decimals": 2},
      {"id": "velocity_out", "label": "Velocity", "unit": "fps", "decimals": 2},
      {"id": "assessment", "label": "Assessment", "type": "text"}
    ],
    "compute_js": """function compute(v){
  var d = v.diameter;
  var q, vel;
  if (!(d > 0)) {
    return {flow_out: 0, velocity_out: 0, assessment: 'Enter an inside diameter greater than zero.', verdict: 'warn', verdict_text: 'An inside diameter is required - use the true bore of the pipe, not the nominal size.'};
  }
  if (v.mode === 'flow') {
    vel = v.velocity_fps || 0;
    q = PP.flowFromVelocity(vel, d);
  } else {
    q = v.flow_gpm || 0;
    vel = PP.velocity(q, d);
  }
  var verdict, assess;
  if (vel <= 0) {
    verdict = 'warn';
    assess = 'No flow entered. Enter a flow or a velocity to get an assessment.';
  } else if (vel < 4) {
    verdict = 'ok';
    assess = 'Quiet zone. Below about 4 fps the run is essentially silent and erosion is not a concern; check that the pipe is not oversized for the job, which wastes material and slows hot-water delivery.';
  } else if (vel <= 8) {
    verdict = 'ok';
    assess = 'Normal design band. Between 4 and 8 fps is where most water distribution piping is designed to run - quiet enough for occupied space and fast enough to keep the size reasonable.';
  } else if (vel <= 10) {
    verdict = 'warn';
    assess = 'Fast. Above 8 fps, flow noise becomes audible and erosion-corrosion risk climbs, especially in copper and at elbows and tees. Upsize the pipe or split the load if this is a long or permanent run.';
  } else {
    verdict = 'bad';
    assess = 'Too fast. Above 10 fps is bad practice for distribution piping: expect noise, rapid erosion at fittings, and water hammer problems. Upsize the pipe.';
  }
  return {flow_out: q, velocity_out: vel, assessment: assess, verdict: verdict, verdict_text: assess};
}""",
    "formula_html": "<p>v = 0.408 x Q / d<sup>2</sup>, where v is velocity in feet per second, Q is flow in US gallons per minute, and d is the inside diameter in inches. The constant 0.408 bundles the unit conversions (gallons to cubic feet, minutes to seconds, and the circular area). Solved the other way: Q = v x d<sup>2</sup> / 0.408. The design band used for the verdict: below about 4 fps is quiet, 4 to 8 fps is the normal design range for distribution piping, above 8 fps brings noise and erosion risk, and above 10 fps is bad practice.</p>",
    "example_html": "<p>Check the formula against a known pair: 10 gpm through a 1.025 in bore (1 in copper Type L). v = 0.408 x 10 / (1.025)<sup>2</sup> = 4.08 / 1.0506 = <strong>3.88 fps</strong> - just inside the quiet zone. Run the same 10 gpm through 3/4 in copper (0.785 in ID) and velocity jumps to 6.62 fps, squarely in the normal band; through 1/2 in copper (0.545 in ID) it hits 13.7 fps, well past the limit. Same flow, three verdicts - that is why the inside diameter, not the nominal name, drives this calculation.</p>",
    "content": {
      "intro": "Flow and velocity are two views of the same water moving through a pipe, and this calculator converts between them. Give it the inside diameter of the pipe and either the flow in gallons per minute or the velocity in feet per second, and it returns the other quantity plus a plain verdict on whether that velocity is sensible for water distribution work. It is the quick check behind a dozen field questions: Is this main too small for the load? How much water can this branch actually deliver at a sane velocity? The shower is loud - is the pipe undersized? Because velocity rises with the square of the diameter change, small sizing mistakes show up fast, and this tool makes the trade visible in one step, without a chart. It works in either direction, so you can start from a fixture demand in gpm or from a velocity limit you have chosen for the job.",
      "how": "The relationship is fixed by geometry. Flow is area times velocity; with the units plumbers actually use - gallons per minute and inches - that works out to v = 0.408 x Q / d squared. Double the flow and velocity doubles. Double the diameter and velocity falls to a quarter, because the area grew fourfold. The verdict bands come from standard design practice rather than a single code paragraph: below about 4 feet per second a run is effectively silent and erosion is a non-issue. Between 4 and 8 fps is the band most distribution piping is designed in - fast enough to keep sizes economical, slow enough to stay quiet. Above 8 fps, turbulence noise becomes audible through walls, and erosion-corrosion - the wearing of the pipe wall and especially of elbow and tee throats by the moving water - starts to matter, with copper the most sensitive common material. Above 10 fps all three problems compound, and water hammer pressure spikes grow with velocity as well, so the tool flags it as bad practice.",
      "inputs": "Mode tells the tool which quantity to solve for: choose velocity when you know the flow (from a fixture count, a pump curve, or a meter reading) and choose flow when you know the velocity you are willing to accept and want the pipe's carrying capacity at that speed. Inside diameter is the true bore in inches and it must be the real number, not the nominal size - 1 in copper Type L is 1.025 in, 1 in Schedule 40 is 1.049 in, and 1 in PEX is only 0.863 in, and those differences swing the answer by 30 percent or more. If you do not know the ID, the pipe volume page on this site carries the full tables for copper Type L, PEX SDR-9, and Schedule 40 PVC and steel. Flow is in US gallons per minute and velocity in feet per second; enter the one your mode calls for, and the other field is ignored rather than averaged in.",
      "rules": "Velocity limits are design practice, not a single universal code number, and the governing documents for your job may set their own: some specifications cap copper at 8 fps cold and 5 fps hot (hot water erodes copper faster, and the pipe velocity page on this site applies that split), health-care and hotel specs often demand lower velocities for quiet, and manufacturers of specific products - water heaters, softeners, backflow preventers - publish their own flow and velocity limits that govern their equipment. This tool also does not check friction loss: a pipe can run at a perfectly acceptable velocity and still lose too much pressure over a long run, so pair this check with the friction loss calculator before you finalize a size. Finally, velocity says nothing about whether the supply can deliver the flow in the first place - street pressure, meter size, and elevation all live in the pressure budget. Use this page for the speed question, and the companion pages for the pressure question."
    },
    "faq": [
      ["Why does one pipe size step change velocity so much?", "Because area grows with the square of diameter. Going from 3/4 in copper (0.785 in ID) to 1 in copper (1.025 in ID) is only a 31 percent bigger bore, but the area grows by about 70 percent, so the same flow slows by roughly 41 percent. That square law is why an undersized main cannot be fixed by a small bump, and why one size step is usually enough to bring a noisy run back into the design band."],
      ["Is 8 fps a code limit?", "Not as a single universal number. The 8 fps ceiling for cold water and about 5 fps for hot water in copper are long-standing design recommendations published in plumbing engineering references and written into many project specifications, and some local codes and product standards do adopt velocity caps. Treat the bands here as sound practice: if your specification, the equipment manufacturer, or your local code states a limit, that document governs over the general band on this page."],
      ["What velocity should I design a hot-water recirculation loop for?", "Lower than a normal distribution run, because the water is hot, the flow is continuous for long hours, and the pipe is usually copper - the exact combination that drives erosion-corrosion at elbows. Common practice keeps recirculation velocities modest, often in the 2 to 5 fps range, and balances the loop so no branch runs fast while another stagnates. Check the circulator and pipe manufacturer's guidance for the specific system; continuous duty at 8 fps in hot copper is asking for pinhole leaks at the fittings."],
      ["Can I use this for drainage or vent piping?", "No. This formula and these verdict bands are for pressurized water supply piping, where the pipe runs full and the flow is driven by pressure. Drainage sizing is a different method entirely - fixture units on the drainage side, pipe slope, and partially full flow - covered by the drainage calculators on this site. Vent piping carries air at near-zero pressure and is sized by developed length and drainage load, not by water velocity at all."]
    ],
    "sources": [
      "Standard velocity-flow relation v = 0.408 Q / d^2 for water in round pipe (plumbing engineering references, e.g. ASPE Plumbing Engineering Design Handbook)",
      "Velocity design bands (4 fps quiet, 8 fps cold-water ceiling, 5 fps hot-water copper practice) from plumbing engineering design guidance",
      "Inside diameter tables: ASTM B88 Type L, ASTM F876 PEX SDR-9, Schedule 40 dimensions"
    ],
    "ref_table": {
      "caption": "Velocity verdict bands used by this tool (pressurized water distribution)",
      "head": ["Velocity", "Verdict", "What it means"],
      "rows": [
        ["Under 4 fps", "Quiet", "Essentially silent; check the pipe is not oversized for the load"],
        ["4 to 8 fps", "Normal design", "Standard design band for distribution piping"],
        ["8 to 10 fps", "Caution", "Audible noise likely; erosion-corrosion risk climbs, worst in copper"],
        ["Over 10 fps", "Bad practice", "Noise, fitting erosion, and water hammer risk - upsize the pipe"]
      ]
    },
    "tests": [
      {"in": {"mode": "velocity", "diameter": 1.025, "flow_gpm": 10},
       "out": {"velocity_out": 3.88, "flow_out": 10},
       "tol": 0.02,
       "note": "Hand-computed from v = 0.408 Q / d^2: 0.408 x 10 / 1.0506 = 3.88 fps."},
      {"in": {"mode": "flow", "diameter": 1.0, "velocity_fps": 5},
       "out": {"flow_out": 12.25, "velocity_out": 5},
       "tol": 0.02,
       "note": "Hand-computed from Q = v d^2 / 0.408: 5 x 1 / 0.408 = 12.25 gpm."},
      {"in": {"mode": "velocity", "diameter": 0.545, "flow_gpm": 5},
       "out": {"velocity_out": 6.87},
       "tol": 0.02,
       "note": "Hand-computed: 0.408 x 5 / (0.545)^2 = 2.04 / 0.297 = 6.87 fps (1/2 in copper Type L bore at 5 gpm)."},
      {"in": {"mode": "flow", "diameter": 2.067, "velocity_fps": 8},
       "out": {"flow_out": 83.8},
       "tol": 0.02,
       "note": "Hand-computed: 8 x (2.067)^2 / 0.408 = 8 x 4.272 / 0.408 = 83.8 gpm - the carrying capacity of a 2 in Schedule 40 bore at the 8 fps ceiling."}
    ],
    "related": ["pipe-velocity", "water-supply-pipe-sizing", "friction-loss"]
  },
  {
    "slug": "pipe-velocity",
    "title": "Pipe Velocity Calculator",
    "cluster": "supply",
    "kind": "calculator",
    "meta": "Velocity in a pipe: pick material and nominal size, enter flow in GPM, and get feet per second, liters per second, and a verdict against copper limits.",
    "summary": "Velocity in fps for a chosen material and size at a given flow, checked against hot and cold copper limits.",
    "inputs": [
      {"id": "material", "label": "Pipe material", "type": "select",
       "options": [["copper", "Copper Type L"], ["pex", "PEX (SDR-9)"], ["pvc", "PVC Schedule 40"], ["steel", "Steel Schedule 40"]],
       "default": "copper",
       "help": "Material sets the inside diameter table - and for copper it also sets the stricter hot-water limit discussed in the verdict."},
      {"id": "size", "label": "Nominal pipe size", "type": "select",
       "options": [["0.25", "1/4 in"], ["0.375", "3/8 in"], ["0.5", "1/2 in"], ["0.75", "3/4 in"], ["1", "1 in"], ["1.25", "1-1/4 in"], ["1.5", "1-1/2 in"], ["2", "2 in"], ["2.5", "2-1/2 in"], ["3", "3 in"], ["4", "4 in"]],
       "default": "1",
       "help": "Not every size exists in every material (PEX stops at 2 in in the table used here). An unavailable combination reports zero with a warning."},
      {"id": "flow_gpm", "label": "Flow rate", "type": "number", "unit": "gpm", "default": 10, "step": 0.1, "min": 0,
       "help": "The flow the pipe has to carry - from a fixture count and Hunter demand, a pump curve, or a measured bucket test."}
    ],
    "outputs": [
      {"id": "velocity_fps", "label": "Velocity", "unit": "fps", "decimals": 2},
      {"id": "flow_lps", "label": "Flow rate", "unit": "liters per second", "decimals": 3},
      {"id": "assessment", "label": "Assessment", "type": "text"}
    ],
    "compute_js": """function compute(v){
  var TABLES = {copper: PP.ID.copperL, pex: PP.ID.pex, pvc: PP.ID.pvc40, steel: PP.ID.steel40};
  var table = TABLES[v.material];
  var id = table ? table[v.size] : null;
  if (id == null) {
    return {velocity_fps: 0, flow_lps: 0, assessment: 'That size is not available in the selected material.', verdict: 'warn', verdict_text: 'That size is not available in the selected material - pick a listed combination.'};
  }
  var q = v.flow_gpm || 0;
  var vel = PP.velocity(q, id);
  var lps = q * 0.0630902;
  var verdict, assess;
  if (vel <= 0) {
    verdict = 'warn';
    assess = 'Enter a flow to get a velocity assessment.';
  } else if (vel <= 5) {
    verdict = 'ok';
    assess = 'Within both common copper limits: at or under 5 fps suits hot water in copper, and it is comfortably under the 8 fps cold-water ceiling for any material here.';
  } else if (vel <= 8) {
    verdict = 'warn';
    assess = 'Fine for cold water (under the 8 fps ceiling), but over the 5 fps limit commonly applied to hot water in copper. If this run carries hot water in copper, upsize it - hot, fast water is the classic recipe for erosion-corrosion pinholes at elbows.';
  } else if (vel <= 10) {
    verdict = 'warn';
    assess = 'Over the 8 fps cold-water ceiling used in normal design. Expect audible flow noise and rising erosion risk. Upsize the pipe for a permanent run.';
  } else {
    verdict = 'bad';
    assess = 'Over 10 fps - bad practice for distribution piping in any of these materials. Noise, fitting erosion, and water hammer risk are all high. Upsize the pipe.';
  }
  return {velocity_fps: vel, flow_lps: lps, assessment: assess, verdict: verdict, verdict_text: assess};
}""",
    "formula_html": "<p>v = 0.408 x Q / d<sup>2</sup>, with Q in gpm and d the inside diameter in inches from the published table for the material (copper Type L per ASTM B88, PEX SDR-9, Schedule 40 for PVC and steel). Flow in liters per second = gpm x 0.06309 (3.78541 liters per gallon, 60 seconds per minute). Verdict limits, stated as the common design practice they are: hot water in copper is commonly held to 5 fps or less because heat plus velocity drives erosion-corrosion; cold water is commonly designed to an 8 fps ceiling; above 10 fps is bad practice in any of these materials.</p>",
    "example_html": "<p>Ten gallons per minute in 1 in copper Type L (ID 1.025 in): v = 0.408 x 10 / 1.0506 = <strong>3.88 fps</strong>, and 10 gpm = 0.631 liters per second. That passes both copper limits with room to spare. Push 8 gpm through 1/2 in copper (ID 0.545 in) instead and velocity hits 0.408 x 8 / 0.297 = 10.99 fps - over every limit on this page. Small pipes reach problem velocities at ordinary fixture flows, which is why a single high-flow fixture on a long 1/2 in branch is such a common noise complaint.</p>",
    "content": {
      "intro": "This calculator answers the velocity question for a real, purchasable pipe: pick the material and nominal size, enter the flow in gallons per minute, and it returns the velocity in feet per second, the same flow in liters per second, and a verdict measured against the limits designers actually use - including the stricter limit for hot water in copper. It differs from the general flow-rate calculator on this site in one way: you never have to look up an inside diameter. The tool carries the published bore for copper Type L, PEX SDR-9, and Schedule 40 PVC and steel, so the answer reflects the pipe you will actually install - including the fact that a nominal 1 in PEX tube has a much smaller bore than 1 in copper and therefore runs much faster at the same flow. Use it when you are choosing a branch size for a known load, checking an existing run that is noisy, or verifying a design against a specification velocity cap.",
      "how": "Velocity is flow divided by cross-sectional area, which in field units is v = 0.408 x Q / d squared. Everything interesting follows from the square: because PEX is sized on its outside diameter with a thick wall, its bore at a given nominal size is roughly 15 percent smaller than copper's, which makes its area about 30 percent smaller and its velocity about 40 percent higher at the same flow and the same nominal label. The verdict compares the result to common practice limits. Cold water in any of these materials is normally designed to stay at or under about 8 feet per second. Hot water in copper gets a tighter, commonly applied limit of 5 fps, because erosion-corrosion - the mechanism behind the familiar pinhole leak at a hot-water elbow - accelerates with both temperature and velocity, and a hot line often runs for long, continuous periods in a recirculation loop. Above 10 fps the tool stops being polite about any material: noise, fitting wear, and water hammer all scale with velocity.",
      "inputs": "Material selects both the inside-diameter table and, for copper, the material-specific caution in the verdict. Nominal size is the trade name; the tool converts it to the true bore behind the scenes - 1 in copper is 1.025 in inside, 1 in PEX is 0.863 in, 1 in Schedule 40 is 1.049 in. Not every combination exists: the PEX table used here stops at 2 in, and PVC and steel start at 1/2 in, and an unavailable pairing reports zero with a warning rather than inventing a diameter. Flow is the gallons per minute the pipe must carry. Get it from the fixture-unit sizing calculator if you are designing, from the equipment nameplate if you are feeding a specific appliance, or from a bucket test if you are measuring an existing system. For a branch serving several fixtures, use the probable simultaneous demand, not the sum of every fixture's full flow - the Hunter demand from the sizing page is the right input.",
      "rules": "The 5 fps hot-copper and 8 fps cold figures are common design practice published across plumbing engineering references and written into many specifications - they are not a single paragraph of model code, and where a project specification, an equipment manufacturer, or your local code sets a velocity limit, that document governs. Some authorities and manufacturers are stricter, particularly for recirculation systems and for specific products like tankless water heaters and softeners. Velocity is also only half the sizing story: a run can satisfy every velocity limit here and still fail on pressure, because friction loss grows even faster than velocity. Check long or heavily loaded runs with the friction loss calculator and the pressure budget before you call a size final. And remember what this tool cannot see: short spikes from quick-closing valves. A run at a legal steady velocity can still hammer if a solenoid valve snaps shut at the end of it - that is a water hammer arrestor question, covered by its own calculator on this site."
    },
    "faq": [
      ["Why does PEX run faster than copper at the same size and flow?", "Because nominal size means different things. Copper tube size describes a tube whose bore is close to the label; PEX uses the same outside diameter as copper tube but with a thick SDR-9 wall, so the bore is much smaller - 0.863 in against 1.025 in at the 1 in size. Same flow through about 71 percent of the area means roughly 40 percent more velocity. It is the most common reason a like-for-like PEX repipe whistles where the copper did not."],
      ["Where does the 5 fps hot-water copper limit come from?", "From erosion-corrosion experience and the design guidance built on it. Hot water is more corrosive to copper, and high velocity strips the protective oxide film, fastest at elbows and tees where the flow turns. The combination shows up as pinhole leaks at hot-water fittings, sometimes within a few years in recirculation systems. Holding hot copper to about 5 fps - and recirculation loops often lower, with balancing - is the widely published preventive practice. It is guidance, not a model-code paragraph, so a stricter project spec still wins."],
      ["My cold-water line runs at 9 fps but only for a few feet. Is that a problem?", "Short, infrequent runs are the least risky case: erosion is a time-at-velocity problem, and a few feet of pipe near a manifold sees the same wear concern at the fittings more than along its length. Noise is the more likely complaint, and hammer if a quick-closing valve ends the run. The verdict bands assume normal distribution runs. If the 9 fps section is short, cold, and feeds an ordinary fixture, most designers would accept it; if it is long, hot, or feeds a solenoid valve, upsize it."],
      ["Does velocity affect water pressure at the fixture?", "Indirectly, yes, and strongly. Friction loss grows with roughly the 1.85 power of flow - nearly with the square - so pushing a pipe to high velocity burns pressure fast. A run can be inside the velocity limits and still lose too much pressure over its length, which is why velocity is a screening check, not a design. Run the friction loss calculator with the same material, size, and flow to see the pressure cost of the choice before you finalize it."]
    ],
    "sources": [
      "Velocity relation v = 0.408 Q / d^2 (ASPE plumbing engineering design references)",
      "Inside diameters: ASTM B88 Type L copper, ASTM F876 PEX SDR-9, Schedule 40 PVC and steel",
      "Hot-water copper velocity limit of 5 fps and cold-water 8 fps ceiling - common published design practice in plumbing engineering references",
      "Unit conversion: 1 US gallon = 3.78541 liters"
    ],
    "ref_table": {
      "caption": "Velocity limits applied by this tool (common design practice)",
      "head": ["Service", "Common limit", "Reason"],
      "rows": [
        ["Hot water in copper", "5 fps", "Heat plus velocity drives erosion-corrosion at fittings"],
        ["Cold water, all materials listed", "8 fps", "Noise and erosion ceiling for normal design"],
        ["Any distribution piping", "10 fps", "Above this: noise, fitting erosion, hammer risk - upsize"]
      ]
    },
    "tests": [
      {"in": {"material": "copper", "size": "1", "flow_gpm": 10},
       "out": {"velocity_fps": 3.88, "flow_lps": 0.631},
       "tol": 0.02,
       "note": "Hand-computed: ID 1.025 in; 0.408 x 10 / 1.0506 = 3.88 fps; 10 gpm x 0.06309 = 0.631 L/s."},
      {"in": {"material": "copper", "size": "0.5", "flow_gpm": 8},
       "out": {"velocity_fps": 10.99},
       "tol": 0.02,
       "note": "Hand-computed: ID 0.545 in; 0.408 x 8 / 0.297 = 10.99 fps - over every limit on the page."},
      {"in": {"material": "pex", "size": "0.75", "flow_gpm": 5},
       "out": {"velocity_fps": 4.53},
       "tol": 0.02,
       "note": "Hand-computed: PEX 3/4 in ID 0.671 in; 0.408 x 5 / 0.450 = 4.53 fps."},
      {"in": {"material": "pvc", "size": "2", "flow_gpm": 40},
       "out": {"velocity_fps": 3.82},
       "tol": 0.02,
       "note": "Hand-computed: Sch 40 2 in ID 2.067 in; 0.408 x 40 / 4.272 = 3.82 fps."}
    ],
    "related": ["pipe-flow-rate", "friction-loss", "water-supply-pipe-sizing"]
  },
  {
    "slug": "friction-loss",
    "title": "Pipe Friction Loss Calculator (Hazen-Williams)",
    "cluster": "supply",
    "kind": "calculator",
    "meta": "Hazen-Williams friction loss for copper, PEX, PVC, and steel: psi and feet of head per 100 ft, plus total loss over your run including fitting allowance.",
    "summary": "Pressure lost to friction over a run, per 100 ft and total, including a fittings allowance.",
    "inputs": [
      {"id": "material", "label": "Pipe material and condition", "type": "select",
       "options": [["copper", "Copper (C = 130)"], ["pex", "PEX (C = 140)"], ["pvc", "PVC (C = 140)"], ["steel_new", "Steel, new (C = 120)"], ["steel_aged", "Steel, aged / corroded (C = 100)"]],
       "default": "copper",
       "help": "The option sets both the inside diameter table and the Hazen-Williams C factor. Aged steel is rougher inside, so the same pipe loses much more pressure - that is the C factor dropping from 120 to 100."},
      {"id": "size", "label": "Nominal pipe size", "type": "select",
       "options": [["0.375", "3/8 in"], ["0.5", "1/2 in"], ["0.75", "3/4 in"], ["1", "1 in"], ["1.25", "1-1/4 in"], ["1.5", "1-1/2 in"], ["2", "2 in"], ["2.5", "2-1/2 in"], ["3", "3 in"], ["4", "4 in"]],
       "default": "1",
       "help": "The tool looks up the true inside diameter for the material: copper Type L, PEX SDR-9, or Schedule 40."},
      {"id": "flow_gpm", "label": "Flow rate", "type": "number", "unit": "gpm", "default": 10, "step": 0.1, "min": 0,
       "help": "Design flow through the run - usually the Hunter demand for the fixtures downstream of it."},
      {"id": "length_ft", "label": "Pipe run length", "type": "number", "unit": "feet", "default": 100, "step": 1, "min": 0,
       "help": "Developed length of straight pipe, measured along the run."},
      {"id": "fittings_ft", "label": "Fittings equivalent length", "type": "number", "unit": "feet", "default": 0, "step": 1, "min": 0,
       "help": "Elbows, tees, and valves expressed as extra feet of straight pipe. A common field allowance is to add 50 percent of the run length when you have not counted fittings one by one. Enter that allowance here as feet."}
    ],
    "outputs": [
      {"id": "psi_per100", "label": "Friction loss", "unit": "psi per 100 ft", "decimals": 2},
      {"id": "ft_per100", "label": "Friction loss", "unit": "ft of head per 100 ft", "decimals": 2},
      {"id": "total_psi", "label": "Total loss over the run", "unit": "psi", "decimals": 2},
      {"id": "total_ft", "label": "Total loss over the run", "unit": "ft of head", "decimals": 2}
    ],
    "compute_js": """function compute(v){
  var CMAP = {copper: PP.C.copper, pex: PP.C.pex, pvc: PP.C.pvc, steel_new: PP.C.steelNew, steel_aged: PP.C.steelAged};
  var TMAP = {copper: PP.ID.copperL, pex: PP.ID.pex, pvc: PP.ID.pvc40, steel_new: PP.ID.steel40, steel_aged: PP.ID.steel40};
  var table = TMAP[v.material];
  var id = table ? table[v.size] : null;
  var C = CMAP[v.material];
  if (id == null || C == null) {
    return {psi_per100: 0, ft_per100: 0, total_psi: 0, total_ft: 0, verdict: 'warn', verdict_text: 'That size is not available in the selected material - pick a listed combination.'};
  }
  var q = v.flow_gpm || 0;
  var psi100 = PP.hwPsiPer100(q, C, id);
  var ft100 = PP.hwFtPer100(q, C, id);
  var totalLen = (v.length_ft || 0) + (v.fittings_ft || 0);
  var totalPsi = psi100 * totalLen / 100;
  var totalFt = ft100 * totalLen / 100;
  var verdict = 'ok';
  var vtext = 'At ' + PP.fmt(q, 1) + ' gpm this run loses ' + PP.fmt(psi100, 2) + ' psi per 100 ft; over ' + PP.fmt(totalLen, 0) + ' ft of pipe plus fittings allowance that is ' + PP.fmt(totalPsi, 2) + ' psi total. Carry that figure into the pressure budget to see what is left at the fixture.';
  if (q > 0 && psi100 > 10) { verdict = 'warn'; vtext += ' Over 10 psi per 100 ft is steep for distribution piping - check the velocity and consider upsizing.'; }
  return {psi_per100: psi100, ft_per100: ft100, total_psi: totalPsi, total_ft: totalFt, verdict: verdict, verdict_text: vtext};
}""",
    "formula_html": "<p>Hazen-Williams, in the standard published form used by plumbing and fire-protection references: head loss per 100 ft = 0.002083 x 100 x (100/C)<sup>1.852</sup> x Q<sup>1.852</sup> / d<sup>4.8655</sup>, with Q in gpm and d the inside diameter in inches. Psi per 100 ft = feet of head per 100 ft x 0.4333. C factors used here: copper 130, PEX 140, PVC 140, new steel 120, aged steel 100. Total loss scales linearly with length: multiply the per-100-ft figure by (pipe length + fittings equivalent length) / 100.</p>",
    "example_html": "<p>Published-chart check: 10 gpm in 1 in copper Type L (C = 130, ID 1.025 in). The formula gives about 8.08 ft of head per 100 ft, which is <strong>about 3.5 psi per 100 ft</strong> - matching the 3.3 to 3.5 psi per 100 ft that published copper friction charts show for this flow and size. Now run 10 gpm through 100 ft of that pipe with a 50 ft fittings allowance: the total is 3.5 x 1.5 = about 5.25 psi gone to friction before the water reaches the fixture - a number that belongs in every pressure budget for a long run.</p>",
    "content": {
      "intro": "Every foot of pipe and every fitting taxes the water flowing through it, and this calculator adds up the tax. Enter the material, nominal size, design flow, run length, and a fittings allowance, and it returns the friction loss four ways: psi per 100 feet, feet of head per 100 feet, and the total psi and head lost over your whole run. Those totals are the friction line of the pressure budget - the number that decides whether a long run to a far or high fixture still delivers usable pressure, and whether the pipe size you picked on velocity grounds survives contact with a real building layout. The tool uses the Hazen-Williams equation, the standard friction method for water distribution piping, with the published C factors and the true inside diameters for copper Type L, PEX, PVC, and new or aged steel, so a corroded old steel main is charged the much higher loss it actually produces.",
      "how": "Hazen-Williams says friction loss grows with roughly the 1.85 power of flow and falls with roughly the 4.87 power of diameter, scaled by a roughness coefficient C - higher C means smoother pipe and less loss. The practical consequences are brutal and worth memorizing: double the flow and the loss nearly quadruples (about 3.6 times); drop one pipe size and the loss can triple; let steel corrode from C 120 to C 100 and the same run loses about 40 percent more pressure at the same flow. Fittings are handled the way the trade has always handled them, as equivalent length - each elbow, tee, and valve is charged as if it were a few extra feet of straight pipe, and the total developed length (pipe plus equivalent length) is what the per-100-ft rate is applied to. The tool reports loss both as psi and as feet of head because pump work is done in head and system budgeting is usually done in psi; the conversion is 0.4333 psi per foot of head.",
      "inputs": "Material and condition set two things at once: the inside diameter table and the C factor. Copper is C 130, PEX and PVC are C 140 (smooth plastic), new steel is C 120, and aged steel is C 100 - pick aged for any steel that has been in service long enough to tuberculate, which is most of it. Size is nominal; the tool looks up the real bore, which is why PEX loses more than copper at the same label (smaller bore beats smoother wall). Flow is the design gpm through this run - the Hunter demand for everything downstream, not the sum of nameplate flows. Run length is the developed length of pipe along its path, including verticals. Fittings equivalent length is your allowance in feet: count fittings against a published equivalent-length table if you have the patience, or use the common field allowance of adding about 50 percent of the run length on a typical fitting-heavy residential or light commercial run, and enter that many feet here. Valves matter - a gate valve costs little, a globe valve or a pressure-reducing valve costs a great deal, and equipment losses (meter, backflow preventer, softener, heater) are separate fixed psi losses that belong in the pressure budget, not in this fittings allowance.",
      "rules": "Hazen-Williams is an empirical equation fitted to water at ordinary temperatures in turbulent flow, which covers nearly all building distribution work; it is the method behind the friction charts in the code books and the ASPE handbook. It is not the right tool for very viscous fluids, laminar trickles, or precise fire-sprinkler hydraulics on a stamped design, where the governing standard and the designer's own calculation control. Treat the C factor honestly: designing an old steel system at C 140 because the chart looks better is how buildings end up starved at the top floor. Remember also what friction loss is not - it does not include elevation (0.433 psi per foot of rise, handled in the pressure budget), and it does not include the fixed losses through the meter, PRV, and backflow preventer. Finally, sanity-check the rate itself: sustained losses much above about 10 psi per 100 ft usually mean the pipe is undersized for the flow, whatever the total length says. Local code and the project engineer govern the final design; this page gives you the defensible planning number to bring to that conversation."
    },
    "faq": [
      ["Why does aged steel lose so much more pressure than new steel?", "Corrosion roughens the bore and builds tubercles that shrink it. Hazen-Williams captures the roughness with the C factor: new steel is designed at about C 120, and aged, corroded steel at about C 100 or lower. At the same flow and size, dropping C from 120 to 100 raises the loss by roughly 40 percent - and that is before allowing for the reduced bore, which this tool does not model. On a repipe estimate, that gap is often the whole reason the old system underperforms: the pump or street pressure did not change, the pipe's friction did."],
      ["How do I estimate the fittings equivalent length?", "Two ways. The careful way is a published equivalent-length table: a standard elbow, tee, or valve in each size is listed as so many feet of straight pipe, and you add them up. The field way is an allowance - about 50 percent of the developed run length covers a typical fitting count on residential and light commercial work. Long-radius elbows cost less than standard elbows, a tee run straight through costs little while a tee turning the flow costs much more, and globe-pattern valves cost the most of all. When the run is long or the pressure margin is thin, count the fittings properly."],
      ["What is a reasonable friction loss rate to design to?", "There is no single code number, but working designers keep distribution runs in the low single digits of psi per 100 ft where they can, and get suspicious past roughly 10 psi per 100 ft, where velocity is usually also excessive. The real test is the budget: add the total friction loss to elevation and equipment losses and see what residual pressure survives at the worst fixture. A short run can afford a steep rate; a 300 ft run cannot. That is why this tool always reports the total over your length alongside the rate."],
      ["Should the meter and backflow preventer go in the fittings allowance?", "No - they are not equivalent-length items. A meter, a reduced-pressure backflow preventer, a PRV, and a water softener each have a manufacturer-published pressure loss at a given flow, often 5 to 15 psi for a backflow preventer at design flow, and those fixed losses belong as their own line in the pressure budget. Putting them in as a few feet of pipe understates them badly. Get the loss at your design flow from the manufacturer's curve for the exact model and size."]
    ],
    "sources": [
      "Hazen-Williams equation, standard published form (ASPE Plumbing Engineering Design Handbook; Engineering ToolBox friction tables)",
      "Hazen-Williams C factors: copper 130, PEX 140, PVC 140, steel new 120, steel aged 100 - published design values",
      "Verification: 10 gpm in 1 in Type L copper reads about 3.3-3.5 psi per 100 ft on published copper friction charts; the formula here gives about 3.5",
      "Inside diameters: ASTM B88 Type L, ASTM F876 PEX SDR-9, Schedule 40 dimensions"
    ],
    "ref_table": {
      "caption": "Hazen-Williams C factors used by this tool",
      "head": ["Material / condition", "C factor", "Note"],
      "rows": [
        ["Copper", "130", "Standard design value for copper tube"],
        ["PEX", "140", "Smooth plastic; smaller bore offsets the smooth wall"],
        ["PVC", "140", "Smooth plastic"],
        ["Steel, new", "120", "Clean black or galvanized steel"],
        ["Steel, aged", "100", "Corroded / tuberculated steel in service"]
      ]
    },
    "tests": [
      {"in": {"material": "copper", "size": "1", "flow_gpm": 10, "length_ft": 100, "fittings_ft": 0},
       "out": {"psi_per100": 3.50, "ft_per100": 8.08, "total_psi": 3.50},
       "tol": 0.1,
       "note": "Published copper friction charts read about 3.3-3.5 psi per 100 ft at 10 gpm in 1 in Type L; the Hazen-Williams formula (C=130, ID 1.025) gives about 3.50 psi / 8.08 ft per 100 ft."},
      {"in": {"material": "copper", "size": "1", "flow_gpm": 10, "length_ft": 100, "fittings_ft": 50},
       "out": {"total_psi": 5.25},
       "tol": 0.1,
       "note": "Same run with a 50 ft fittings allowance: 3.50 psi per 100 ft x 150 ft / 100 = 5.25 psi total."},
      {"in": {"material": "pvc", "size": "2", "flow_gpm": 40, "length_ft": 200, "fittings_ft": 0},
       "out": {"psi_per100": 1.31, "total_psi": 2.62},
       "tol": 0.05,
       "note": "Hand-computed with Hazen-Williams (C=140, ID 2.067 in): about 3.03 ft head per 100 ft = 1.31 psi per 100 ft; x 200 ft = 2.62 psi."},
      {"in": {"material": "steel_aged", "size": "1", "flow_gpm": 10, "length_ft": 100, "fittings_ft": 0},
       "out": {"psi_per100": 5.09},
       "tol": 0.05,
       "note": "Hand-computed with Hazen-Williams (C=100, Sch 40 ID 1.049 in): about 11.74 ft per 100 ft = 5.09 psi per 100 ft - the corrosion penalty versus copper at the same flow (3.50 psi per 100 ft)."}
    ],
    "related": ["pressure-budget", "pipe-velocity", "water-supply-pipe-sizing"]
  },
  {
    "slug": "pressure-budget",
    "title": "Water Pressure Budget Calculator",
    "cluster": "supply",
    "kind": "calculator",
    "meta": "Will the top fixture still have pressure? Subtract elevation, meter/PRV, and friction losses from street pressure and see what is left for the fixture.",
    "summary": "Residual pressure at the worst fixture after elevation, equipment, and friction losses.",
    "inputs": [
      {"id": "static_psi", "label": "Street / static pressure at the building", "type": "number", "unit": "psi", "default": 80, "step": 1, "min": 0,
       "help": "Measured with a gauge on a hose bibb or laundry tap with nothing running, or the figure the water utility gives you. Use the low end of the range if pressure swings during the day."},
      {"id": "rise_ft", "label": "Elevation rise to the highest fixture", "type": "number", "unit": "feet", "default": 20, "step": 1, "min": 0,
       "help": "Vertical distance from the meter or pressure gauge up to the highest fixture the run serves. Water loses 0.433 psi for every foot it climbs."},
      {"id": "meter_loss", "label": "Meter + PRV + backflow loss", "type": "number", "unit": "psi", "default": 5, "step": 0.5, "min": 0,
       "help": "Combined loss through the meter, pressure-reducing valve, and backflow preventer at your design flow, from the manufacturers' curves. A reduced-pressure backflow preventer alone can cost 5 to 15 psi at flow - do not guess zero."},
      {"id": "friction_loss", "label": "Friction loss in the piping", "type": "number", "unit": "psi", "default": 10, "step": 0.5, "min": 0,
       "help": "Total friction loss from the meter to the worst fixture at design flow. Get it from the friction loss calculator on this site - same material, size, flow, and length as the run you are checking."},
      {"id": "required_psi", "label": "Residual pressure the fixture requires", "type": "number", "unit": "psi", "default": 15, "step": 1, "min": 0,
       "help": "Guidance: a flush-tank water closet fills acceptably at about 8 psi residual; most ordinary fixtures want about 15 psi at flow; flushometer valves typically need 15 to 25 psi at the valve while flowing, per the valve manufacturer. Default here is 15 psi."}
    ],
    "outputs": [
      {"id": "elevation_loss", "label": "Elevation loss", "unit": "psi", "decimals": 2},
      {"id": "total_losses", "label": "Total losses", "unit": "psi", "decimals": 2},
      {"id": "residual_psi", "label": "Residual pressure at the fixture", "unit": "psi", "decimals": 2},
      {"id": "assessment", "label": "Assessment", "type": "text"}
    ],
    "compute_js": """function compute(v){
  var elev = (v.rise_ft || 0) * 0.433;
  var total = elev + (v.meter_loss || 0) + (v.friction_loss || 0);
  var residual = (v.static_psi || 0) - total;
  var req = v.required_psi || 0;
  var verdict, assess;
  if (residual >= req) {
    verdict = 'ok';
    assess = 'Works on paper: ' + PP.fmt(residual, 2) + ' psi remains at the fixture against a requirement of ' + PP.fmt(req, 0) + ' psi, a margin of ' + PP.fmt(residual - req, 2) + ' psi. Keep some margin for pressure swings and aging pipe if you can.';
  } else if (residual >= req - 5) {
    verdict = 'warn';
    assess = 'Short, but close: ' + PP.fmt(residual, 2) + ' psi remains against a requirement of ' + PP.fmt(req, 0) + ' psi - within 5 psi of making it. Upsizing the longest or smallest run, or trimming a loss item, will usually close a gap this size.';
  } else {
    verdict = 'bad';
    assess = 'Does not work: only ' + PP.fmt(residual, 2) + ' psi remains at the fixture against a requirement of ' + PP.fmt(req, 0) + ' psi. Upsize piping to cut friction, reduce elevation losses where possible, or plan on a booster pump.';
  }
  return {elevation_loss: elev, total_losses: total, residual_psi: residual, assessment: assess, verdict: verdict, verdict_text: assess};
}""",
    "formula_html": "<p>Residual pressure = static pressure - elevation loss - meter/PRV/backflow loss - friction loss. Elevation loss = rise in feet x 0.433 psi per foot (the weight of a one-foot column of water). The budget passes when the residual pressure at the fixture, while the design flow is running, is at least the pressure that fixture needs to work: roughly 8 psi for a flush-tank water closet, about 15 psi for ordinary fixtures, and 15 to 25 psi for flushometer valves per their manufacturers.</p>",
    "example_html": "<p>Worked budget: street pressure 80 psi, highest fixture 20 ft above the meter, meter and PRV loss 5 psi, friction loss 10 psi, fixture requirement 15 psi. Elevation loss = 20 x 0.433 = 8.66 psi. Total losses = 8.66 + 5 + 10 = 23.66 psi. Residual = 80 - 23.66 = <strong>56.34 psi</strong> at the fixture - comfortably over the 15 psi requirement, with margin to spare. That same building on a 40 psi street would land at 16.34 psi: technically passing, with almost no margin for a bad day, which is exactly the situation this budget exists to catch before the pipe goes in.</p>",
    "content": {
      "intro": "A pressure budget answers the only question that matters at the far end of a system: after the water climbs the building and pays every loss along the way, is there still enough pressure left at the worst fixture while water is actually flowing? This calculator does that arithmetic in one place. Enter the street or static pressure, the elevation rise to the highest fixture, the combined loss through the meter, PRV, and backflow preventer, the friction loss in the piping at design flow, and the residual pressure the fixture needs - and it returns the elevation loss, the total losses, the residual pressure, and a verdict: pass, close, or fail. It is the natural last step of a sizing job, after the fixture-unit calculator has set the demand and the friction loss calculator has priced the piping. A system can have a correctly sized main and still fail this budget, and finding that out here costs nothing; finding it out after rough-in costs a booster pump.",
      "how": "The method is simple bookkeeping with one physical constant. Water weighs enough that every foot of vertical rise costs 0.433 psi, so a fixture 30 ft above the meter starts 13 psi in the hole before anything flows. Equipment losses come next: the meter, a pressure-reducing valve, and especially a reduced-pressure backflow preventer each take a published bite at a given flow - read them off the manufacturers' curves at your design flow, because a backflow preventer that costs 4 psi at 10 gpm can cost 12 psi at 30 gpm. Friction loss is the flow-dependent loss in the pipe and fittings themselves, taken from the friction loss calculator for the actual run. Subtract all three from the static pressure and what remains is the residual (flowing) pressure at the fixture. Compare it to what the fixture needs while flowing - not standing still - because a flushometer valve that shows 60 psi on a static gauge can still fail to flush if the flowing residual at the valve drops under its minimum.",
      "inputs": "Static pressure is the no-flow pressure at the building, best measured with a gauge at the lowest convenient tap with everything off, ideally at a low-demand and a high-demand time of day; design to the low reading, not the best one. Elevation rise is the vertical distance from the meter (or from where you measured pressure) to the highest fixture served - measure floor to floor and add the fixture height; only vertical distance counts, horizontal runs cost friction, not elevation. Meter plus PRV plus backflow loss is a single combined line here: add the three manufacturers' losses at your design flow and enter the sum. Friction loss should come straight from the friction loss calculator using the longest, worst run - usually the highest and farthest fixture, which is also the one this budget is checking. Required residual pressure defaults to 15 psi, a fair figure for ordinary fixtures; use about 8 psi when the governing fixture is a flush-tank water closet, and 15 to 25 psi - the valve manufacturer's number - when it is a flushometer.",
      "rules": "A budget that passes with a wide margin is a design; a budget that passes by a pound or two is a hope. Street pressure varies by time of day, season, and what the utility does over the next decade, pipe friction rises as steel ages, and a PRV drifts - experienced designers keep a cushion, and this tool calls anything within 5 psi short of the requirement a warning rather than a pass/fail coin flip. Know the traps: static pressure measured at noon on a quiet street can be 10 to 20 psi higher than the same tap at the evening peak; a PRV set to 60 psi caps your starting pressure at 60 no matter what the street offers; and code in most jurisdictions requires a PRV once static pressure exceeds 80 psi, which also means expansion control on the closed system. If the budget fails, the honest fixes in order are: upsize the piping to cut friction (usually the cheapest pressure you can buy), verify the equipment losses and upsize an undersized backflow preventer or meter, and only then price a booster pump with its own code and backflow implications. Local code and the fixture and valve manufacturers' minimums govern - this page is the planning arithmetic, not the permit set."
    },
    "faq": [
      ["What is the difference between static and residual pressure?", "Static pressure is what a gauge reads with no water flowing - the full street pressure, minus elevation. Residual pressure is what remains at a fixture while water is flowing at the design rate, after friction and equipment losses are subtracted. Fixtures live on residual pressure: a shower that shows 70 psi static can deliver a weak, temperature-unstable shower if long small piping burns 40 psi getting there at flow. Every sizing decision on this site is ultimately about protecting residual pressure."],
      ["How much pressure does a flushometer valve really need?", "Typically 15 to 25 psi at the valve while it is flowing, with the exact minimum set by the valve manufacturer for the model and flush volume - and it needs that pressure at the end of a short, very high flow pulse, which is why flushometer branches are sized generously and why the UPC handles them under their own section instead of the fixture-unit table. A budget that leaves a flushometer only a few psi over its minimum will produce lazy, incomplete flushes at peak demand even though the static gauge looks fine."],
      ["My budget fails by a few psi. What is the cheapest fix?", "Usually pipe size. Friction loss falls with roughly the fifth power of diameter, so stepping the longest or smallest section up one size often buys back several psi for the cost of one pipe size on one run - far cheaper than a booster pump and its maintenance. Next, check the equipment line: an undersized backflow preventer or a meter at the top of its range can be eating 10 psi that a one-size-larger device returns. Only after those are exhausted does a booster pump make sense, and it brings backflow, electrical, and noise questions of its own."],
      ["Should I design to the highest pressure I measured?", "No - design to the lowest pressure you can reasonably expect. Measure at peak demand times (morning and evening), ask the utility for the low end of the range in your area if they publish it, and remember that new development upstream only lowers it. A system budgeted at the best pressure you ever saw will underperform every day the street is below that number. The mirror-image mistake also exists: if static pressure is over 80 psi, most codes require a PRV, and then your budget must start from the PRV setting, not the street pressure."]
    ],
    "sources": [
      "Elevation pressure relation: 0.433 psi per foot of water column (standard hydraulic reference)",
      "Fixture residual pressure guidance: flush-tank water closet about 8 psi; flushometer valves 15-25 psi at flow per valve manufacturers (e.g. Sloan) published minimums",
      "Code context: PRV required where static pressure exceeds 80 psi (IPC 604.8 / UPC 608.2 pattern); local amendments govern"
    ],
    "ref_table": {
      "caption": "Typical residual pressure requirements at flow (guidance - manufacturer minimums govern)",
      "head": ["Fixture", "Residual psi at flow", "Note"],
      "rows": [
        ["Water closet, flush tank", "About 8", "Fills slowly below this; still flushes"],
        ["Lavatory / sink faucets", "About 8-15", "Aerator flow falls off below this"],
        ["Shower", "About 15", "Pressure balance and comfort suffer below this"],
        ["Flushometer valve", "15-25", "Use the valve manufacturer's figure for the model"],
        ["Hose bibb", "About 15", "Spray and irrigation performance drop below this"]
      ]
    },
    "tests": [
      {"in": {"static_psi": 80, "rise_ft": 20, "meter_loss": 5, "friction_loss": 10, "required_psi": 15},
       "out": {"elevation_loss": 8.66, "total_losses": 23.66, "residual_psi": 56.34},
       "tol": 0.01,
       "note": "Hand-computed: elevation 20 x 0.433 = 8.66 psi; total 8.66+5+10 = 23.66; residual 80-23.66 = 56.34 psi, verdict ok."},
      {"in": {"static_psi": 60, "rise_ft": 30, "meter_loss": 3, "friction_loss": 8, "required_psi": 15},
       "out": {"residual_psi": 36.01},
       "tol": 0.01,
       "note": "Hand-computed: elevation 30 x 0.433 = 12.99; residual 60-12.99-3-8 = 36.01 psi."},
      {"in": {"static_psi": 40, "rise_ft": 40, "meter_loss": 5, "friction_loss": 10, "required_psi": 15},
       "out": {"residual_psi": 7.68},
       "tol": 0.01,
       "note": "Hand-computed: elevation 40 x 0.433 = 17.32; residual 40-17.32-5-10 = 7.68 psi - more than 5 psi under the requirement, verdict bad."},
      {"in": {"static_psi": 35, "rise_ft": 10, "meter_loss": 3, "friction_loss": 10, "required_psi": 20},
       "out": {"residual_psi": 17.67},
       "tol": 0.01,
       "note": "Hand-computed: elevation 10 x 0.433 = 4.33; residual 35-4.33-3-10 = 17.67 psi - within 5 psi under a 20 psi flushometer requirement, verdict warn."}
    ],
    "related": ["friction-loss", "water-supply-pipe-sizing", "psi-to-gpm-orifice"]
  },
  {
    "slug": "psi-to-gpm-orifice",
    "title": "Orifice Flow Calculator (PSI to GPM)",
    "cluster": "supply",
    "kind": "calculator",
    "meta": "Flow through an orifice from pressure, or pressure needed for a flow: the standard NFPA orifice equation Q = 29.83 x Cd x d squared x square root of P.",
    "summary": "Convert between pressure and flow through an orifice, nozzle, or open outlet with the NFPA equation.",
    "inputs": [
      {"id": "mode", "label": "Solve for", "type": "select",
       "options": [["flow", "Flow - I know the pressure"], ["pressure", "Pressure - I know the flow"]],
       "default": "flow",
       "help": "Pick the quantity to calculate. Enter the other quantity below; the field you are solving for is ignored."},
      {"id": "diameter", "label": "Orifice diameter", "type": "number", "unit": "inches", "default": 0.5, "step": 0.01, "min": 0,
       "help": "The actual bore of the orifice, nozzle, or outlet - measure it or take it from the manufacturer. Flow goes with the square of this number, so a small measurement error is a big flow error."},
      {"id": "cd", "label": "Discharge coefficient (Cd)", "type": "number", "unit": "", "default": 0.8, "step": 0.01, "min": 0,
       "help": "Typical values: about 0.80 to 0.90 for a rounded orifice or smooth nozzle, about 0.62 for a sharp-edged orifice. Default 0.80. Use the manufacturer's coefficient when one is published."},
      {"id": "pressure_psi", "label": "Pressure at the orifice", "type": "number", "unit": "psi", "default": 64, "step": 1, "min": 0,
       "help": "Residual (flowing) pressure at the orifice, used when solving for flow. This is the pressure while discharging, not the static pressure with the outlet closed."},
      {"id": "flow_gpm", "label": "Flow through the orifice", "type": "number", "unit": "gpm", "default": 47.73, "step": 0.1, "min": 0,
       "help": "Used when solving for pressure."}
    ],
    "outputs": [
      {"id": "flow_out", "label": "Flow through the orifice", "unit": "gpm", "decimals": 2},
      {"id": "pressure_out", "label": "Pressure at the orifice", "unit": "psi", "decimals": 2}
    ],
    "compute_js": """function compute(v){
  var d = v.diameter || 0;
  var cd = v.cd || 0;
  var q, p;
  if (!(d > 0) || !(cd > 0)) {
    return {flow_out: 0, pressure_out: 0, verdict: 'warn', verdict_text: 'Enter an orifice diameter and a discharge coefficient greater than zero.'};
  }
  if (v.mode === 'pressure') {
    q = v.flow_gpm || 0;
    var denom = 29.83 * cd * d * d;
    p = Math.pow(q / denom, 2);
  } else {
    p = v.pressure_psi || 0;
    q = 29.83 * cd * d * d * Math.sqrt(p);
  }
  return {flow_out: q, pressure_out: p, verdict: 'ok', verdict_text: 'At Cd ' + PP.fmt(cd, 2) + ' and a ' + PP.fmt(d, 3) + ' in orifice, ' + PP.fmt(p, 1) + ' psi drives ' + PP.fmt(q, 1) + ' gpm. Remember the pressure in this equation is the flowing (residual) pressure at the orifice itself.'};
}""",
    "formula_html": "<p>Q = 29.83 x Cd x d<sup>2</sup> x &radic;P - the standard orifice equation used across NFPA fire-protection hydraulics and plumbing nozzle work. Q is flow in gpm, d is the orifice diameter in inches, P is the residual pressure at the orifice in psi, and Cd is the discharge coefficient that accounts for the orifice shape: roughly 0.80-0.90 for a rounded orifice or smooth nozzle, about 0.62 for a sharp-edged hole. Solved for pressure: P = (Q / (29.83 x Cd x d<sup>2</sup>))<sup>2</sup>. Flow rises with the square root of pressure - quadrupling the pressure only doubles the flow.</p>",
    "example_html": "<p>Hand check with round numbers: a 1/2 in orifice, Cd 0.80, at 64 psi. Q = 29.83 x 0.80 x (0.5)<sup>2</sup> x &radic;64 = 29.83 x 0.80 x 0.25 x 8 = <strong>47.7 gpm</strong>. That is the discharge of a wide-open half-inch outlet at a healthy street pressure - a useful reality check on how much water an open pipe end can actually deliver, and why a broken 1/2 in line floods a building so fast. Run it backwards: to push the same 47.7 gpm through a sharp-edged hole (Cd 0.62) of the same size takes (47.7 / (29.83 x 0.62 x 0.25))<sup>2</sup> = about 107 psi - the coefficient matters as much as the pressure.</p>",
    "content": {
      "intro": "This calculator works the orifice equation in both directions: give it an orifice diameter, a discharge coefficient, and a pressure, and it returns the flow; give it the flow instead and it returns the pressure that flow requires. It is the right tool for a family of everyday questions that the pipe-sizing tables do not answer: How much will this open outlet, hose nozzle, test header, or broken line actually discharge? What pressure do I need at a nozzle to get a target flow? What will this pitot reading on a hydrant or a drain outlet mean in gallons per minute? The equation is the one standardized in NFPA hydraulics - the same form used for sprinkler K-factor work, hydrant flow testing, and nozzle calculations - applied here to plain plumbing outlets. Both answers are shown every time, so you can see the pressure-flow pair as a set and judge whether the supply you have can really produce the flow you want.",
      "how": "Flow through an orifice is driven by the pressure difference across it, and the physics gives a square-root law: flow is proportional to the orifice area (diameter squared) times the square root of pressure, times a coefficient that captures how cleanly the hole lets water through. The constant 29.83 bundles the unit conversions and the density of water. The square root is the part to internalize: doubling pressure does not double flow - it raises flow by about 41 percent - and doubling flow takes four times the pressure. That is why chasing flow by cranking a PRV or a pump quickly runs out of road, and why the discharge coefficient matters so much: a smooth, rounded nozzle at Cd 0.90 passes about 45 percent more water than a sharp-edged hole at Cd 0.62, at the same size and pressure, because the sharp edge makes the jet contract and waste energy. The pressure in the equation is the residual pressure at the orifice while it is discharging - the number a pitot gauge reads in the stream, or the flowing pressure at the outlet - never the static pressure with everything closed.",
      "inputs": "Mode selects the unknown: flow from a known pressure, or the pressure a known flow requires. Orifice diameter is the true bore in inches, measured or from the manufacturer - because flow scales with diameter squared, a 10 percent error in diameter is a 21 percent error in flow, so calipers beat guesses. The discharge coefficient defaults to 0.80, a fair middle value for a rounded orifice or a typical nozzle; use about 0.90 for a well-rounded smooth bore, 0.80 to 0.85 for ordinary outlets and hose nozzles, and about 0.62 for a sharp-edged hole such as a drilled plate or a sheared pipe end. When a manufacturer publishes a coefficient - or a K-factor, which is this same equation rearranged - use theirs. Pressure is the residual psi at the orifice while flowing; flow is US gallons per minute. Enter the pair you know and read the solved partner in the results.",
      "rules": "Three cautions keep this equation honest. First, residual versus static: the formula wants the pressure at the orifice during discharge. If all you have is a static reading, the real flow will be lower, because the piping between the gauge and the orifice loses pressure as soon as water moves - sometimes a great deal on a long or small run. Flow-test results (hydrants, drain tests) are always recorded as a static/residual pair for exactly this reason. Second, the coefficient is a property of the specific outlet geometry: applying 0.90 to a corroded, sharp, or partially obstructed outlet overstates flow badly, and old outlets are guilty until proven innocent - when the answer matters, calibrate with a bucket test. Third, this is a free-discharge equation: it assumes the orifice discharges against atmospheric pressure. Submerged outlets and back-pressured discharges need the differential pressure across the orifice, not the upstream pressure alone. NFPA standards govern fire-protection design work done under them; this page is the shared hydraulics, offered for planning and field checks."
    },
    "faq": [
      ["Why does flow only double when pressure quadruples?", "Because kinetic energy, not flow, is proportional to pressure. Pressure sets the velocity of the jet - velocity grows with the square root of pressure - and flow is velocity times area. So flow grows with the square root too: four times the pressure, twice the velocity, twice the flow. It is also why pressure is an expensive way to buy flow, and why a modest pressure increase fixes a marginal fixture but never rescues a badly undersized system."],
      ["What Cd should I use for a hose nozzle or an open pipe end?", "For a smooth, manufactured nozzle, start with the manufacturer's coefficient if published; otherwise 0.85 to 0.90 is a fair estimate for a well-rounded nozzle, and about 0.80 for a typical hose nozzle or a clean cut pipe end discharging freely. A rough, corroded, or sharp-edged opening belongs near 0.62 to 0.70. The spread between those guesses is roughly plus or minus 20 percent of flow, which is why a bucket test beats the table whenever the number will be relied on."],
      ["How does this relate to a sprinkler or fitting K-factor?", "It is the same equation rearranged. A K-factor is defined by Q = K x square root of P, so K = 29.83 x Cd x d squared for an equivalent round orifice. A standard K5.6 sprinkler head behaves like an orifice of about 1/2 in with an effective coefficient folded into the listed K. Use listed K-factors for listed devices - they are tested values - and use this calculator for unlisted outlets, nozzles, and test orifices where no K is published."],
      ["Can I use this for a leaking or broken pipe?", "As an estimate, yes - it is the standard way to size up a discharge: estimate the effective opening, pick a conservative coefficient (a torn or corroded break is sharp-edged, so 0.62 to 0.70), and use the flowing pressure if you can get it. The result is usually sobering: a clean 1/2 in opening at 64 psi passes about 48 gpm, which is over 2,800 gallons an hour. That arithmetic is why an hour of response time matters more than almost anything else in a water-damage event."]
    ],
    "sources": [
      "Orifice equation Q = 29.83 x Cd x d^2 x sqrt(P) - NFPA fire protection hydraulics (NFPA 13 / NFPA 291 form)",
      "Discharge coefficients: rounded orifice / smooth nozzle about 0.80-0.90, sharp-edged orifice about 0.62 - standard hydraulics references",
      "K-factor relation Q = K sqrt(P) as the same equation rearranged (NFPA 13)"
    ],
    "ref_table": {
      "caption": "Typical discharge coefficients (Cd)",
      "head": ["Orifice type", "Cd", "Use for"],
      "rows": [
        ["Smooth, well-rounded nozzle", "0.90", "Manufactured nozzles with a rounded approach"],
        ["Rounded orifice (default)", "0.80", "Ordinary outlets, hose nozzles, clean pipe ends"],
        ["Slightly rough / short tube", "0.70", "Aged outlets, short nipples, imperfect bores"],
        ["Sharp-edged orifice", "0.62", "Drilled plate, sheared or corroded openings"]
      ]
    },
    "tests": [
      {"in": {"mode": "flow", "diameter": 0.5, "cd": 0.8, "pressure_psi": 64},
       "out": {"flow_out": 47.73},
       "tol": 0.01,
       "note": "Hand-computed from the NFPA orifice equation: 29.83 x 0.80 x 0.25 x sqrt(64) = 29.83 x 0.80 x 0.25 x 8 = 47.7 gpm."},
      {"in": {"mode": "pressure", "diameter": 0.5, "cd": 0.8, "flow_gpm": 47.73},
       "out": {"pressure_out": 64.0},
       "tol": 0.01,
       "note": "Inverse of the same hand computation: (47.73 / (29.83 x 0.80 x 0.25))^2 = (47.73 / 5.966)^2 = 64 psi."},
      {"in": {"mode": "flow", "diameter": 1.0, "cd": 0.62, "pressure_psi": 100},
       "out": {"flow_out": 184.95},
       "tol": 0.01,
       "note": "Hand-computed: 29.83 x 0.62 x 1 x sqrt(100) = 29.83 x 0.62 x 10 = 184.9 gpm - sharp-edged 1 in orifice at 100 psi."},
      {"in": {"mode": "flow", "diameter": 0.25, "cd": 0.85, "pressure_psi": 50},
       "out": {"flow_out": 11.21},
       "tol": 0.02,
       "note": "Hand-computed: 29.83 x 0.85 x 0.0625 x sqrt(50) = 29.83 x 0.85 x 0.0625 x 7.071 = 11.21 gpm."}
    ],
    "related": ["bucket-test-flow-rate", "pressure-budget", "pipe-flow-rate"]
  },
  {
    "slug": "bucket-test-flow-rate",
    "title": "Bucket Test Flow Rate Calculator",
    "cluster": "supply",
    "kind": "calculator",
    "meta": "Turn a bucket and a stopwatch into a flow rate: enter container size and fill time to get GPM, gallons per hour, and a comparison to common fixture rates.",
    "summary": "Measured flow in GPM from a timed fill, with benchmarks against common fixture rates.",
    "inputs": [
      {"id": "gallons", "label": "Container size", "type": "number", "unit": "US gallons", "default": 5, "step": 0.1, "min": 0,
       "help": "The volume you actually filled to - use the container's marked line, not its brim size. A standard utility bucket marked at 5 gallons is the usual choice because the arithmetic is easy and the fill time is long enough to time accurately."},
      {"id": "seconds", "label": "Fill time", "type": "number", "unit": "seconds", "default": 30, "step": 0.1, "min": 0,
       "help": "Time to fill the container with the fixture fully open, timed from the moment the stream is established. For best accuracy, swing the container into the stream and start the watch at the same instant, and stop both together."}
    ],
    "outputs": [
      {"id": "gpm", "label": "Flow rate", "unit": "gpm", "decimals": 2},
      {"id": "gph", "label": "Flow rate", "unit": "gallons per hour", "decimals": 0},
      {"id": "sec_5gal", "label": "Time to fill 5 gallons at this rate", "unit": "seconds", "decimals": 1},
      {"id": "comparison", "label": "How it compares", "type": "text"}
    ],
    "compute_js": """function compute(v){
  var gal = v.gallons || 0;
  var sec = v.seconds || 0;
  if (!(gal > 0) || !(sec > 0)) {
    return {gpm: 0, gph: 0, sec_5gal: 0, comparison: 'Enter a container size and a fill time to get a flow rate.', verdict: 'warn', verdict_text: 'Enter a container size and a fill time to get a flow rate.'};
  }
  var gpm = gal / sec * 60;
  var gph = gpm * 60;
  var sec5 = 5 / gpm * 60;
  var cmp;
  if (gpm < 1.0) {
    cmp = 'Very low - under 1 gpm. Below even a water-saving faucet rate (about 1.5 gpm is a common modern faucet benchmark). Check for a clogged aerator, a partly closed stop, or a pressure or piping problem upstream.';
  } else if (gpm < 1.75) {
    cmp = 'In the range of a modern water-saving faucet - about 1.5 gpm is the common benchmark for a lavatory or kitchen faucet at normal pressure.';
  } else if (gpm < 2.75) {
    cmp = 'In the range of a standard showerhead - about 2.5 gpm is the common benchmark showerhead rate (federal maximum at 80 psi), and a healthy full-size faucet also lands here.';
  } else if (gpm < 5.5) {
    cmp = 'Brisk - above faucet and showerhead benchmarks. Typical of a tub filler, a hose bibb partly open, or an older high-flow fixture.';
  } else {
    cmp = 'High flow - well above any single faucet or showerhead benchmark. Typical of a wide-open hose bibb, a tub filler on large piping, or an open outlet. If a single faucet produced this, something is wrong with it.';
  }
  return {gpm: gpm, gph: gph, sec_5gal: sec5, comparison: cmp, verdict: 'ok', verdict_text: cmp};
}""",
    "formula_html": "<p>Flow (gpm) = container volume (gal) / fill time (sec) x 60. Gallons per hour = gpm x 60. Time to fill 5 gallons = 5 / gpm x 60 seconds. That is the whole method - the bucket test is a direct measurement, not an estimate, which is why it settles arguments that pressure readings and catalog numbers cannot.</p>",
    "example_html": "<p>The textbook check: a 5 gallon bucket that fills in 30 seconds is flowing at 5 / 30 x 60 = <strong>10 gpm</strong> - 600 gallons per hour. A showerhead that takes 2 minutes to fill the same bucket is flowing at 2.5 gpm, exactly the common benchmark rate. And a lavatory faucet that needs 3 minutes and 20 seconds (200 seconds) for 5 gallons is at 1.5 gpm, the modern water-saving faucet benchmark. Three fill times, three instant diagnoses - that is why this test has survived every fancier instrument.</p>",
    "content": {
      "intro": "The bucket test is the oldest flow meter in plumbing: a container of known size, a stopwatch, and one division. This calculator does the arithmetic and puts the result in context. Enter how many gallons you collected and how many seconds it took, and you get the flow in gallons per minute, the same rate in gallons per hour (the number that matters for leaks, well recovery, and water bills), how long a 5 gallon bucket would take at that rate, and a comparison against common fixture rates - about 1.5 gpm for a modern faucet and 2.5 gpm for a standard showerhead. Use it to verify what a fixture actually delivers (as opposed to what its box promised), to check whether a low-flow complaint is the fixture or the supply behind it, to measure a well or booster pump's real output, or to put a number on a leak or an open discharge before you decide what to do about it.",
      "how": "The method is a direct measurement of volume over time, converted to a per-minute rate: gpm equals gallons divided by seconds, times 60. Its accuracy lives and dies on two things - knowing the true volume and timing honestly. Fill to a marked line, not to the brim (a nominal 5 gallon bucket brim-full is more than 5 gallons, and the molded fill line is the calibrated mark). Start the watch as the container swings into an already-running stream, not as you open the valve, so the valve's opening ramp does not inflate the time; stop both together. For small fixtures, a 1 gallon container gives short, error-prone times - use the biggest container the fixture can fill conveniently, because a half-second timing error on a 12 second fill is a 4 percent flow error, while the same error on a 2 minute fill is negligible. Run the test twice and average if the number will be quoted. Note the conditions, too: a flow measured with everything else in the building off is the fixture's best case, not what it delivers during the morning peak.",
      "inputs": "Container size is the volume you actually collected, in US gallons, read at the mark the water reached. If your container is marked in liters, divide by 3.785 to get gallons before entering. Fill time is the seconds the running stream took to reach that mark, with the fixture fully open and any flow restrictor in its normal state - if you remove an aerator or showerhead to test, you are measuring the supply, not the fixture, which is a legitimate test but a different one, so note which you did. Both numbers accept decimals, so a 2.5 gallon fill timed at 37.5 seconds is fine. The tool then reports gpm, gallons per hour, the seconds a 5 gallon fill would take at the same rate (handy for comparing tests done with different containers), and the benchmark comparison. For a fixture fed by both hot and cold, test each side separately and then together if the question is total delivery - a weak hot side alone points at the water heater path, stops, or a clogged hot inlet.",
      "rules": "A bucket test measures what is, under the conditions of the test - it does not certify what a fixture is rated, and it does not by itself say whether the result is legal, efficient, or a defect. Fixture ratings are established at a standard test pressure (showerheads and faucets are rated at 80 psi under the federal standards), so a fixture that delivers 2.1 gpm on your 55 psi street is not necessarily a failed 2.5 gpm showerhead; it is a showerhead on 55 psi. Conversely, a fixture flowing far above its rating at normal pressure usually has a missing or drilled-out flow restrictor. For leak arithmetic, the gallons-per-hour line is the honest one: a 0.5 gpm leak sounds trivial and is 30 gallons an hour, 720 a day. Record the date, the fixture, the container, and the conditions with the result - an unrecorded test is an opinion. And when the test feeds a design decision (pump sizing, well yield), repeat it at the worst conditions you can arrange, not the best."
    },
    "faq": [
      ["How accurate is a bucket test, really?", "Within a few percent when it is done carefully - better than most field instruments a plumber actually carries. The error sources are the container's true volume (trust the molded mark, or calibrate once with a gallon jug), reaction time at start and stop (halved by swinging the container into a running stream), and reading the fill line. Use the largest practical container, time to a clear mark, repeat once, and average. For well-yield and pump checks, where the test runs many minutes, the bucket test is genuinely precise."],
      ["My shower measures 1.8 gpm but the head says 2.5 gpm. Is it defective?", "Probably not. The 2.5 gpm figure is the maximum allowed at 80 psi test pressure, and flow falls with pressure - at about 50 psi the same head delivers roughly 2.0 gpm, and less again if the supply piping is small or the head is partly scaled. Test at the tub spout or with the head removed to separate the fixture from the supply: if the open pipe also delivers weakly, the problem is pressure or piping, not the showerhead. If the open pipe is strong and the head is weak, clean or replace the head."],
      ["Can I bucket-test a whole house or a well?", "Yes - that is one of its best uses. Run the test at an open, unrestricted outlet (a hose bibb or laundry tap with the aerator off), and for a well, extend the idea: draw down and time how long the system sustains the rate before pressure fades, then time the recovery. A pump that shows 10 gpm for 40 seconds and then collapses is telling you about storage and yield, not pump size. Record pressure alongside flow whenever you can; the pair is worth far more than either alone."],
      ["What flow should a kitchen or bathroom faucet deliver?", "Modern faucets are commonly rated 1.5 gpm (kitchen and many lavatory models) to 2.2 gpm at 60 psi under the federal standards, with water-saving lavatory faucets at 1.2 or even 0.5 gpm in commercial settings. A healthy residential faucet on decent pressure usually bucket-tests between about 1.2 and 2.2 gpm. Well under 1 gpm with the aerator clean points upstream - stops, supplies, cartridge, or pressure. Well over the rating points at a missing restrictor or an aerator removed and never replaced."]
    ],
    "sources": [
      "Direct volume-over-time measurement (definition of flow rate)",
      "Fixture rate benchmarks: federal maximums of 2.5 gpm at 80 psi for showerheads and 2.2 gpm at 60 psi for faucets (US DOE / EPA WaterSense program references); 1.5 gpm common modern faucet rate",
      "Method practice: standard field flow-measurement procedure used in plumbing and well/pump work"
    ],
    "ref_table": {
      "caption": "Common fixture flow benchmarks for comparison (rated values at standard test pressure)",
      "head": ["Fixture", "Common rate", "Note"],
      "rows": [
        ["Water-saving lavatory faucet", "0.5-1.2 gpm", "Commercial WaterSense range"],
        ["Modern faucet (lavatory / kitchen)", "About 1.5 gpm", "Common current benchmark"],
        ["Faucet, federal maximum", "2.2 gpm at 60 psi", "Older and full-flow models"],
        ["Showerhead, federal maximum", "2.5 gpm at 80 psi", "Standard benchmark showerhead rate"],
        ["Tub filler", "4-6+ gpm", "Not federally flow-rated the same way"],
        ["Hose bibb, wide open", "5-10+ gpm", "Depends heavily on supply size and pressure"]
      ]
    },
    "tests": [
      {"in": {"gallons": 5, "seconds": 30},
       "out": {"gpm": 10.0, "gph": 600, "sec_5gal": 30.0},
       "tol": 0.01,
       "note": "Definition check: 5 gal / 30 s x 60 = 10 gpm; 10 x 60 = 600 gph; 5 gal at 10 gpm takes 30 s."},
      {"in": {"gallons": 1, "seconds": 20},
       "out": {"gpm": 3.0},
       "tol": 0.01,
       "note": "Hand-computed: 1 / 20 x 60 = 3.0 gpm."},
      {"in": {"gallons": 2.5, "seconds": 60},
       "out": {"gpm": 2.5, "sec_5gal": 120.0},
       "tol": 0.01,
       "note": "Hand-computed: 2.5 / 60 x 60 = 2.5 gpm - the benchmark showerhead rate; 5 gal at that rate takes 120 s."},
      {"in": {"gallons": 5, "seconds": 200},
       "out": {"gpm": 1.5},
       "tol": 0.01,
       "note": "Hand-computed: 5 / 200 x 60 = 1.5 gpm - the common modern faucet benchmark rate."}
    ],
    "related": ["psi-to-gpm-orifice", "pipe-flow-rate", "pipe-velocity"]
  },
  {
    "slug": "thermal-expansion",
    "title": "Pipe Thermal Expansion Calculator",
    "cluster": "supply",
    "kind": "calculator",
    "meta": "How much will a pipe run grow when it gets hot? Linear expansion in inches for copper, PEX, PVC, CPVC, and steel from length and temperature swing.",
    "summary": "Growth in inches for a heated pipe run, by material, length, and temperature swing.",
    "inputs": [
      {"id": "material", "label": "Pipe material", "type": "select",
       "options": [["copper", "Copper"], ["pex", "PEX"], ["pvc", "PVC"], ["cpvc", "CPVC"], ["steel", "Steel"]],
       "default": "copper",
       "help": "Each material has its own coefficient of linear expansion. Plastic pipe moves many times more than metal - PEX grows roughly 8 to 9 times as much as copper for the same run and temperature swing."},
      {"id": "length_ft", "label": "Run length", "type": "number", "unit": "feet", "default": 100, "step": 1, "min": 0,
       "help": "The straight length between fixed points - anchors, risers, or direction changes. Expansion is taken up between restraints, so measure anchor to anchor, not necessarily the whole system."},
      {"id": "delta_t", "label": "Temperature swing", "type": "number", "unit": "degrees F", "default": 100, "step": 1, "min": 0,
       "help": "The difference between the installation (or cold) temperature and the hottest operating temperature. Domestic hot water example: pipe installed at 60 deg F carrying 140 deg F water is an 80 deg F swing."}
    ],
    "outputs": [
      {"id": "growth_in", "label": "Total growth of the run", "unit": "inches", "decimals": 3},
      {"id": "growth_per100", "label": "Growth per 100 ft", "unit": "inches", "decimals": 3},
      {"id": "guidance", "label": "Guidance", "type": "text"}
    ],
    "compute_js": """function compute(v){
  var COEF = {copper: 0.0000094, pex: 0.000080, pvc: 0.000030, cpvc: 0.000034, steel: 0.0000065};
  var coef = COEF[v.material];
  if (coef == null) {
    return {growth_in: 0, growth_per100: 0, guidance: 'Pick a material.', verdict: 'warn', verdict_text: 'Pick a material to calculate expansion.'};
  }
  var growth = coef * (v.length_ft || 0) * 12 * (v.delta_t || 0);
  var per100 = coef * 1200 * (v.delta_t || 0);
  var guide;
  if (growth < 0.25) {
    guide = 'Small movement - under 1/4 in. Ordinary flexibility in the run and standard supports will normally absorb this without a dedicated expansion provision.';
  } else if (growth < 1) {
    guide = 'Moderate movement. Provide for it with a change of direction, an offset, or slack in the run rather than anchoring both ends rigidly; check that supports allow the pipe to move axially instead of bowing.';
  } else {
    guide = 'Large movement - an inch or more. This run needs a deliberate expansion provision: an expansion loop, an offset or swing arm sized for the movement, or a listed expansion compensator, with anchors and guides placed so the movement goes where the provision is. Plastic pipe at this growth will snake, bow, or pull on fittings if it is pinned down.';
  }
  guide += ' Rule of the trade: never anchor both ends of a long hot run rigidly and hope - the expansion force is enormous and something will move, crack, or leak.';
  return {growth_in: growth, growth_per100: per100, guidance: guide, verdict: growth >= 1 ? 'warn' : 'ok', verdict_text: guide};
}""",
    "formula_html": "<p>Growth (inches) = coefficient of linear expansion x length (inches) x temperature change (&deg;F). Coefficients used here, in inches per inch per &deg;F: copper 0.0000094, PEX 0.000080, PVC 0.000030, CPVC 0.000034, steel 0.0000065. Growth per 100 ft is the same formula at a 100 ft (1200 in) length, the form most manufacturers publish - for example copper at about 1.13 in per 100 ft for a 100&deg;F swing.</p>",
    "example_html": "<p>The reference check for copper: 100 ft of copper through a 100&deg;F swing grows 0.0000094 x 1200 x 100 = <strong>1.128 in</strong> - call it 1-1/8 in, the figure copper manufacturers publish for exactly this case. Now the same run in PEX: 0.000080 x 1200 x 100 = 9.6 in. Same building, same water temperature, eight and a half times the movement. That single comparison explains most expansion surprises in modern mixed-material systems: the copper riser barely moves while the PEX distribution run is trying to grow nearly ten inches and will snake between its supports if it is not given somewhere to go.</p>",
    "content": {
      "intro": "Every pipe gets longer when it gets hot, and the only questions are how much and where the growth goes. This calculator answers the first question: enter the material, the run length between restraints, and the temperature swing, and it returns the growth in inches, the growth per 100 feet, and guidance on whether the run needs a deliberate expansion provision. The numbers are small for metal and startling for plastic - copper grows about 1.13 inches per 100 feet over a 100 degree F swing, while PEX grows about 9.6 inches over the same run and swing. Ignored expansion does not disappear; it turns into bowed and snaking pipe, creaking and ticking noises in walls, stressed and eventually leaking joints, and in rigid systems, forces large enough to crack fittings or pull anchors. A thirty-second calculation at design time is what separates a run that quietly moves from one that makes its movement your problem.",
      "how": "Linear expansion is a simple product: a material constant (the coefficient of linear expansion, in inches per inch per degree F) times the length times the temperature change. The coefficient is a property of the material itself - steel about 0.0000065, copper about 0.0000094, PVC about 0.000030, CPVC about 0.000034, and PEX about 0.000080, the highest of the common plumbing materials by a wide margin. Because length is in the product, growth is a per-foot tax: what matters is the longest straight run between points that cannot move - anchors, riser bases, structure penetrations - not the total pipe in the building. Direction changes are the designer's friend: an elbow at the end of a run lets the leg swing and absorb growth in bending, which is why expansion is managed with loops, offsets, and swing arms sized so the bending leg is long enough for the movement. The per-100-ft output lets you compare directly against the expansion tables manufacturers publish for their pipe, which is where the loop and offset dimensions themselves should come from.",
      "inputs": "Material sets the coefficient, and the choice is not a detail: picking copper numbers for a PEX run understates movement more than eightfold. Run length is the straight distance between restraints in feet - anchors, fixed riser points, or the effective fixed points of the layout. If a run turns a corner halfway, the corner usually splits it into two expanding legs, each measured to its own anchor. Temperature swing is the difference between the coldest state (often the installation temperature, or the cold water temperature for a cold line that later sits in a hot attic) and the hottest operating temperature. For domestic hot water, installation at about 60 degrees F and operation at 120 to 140 degrees F gives a swing of 60 to 80 degrees; for a heating loop at 180 degrees F installed in a 50 degree F mechanical room, use 130. When in doubt, round the swing up: designing for a little more movement than occurs is harmless, and the reverse is not.",
      "rules": "The governing guidance for absorbing expansion is the pipe manufacturer's own design literature and, for listed systems, their loop and offset tables - this calculator gives you the movement those provisions must absorb, not the provision dimensions themselves. Practical rules that hold across materials: never rigidly anchor both ends of a long hot run with no provision between them; support plastic pipe so it can slide axially (and expect visible snaking on long unsupported PEX runs - support spacing for hot PEX exists largely to control it); keep expansion movement out of fixture connections and water heater tappings, which are not expansion joints; and remember that contraction is the same number with the opposite sign - a line installed hot and later cold pulls on its fittings just as hard. PVC and CPVC solvent joints, press fittings, and threaded joints all have different tolerance for repeated movement, and the fitting manufacturer's limits govern. Where a run penetrates structure, the movement must be allowed for there too, or the pipe will saw against the framing for the life of the building."
    },
    "faq": [
      ["Why does PEX move so much more than copper?", "It is a property of the material. Polyethylene's coefficient of linear expansion is about 0.000080 in/in/deg F against copper's 0.0000094 - roughly eight and a half times higher. Plastics generally expand far more than metals (PVC and CPVC sit between, at three to four times copper). The trade-off is that PEX is flexible: it absorbs its own movement by bowing and snaking if it has room, where a rigid material under the same restraint builds force instead. Design PEX with slack, gentle sweeps, and room to move, and its expansion is a non-event; pin it tight and it will find its own room, noisily."],
      ["How big does an expansion loop or offset need to be?", "Big enough that the bending leg can flex through the full growth without overstressing the pipe or the joints - and that dimension comes from the pipe manufacturer's published loop and offset tables for the material and size, not from a universal rule. The input those tables need is exactly what this calculator produces: the inches of movement to absorb. As a feel for scale, absorbing an inch of movement takes a leg measured in feet, not inches, and doubling the movement does not double the leg - the tables grow more gently than that. Never fold a loop tighter than the manufacturer's minimum to save space."],
      ["My pipes tick and creak when the hot water runs. Is that expansion?", "Very likely, yes - it is the sound of a pipe growing, sticking against a support or a framing hole, then slipping free, repeated along the run. It is usually harmless to the pipe itself but it is also a diagnostic: the run wants to move and is being restrained at points that were never meant to be anchors. Enlarging tight framing holes, using supports that let the pipe slide, and adding slack or an offset at the restrained end are the standard cures. Ticking that arrives with hammer-like bangs on valve closure is a different problem - see the water hammer arrestor calculator."],
      ["Does cold-water pipe need expansion allowance?", "Usually the swing is too small to matter in conditioned space, but not always: a cold line run through a hot attic or a sun-baked wall cavity can see a 60 to 80 degree swing between a cold winter fill and a summer afternoon, and PVC cold lines in attics are a known snaking and joint-stress case. Run the numbers with the real swing for the location. The same applies in reverse to drainage and vent piping in plastic, which grows and shrinks with the waste water and attic temperatures it sees."]
    ],
    "sources": [
      "Coefficients of linear expansion (in/in/deg F): copper 9.4e-6, PEX 8.0e-5, PVC 3.0e-5, CPVC 3.4e-5, steel 6.5e-6 - published material data (Copper Development Association; plastic pipe manufacturer engineering guides)",
      "Verification: copper 100 ft x 100 deg F = 1.128 in, matching the Copper Development Association published figure of about 1.13 in per 100 ft per 100 deg F",
      "Expansion loop and offset sizing: pipe manufacturer design tables (movement input from this calculator)"
    ],
    "ref_table": {
      "caption": "Coefficients used, and growth per 100 ft at a 100 deg F swing",
      "head": ["Material", "Coefficient (in/in/deg F)", "Growth per 100 ft at 100 deg F"],
      "rows": [
        ["Steel", "0.0000065", "0.78 in"],
        ["Copper", "0.0000094", "1.128 in"],
        ["PVC", "0.000030", "3.60 in"],
        ["CPVC", "0.000034", "4.08 in"],
        ["PEX", "0.000080", "9.60 in"]
      ]
    },
    "tests": [
      {"in": {"material": "copper", "length_ft": 100, "delta_t": 100},
       "out": {"growth_in": 1.128, "growth_per100": 1.128},
       "tol": 0.02,
       "note": "Published reference case: 0.0000094 x 1200 in x 100 deg F = 1.128 in (Copper Development Association figure, about 1.13 in)."},
      {"in": {"material": "pex", "length_ft": 100, "delta_t": 100},
       "out": {"growth_in": 9.6},
       "tol": 0.01,
       "note": "Hand-computed: 0.000080 x 1200 x 100 = 9.6 in."},
      {"in": {"material": "steel", "length_ft": 50, "delta_t": 80},
       "out": {"growth_in": 0.312},
       "tol": 0.02,
       "note": "Hand-computed: 0.0000065 x 600 in x 80 = 0.312 in."},
      {"in": {"material": "pvc", "length_ft": 40, "delta_t": 60},
       "out": {"growth_in": 0.864, "growth_per100": 2.16},
       "tol": 0.02,
       "note": "Hand-computed: 0.000030 x 480 in x 60 = 0.864 in; per 100 ft 0.000030 x 1200 x 60 = 2.16 in."}
    ],
    "related": ["pipe-volume", "water-hammer-arrestor-sizing", "pipe-velocity"]
  },
  {
    "slug": "water-hammer-arrestor-sizing",
    "title": "Water Hammer Arrestor Sizing Calculator (PDI WH-201)",
    "cluster": "supply",
    "kind": "calculator",
    "meta": "Size a water hammer arrestor by fixture units under PDI WH-201: enter fixture units served and get the PDI size letter, A to F, plus placement guidance.",
    "summary": "PDI size A-F for an arrestor from the fixture units it serves, per PDI WH-201.",
    "inputs": [
      {"id": "fixture_units", "label": "Fixture units served by the arrestor", "type": "number", "unit": "WSFU", "default": 20, "step": 1, "min": 0,
       "help": "The water supply fixture units on the branch the arrestor protects - the fixtures downstream of it whose quick-closing valves can generate the hammer. Use the same fixture-unit values as the sizing calculator (IPC or UPC column for your code)."},
      {"id": "branch_length", "label": "Branch length from arrestor location to the fixture", "type": "number", "unit": "feet", "default": 10, "step": 1, "min": 0,
       "help": "An arrestor only protects what it is hydraulically close to. It belongs as close to the quick-closing fixture as practical - on the branch serving it, not back at a distant manifold. If this distance is long, plan an arrestor at the fixture end of the run, and use this input to sanity-check the placement."}
    ],
    "outputs": [
      {"id": "size_letter", "label": "PDI arrestor size", "type": "text"},
      {"id": "fu_range", "label": "Fixture-unit range for that size", "type": "text"},
      {"id": "install_note", "label": "Sizing and placement note", "type": "text"}
    ],
    "compute_js": """function compute(v){
  var fu = v.fixture_units || 0;
  var len = v.branch_length || 0;
  var size, range;
  if (fu <= 0) { size = 'No load entered'; range = 'Enter fixture units to size the arrestor'; }
  else if (fu <= 11) { size = 'A'; range = '1-11 fixture units'; }
  else if (fu <= 32) { size = 'B'; range = '12-32 fixture units'; }
  else if (fu <= 60) { size = 'C'; range = '33-60 fixture units'; }
  else if (fu <= 113) { size = 'D'; range = '61-113 fixture units'; }
  else if (fu <= 154) { size = 'E'; range = '114-154 fixture units'; }
  else if (fu <= 330) { size = 'F'; range = '155-330 fixture units'; }
  else { size = 'Multiple units'; range = 'Over 330 fixture units'; }
  var note;
  if (fu > 330) {
    note = 'Over the 330 fixture-unit limit of the largest standard PDI size (F). Use multiple arrestors - one per branch or battery, each sized for its own fixture units - or a larger engineered unit selected with the manufacturer. Do not stretch a single F and hope.';
  } else if (fu <= 0) {
    note = 'No fixture units entered yet.';
  } else {
    note = 'PDI size ' + size + ' covers ' + range + '. Install it on the branch as close to the quick-closing valve as practical, accessible for replacement, and in the orientation the manufacturer allows.';
  }
  if (fu > 0 && len > 20) {
    note += ' Caution: the fixture is ' + PP.fmt(len, 0) + ' ft from the arrestor location entered - that is a long way for an arrestor to protect. Move the arrestor to the fixture end of the branch, or add a second arrestor there; distance defeats arrestors.';
  } else if (fu > 0 && len > 0) {
    note += ' At ' + PP.fmt(len, 0) + ' ft from the fixture, keep the arrestor on the same branch with no valve between it and the fixture it protects.';
  }
  var verdict = (fu > 330 || len > 20) ? 'warn' : 'ok';
  if (fu <= 0) verdict = 'warn';
  return {size_letter: size, fu_range: range, install_note: note, verdict: verdict, verdict_text: note};
}""",
    "formula_html": "<p>Sizing is a table lookup, not a formula: PDI Standard WH-201 assigns arrestor sizes by the fixture units served - A: 1-11 FU, B: 12-32, C: 33-60, D: 61-113, E: 114-154, F: 155-330. Above 330 fixture units there is no single standard size: use multiple arrestors, one per branch or battery, or an engineered unit selected with the manufacturer. (A cross-check by pipe size alone is not part of PDI WH-201 sizing and is not used here.)</p>",
    "example_html": "<p>Boundary checks against the standard: a branch serving 32 fixture units takes a size <strong>B</strong> - the top of the B band. Add one more fixture unit, 33, and the same branch needs a size <strong>C</strong>. A 200 fixture-unit commercial branch lands mid-band in size <strong>F</strong> (155-330). And a small residential branch to a washing machine and a dishwasher, at say 8 fixture units total, takes the smallest standard size, A. The bands are wide, so most real branches sit comfortably inside one size - the sizing mistakes that matter are placement mistakes, not band mistakes.</p>",
    "content": {
      "intro": "Water hammer is the bang you hear when a quick-closing valve - a washing machine solenoid, a dishwasher fill valve, a flushometer, an ice maker - slams the moving column of water to a stop and the pressure spike echoes through the piping. A water hammer arrestor is a small sealed device with a gas charge separated from the water by a piston or diaphragm; the spike compresses the gas instead of ringing the pipes. This calculator sizes the arrestor the way the industry standard sizes it: by the fixture units on the branch it protects, under PDI Standard WH-201, returning the size letter from A through F and the fixture-unit band it covers. It also takes the branch length to the fixture, because an arrestor's size is only half the job - an arrestor installed far from the valve it is meant to protect is decoration, and the result note will say so when the distance you enter is too long.",
      "how": "PDI WH-201 (Plumbing and Drainage Institute) is the sizing and certification standard behind the letter sizes molded on arrestors. The method is a straight lookup: total the water supply fixture units served by the branch the arrestor protects, find the band, read the letter. A covers 1 to 11 fixture units, B covers 12 to 32, C covers 33 to 60, D covers 61 to 113, E covers 114 to 154, and F covers 155 to 330. Over 330 fixture units, no single standard arrestor applies - the standard's answer is multiple units, one per branch or battery of fixtures, or a larger engineered vessel selected with the manufacturer. Notice what the method does not use: pipe diameter alone. Older rules of thumb sized arrestors by matching the pipe size, but PDI sizing is by load (fixture units), because the energy in the pressure spike comes from the flow being stopped, and fixture units are the trade's measure of that load. One arrestor per quick-closing appliance or battery, placed on its branch, beats one big arrestor at the manifold almost every time.",
      "inputs": "Fixture units served is the WSFU total of the fixtures on the protected branch - the same fixture-unit values used in the water supply sizing calculator on this site, from the IPC or UPC column matching your code. Count what is downstream of the arrestor and capable of contributing flow that a quick-closing valve can stop: a clothes washer branch, a battery of flushometer water closets, a dishwasher and ice maker group. Branch length is the distance from where the arrestor will sit to the fixture it protects, and it is really a placement check wearing an input's clothes: arrestors belong as close to the quick-closing valve as practical, on the same branch, with no shutoff valve between the arrestor and the fixture. If your layout puts 30 feet of pipe between the two, the right answer is to move the arrestor (or add one at the fixture), not to buy a bigger letter - the tool flags distances over about 20 feet for exactly that reason.",
      "rules": "Both model codes require hammer protection where quick-closing valves are installed (IPC Section 604.9 and UPC Section 609.10 follow the same pattern), and both point to arrestors listed to the PDI / ASSE 1010 pattern - a listed, sealed-charge device, not a length of capped pipe. The old air chamber - a vertical capped stub - is not an arrestor: its air charge dissolves into the water within months and it becomes a dead leg that can harbor bacteria, which is why modern codes and standards do not accept it as one. Install arrestors accessible (they are mechanical devices with a service life, and some jurisdictions require access panels), in the orientation the manufacturer lists, and on both hot and cold supplies where both feed quick-closing equipment - a washing machine needs protection on both lines. Size by the fixture units on the branch as this tool does; do not substitute a pipe-size cross-check, which is not part of PDI WH-201. And diagnose before you buy: banging that happens with slow-closing faucets, or everywhere at once, is often excessive pressure, loose pipe, or a failing PRV, and no arrestor fixes those. The manufacturer's listing and the local code govern the installation."
    },
    "faq": [
      ["Where exactly should the arrestor be installed?", "On the branch serving the quick-closing fixture, as close to that fixture as practical, with nothing that can be valved off between the arrestor and the fixture. For a washing machine, that means at the washer box or on the supplies right behind the machine, on both hot and cold. For a battery of flushometers, one arrestor per battery on the branch feeding it. An arrestor at the water heater or the main manifold is too far from the valves that make the hammer, and distance - the pressure spike reflects and dissipates along the way - is the number one reason installed arrestors disappoint."],
      ["Can I just install a capped air chamber instead?", "No, not as a code-recognized arrestor. A capped vertical stub works for a few months by trapping air, but the air absorbs into the water and the chamber waterlogs, leaving a dead leg that protects nothing and can degrade water quality. That is why the model codes call for listed water hammer arrestors (ASSE 1010 / PDI WH-201 devices with a sealed, separated gas charge - piston or diaphragm type) where quick-closing valves are used. The sealed charge cannot dissolve away, which is the whole point of the design."],
      ["What if my load is over 330 fixture units?", "Then no single letter size applies, and the standard's answer is to divide the load: one arrestor per branch or battery, each sized for the fixture units on its own branch - which is usually better engineering anyway, because it also puts each arrestor near the valves it protects. For a single very large branch that cannot be split, manufacturers offer engineered vessels larger than F, selected with their engineering data for the actual flow, pressure, and pipe run. What you should not do is install one F on a 500-unit load and call it done."],
      ["Do I need arrestors on both hot and cold lines?", "Where the quick-closing equipment draws both, yes. A clothes washer's hot and cold solenoid valves each stop their own column of water, and an arrestor on the cold line does nothing for a spike born in the hot line. The same applies to dishwashers (hot only, usually), ice makers (cold), and single-lever faucets with quick-closing cartridges, which can hammer either line. Protect the line the valve is on, at the valve. If a branch serves mixed equipment, total the fixture units per line and size each arrestor for its own line's load."]
    ],
    "sources": [
      "PDI Standard WH-201 - water hammer arrestor sizing by fixture units: A 1-11, B 12-32, C 33-60, D 61-113, E 114-154, F 155-330",
      "ASSE 1010 - performance requirements for water hammer arrestors (listing standard)",
      "IPC 2021 Section 604.9 and UPC 2021 Section 609.10 - water hammer arrestor requirements where quick-closing valves are installed"
    ],
    "ref_table": {
      "caption": "PDI WH-201 arrestor sizes by fixture units served",
      "head": ["PDI size", "Fixture units served", "Typical duty"],
      "rows": [
        ["A", "1-11", "Single appliance branch - washer, dishwasher"],
        ["B", "12-32", "Small group or residential branch"],
        ["C", "33-60", "Small commercial restroom battery"],
        ["D", "61-113", "Commercial restroom group"],
        ["E", "114-154", "Large battery / floor branch"],
        ["F", "155-330", "Largest standard size - major branch"],
        ["Over 330 FU", "Multiple or engineered", "Split by branch, or an engineered vessel"]
      ]
    },
    "tests": [
      {"in": {"fixture_units": 32, "branch_length": 10},
       "out": {"size_letter": "B"},
       "tol": 0.01,
       "note": "PDI WH-201 band check: 32 FU is the top of the B band (12-32)."},
      {"in": {"fixture_units": 33, "branch_length": 10},
       "out": {"size_letter": "C"},
       "tol": 0.01,
       "note": "PDI WH-201 band check: 33 FU is the bottom of the C band (33-60) - one unit over the B boundary."},
      {"in": {"fixture_units": 200, "branch_length": 15},
       "out": {"size_letter": "F"},
       "tol": 0.01,
       "note": "PDI WH-201 band check: 200 FU falls in the F band (155-330)."},
      {"in": {"fixture_units": 10, "branch_length": 5},
       "out": {"size_letter": "A"},
       "tol": 0.01,
       "note": "PDI WH-201 band check: 10 FU falls in the A band (1-11)."},
      {"in": {"fixture_units": 400, "branch_length": 10},
       "out": {"size_letter": "Multiple units"},
       "tol": 0.01,
       "note": "PDI WH-201 limit check: over 330 FU there is no single standard size - multiple or engineered units required."}
    ],
    "related": ["water-supply-pipe-sizing", "thermal-expansion", "pipe-velocity"]
  }
]

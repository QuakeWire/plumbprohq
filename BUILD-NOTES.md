# Plumb Pro HQ — Build Notes

Formula verification record for the site build of December 14, 2026.
Every calculator on the site carries test vectors in its page definition
(`calcs/*.py`, `tests` field). `tests/run_tests.py` extracts each page's
actual `compute_js`, runs it in Node against the shared `PP` helper
library, and compares outputs to the expected values. **Build result:
677 checks across 53 pages, all passing.** `python3 build.py` completes
with zero warnings (no page under the 600-word content floor, no
duplicate slugs), and a link check over all 63 generated HTML files
found zero broken internal links.

## Verification protocol

1. Formulas and tables come only from published sources (code tables,
   standard engineering references, manufacturer sizing methods).
2. Each page's expected test values come from a published table cell, a
   published worked example, or a hand computation shown in the test's
   `note` field.
3. The build runs the tests; a failing page does not ship.

## Key verifications by area

### Friction / Hazen-Williams (engine, `assets_src/calc.js`)
Head loss uses the exact Hazen-Williams form:
ft head/100 ft = 0.002083 × (100/C)^1.852 × Q^1.852 / d^4.8655,
psi = ft × 0.4333 (0.433 psi/ft is the standard 62.4 lb/ft³ conversion;
at the 60 °F density of 62.37 the exact figure is 0.4332).
Spot checks against published copper friction charts:
- 1 in Type L (ID 1.025) at 10 gpm, C=130 → 3.49 psi/100 ft (published
  charts read ≈3.3–3.5).
- ¾ in Type L (ID 0.785) at 5 gpm → 3.55 psi/100 ft (charts ≈3.6).
An earlier draft constant (4.52 form) was caught and corrected during
the build; the 0.002083 form is what ships.
Velocity: v = 0.408 × GPM / d² (standard identity; 10 gpm in 1.025 in
ID → 3.88 fps ✓).

### Water supply (IPC/UPC fixture units, Hunter's curve)
- IPC Table E103.3(2) and UPC Table 610.3 WSFU values were cross-read
  from two published reproductions each (capxule.com code-table
  reproductions, engineeringtoolbox, IAPMO/ICC viewer excerpts).
- Worked example test: 5 public flush-tank WCs + 4 public lavatories +
  1 service sink = IPC 36.0 WSFU, UPC 19.5 WSFU (published example).
- Hunter demand, IPC Table E103.3(3): table cells tested exactly
  (10 WSFU tank → 14.6 gpm; 100 → 43.5; 1000 → 208). Between rungs the
  tool interpolates and discloses that on the page (the code book reads
  up to the next rung).
- UPC has no fixed WSFU for flushometer water closets/urinals (sized
  under UPC §610.10); the sizing tool excludes them from the UPC total
  and explains why, rather than inventing values.

### Drainage (DFU, sizing, slope, vent, trap arm)
- DFU: IPC Table 709.1 and UPC Table 702.1, cross-read from published
  reproductions. One source conflict: UPC public gravity-tank WC —
  two reproductions read 4 DFU (2021 UPC), one summary read 5; the
  site uses 4 and notes the 6-DFU assembly variant.
- Sizing: IPC Table 710.1(1) building drains and 710.1(2) branches and
  stacks, tested at table cells (36 DFU at ⅛ in/ft → 3 in exactly;
  200 DFU → 6 in; 14 DFU branch → 3 in).
- Slope: IPC Table 704.1 vs UPC — the codes genuinely disagree at
  3 in (IPC ⅛ in/ft, UPC ¼ in/ft); the slope tool computes both and
  features the disagreement.
- Vent: IPC Table 906.1 subset (rows for 1¼–3 in soil stacks) used
  verbatim — no interpolation; loads beyond the subset return an
  explicit "consult the full table" result. Individual/branch vents
  use the IPC 906.2 half-diameter rule + 40 ft one-size increase.
- Trap arms: IPC Table 909.1 vs UPC Table 1002.2 distances, both
  tested (1½ in: 6 ft IPC, 5 ft UPC).

### Gas (NFPA 54 / IFGC Table 402.4(2))
Schedule 40 steel, <2 psi, 0.5 in w.c. drop, SG 0.60 — table
reproduced from the published code table; longest-length method
(run length rounds UP to the next row). Tests: 185 cfh at 60 ft →
1 in (257 cfh); 40 cfh at 30 ft → ½ in (95 cfh); 1,300 cfh at 100 ft
→ 2½ in (2 in gives only 1,160 cfh).

### Water heating
- DOE first-hour-rating method: FHR = 0.70 × tank + recovery;
  recovery at 90 °F rise = input × efficiency / (8.34 × 90).
  Activity volumes are the DOE consumer-guidance figures (shower
  10 gal, bath 15, dishwasher 6, washer 7, …). Test: peak-hour demand
  62 gal vs 50-gal gas heater FHR 77.6 → adequate.
- Tankless: BTU/hr = GPM × ΔT × 500 (the 500 constant is
  8.33 lb/gal × 60 min). Test: 5.5 gpm at 70 °F rise = 192,500 BTU/hr.
- Expansion tank: Amtrol/Watts acceptance-factor method,
  Vt = Ve / AF with Ve from water density ratios (ASHRAE densities
  embedded in `PP.densityAt`) and AF = 1 − (P₁+14.7)/(P₂+14.7).
  Test (50 gal, 50→140 °F, 50 psi precharge, 80 psi max): Ve 0.98 gal,
  AF 0.317, Vt 3.11 gal → 4.5 gal nominal tank.
- Energy cost: DOE convention 8.34 lb/gal; test vector computed
  exactly (50 gal/day, 62 °F rise, UEF 0.90 → 3,073 kWh → $491.69/yr
  at $0.16/kWh).

### Pumps
TDH = static lift + friction (Hazen-Williams) + pressure head
(psi × 2.31). Water horsepower = GPM × TDH / 3960. Sump inflow uses
the pit-rise field method (pit area × rise rate). Ejector cycle
volume is the basin cylinder over the drawdown. All tested against
hand computations shown in the test notes.

### Business tools and cost guides
- Two test vectors are the shipped Plumb Pro workbook's own verified
  sample numbers: break-even (overhead $11,101/mo, 259.8 billable hrs,
  $38 burdened labor → $42.73/hr overhead, $80.73 break-even, $134.54
  at 40% margin) and the flat-rate builder (catalog row 1: 0.75 hr,
  $25 materials → Good $216.50 / Better $270.63 / Best $324.75).
- All 18 cost pages compute from the Plumb Pro catalog's starter
  labor hours and material costs (108-job catalog, extracted from
  `Plumb-Pro-Completed.xlsx`); every page's first option is tested at
  the default settings ($125/hr, 35% markup, $89 trip fee).
- Two pages are labelled models, not catalog values: sewer-line
  replacement (per-foot production assumptions by depth band) and
  bathroom rough-in (per-fixture starter values). Both say so on the
  page and in their "what this covers" output.
- Public cross-check cited on every cost page: Angi's published 2026
  national data — average plumbing repair $341 across 94,386
  projects; plumber hourly rates $45–$200 by licence level.

### Specialty
- Water hammer arrestors: PDI WH-201 fixture-unit ranges
  (A 1–11 … F 155–330), boundary-tested at 32/33 FU.
- Orifice flow: NFPA Q = 29.83 × Cd × d² × √P (0.5 in, Cd 0.80,
  64 psi → 47.7 gpm ✓).
- Septic: the widely published state/EPA-based minimum table by
  bedrooms (750 gal ≤2 BR … +250/BR), 150 gpd/BR design flow —
  labelled as a planning floor; state rules govern.
- Grease interceptors: PDI sink-volume method (75% fill factor) and
  the UPC DFU-to-rating table, both tested.
- Softener: compensated hardness = hardness + 3 gr/ppm iron and
  75 gal/person/day, both identified on the page as manufacturer
  sizing-guide conventions.

## Known limits (also stated on the pages)

- Vent table is a subset (1¼–3 in stacks); larger stacks direct the
  user to the full Table 906.1.
- Hunter demand is interpolated between table rungs (disclosed).
- UPC public WC DFU follows the 2021 reading (4) where sources
  conflicted; the assembly value (6) is noted.
- Cost-guide starter values are the Plumb Pro catalog's, not surveyed
  market prices; the sewer and rough-in pages use labelled estimating
  models where the catalog has no anchor.

## Homeowner tools (added December 18, 2026 — items 20–23)

Four interactive pages under `/tools/`, rendered by `tools_pages.py`
through `hubs.render()` with the site's shared chrome. All run entirely
in the visitor's browser (ES5 JS, count-only GA events, localStorage
only where the page says so). Tested by
`tests/homeowner_tools_tests.py` (42 checks), which extracts the actual
shipped data and engine code from the built pages in `dist/`:

- **Guess the Repair** (`/tools/guess-the-repair/`): the 12-card deck's
  prices are NOT hand-written estimates. Each is the Good price of the
  matching cost guide in `calcs/costs.py`, computed by running that
  page's own `compute` function at its default inputs ($125/hr labor,
  35% markup, $89 trip fee, first scope option). The test recomputes
  every deck price from the cost pages and fails on any drift. Scoring
  rule (printed on the page): points = max(0, 100 − round(% error)).
  Weekly round = 5 jobs seeded by ISO week; the "leaderboard" is the
  visitor's own top-5 rounds in localStorage, labelled as such.
- **Home Health Score** (`/tools/home-health-score/`): 16 maintenance
  items, weights printed on the page and summing to exactly 100
  (test-asserted). Scoring method (printed): Up to date = full weight,
  Not sure = half, Overdue/never = 0, Doesn't apply = excluded with the
  score renormalized over applicable weight only. Bands (85+ Well kept /
  65–84 Mostly sound / 45–64 Falling behind / <45 At risk) are labelled
  on the page as this site's editorial bands. Maintenance rhythm follows
  the site's field reference sheet (flush yearly, anode rod 3–5 years,
  T&P yearly, 20–80 psi fixture range). Reminders are a client-side .ics
  download only — no email is promised or collected.
- **DIY or Call a Pro?** (`/tools/diy-or-call-a-pro/`): 20 scenarios —
  8 DIY, 3 DIY-with-caution, 9 Call a Pro. The safety rule is printed on
  the page and test-enforced: any scenario involving gas lines, the
  main sewer line, slab leaks, water heater installation/replacement,
  or backflow preventers is always a Pro verdict; permit/licence work
  likewise. The garbage-disposal swap is the deck's argued caution card
  (identical unit, electrical disconnect is the condition, stated on
  the card).
- **Your Water Heater's Clock** (`/tools/water-heater-clock/`): life
  ranges are the U.S. DOE Energy Saver figures — storage tank 10–15
  years, tankless "more than 20 years." Tankless is modelled as a
  20–25 year PLANNING window and labelled on the page as a planning
  window, not a DOE figure; heat pump tanks follow the storage range
  and say so. The risk band (Low / Watch / Elevated / Plan now) comes
  from printed editorial point rules (age-in-range, maintenance,
  warning signs; water at the base overrides upward and carries the
  "leak = tank is done, replace don't repair" line). The tool never
  outputs a failure probability or a failure date — ranges and bands
  only, with that limit stated on the page.

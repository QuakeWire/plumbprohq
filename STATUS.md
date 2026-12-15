# Plumb Pro HQ — Build Status

Local build completed December 14, 2026. The site is fully built in
`dist/` and ready to deploy to GitHub Pages when Morgan gives the word.
No repo was created and nothing was deployed in this task.

## Done — 62 pages

**35 calculators** (`/calculators/<slug>/`), each with ≥600 words of
supporting content, formula + sources, a worked example, FAQ schema,
and passing test vectors:

- Supply & Flow (10): water-supply-pipe-sizing, pipe-volume,
  pipe-flow-rate, pipe-velocity, friction-loss, pressure-budget,
  psi-to-gpm-orifice, bucket-test-flow-rate, thermal-expansion,
  water-hammer-arrestor-sizing
- Drainage & Vent (8): drainage-fixture-unit-calculator,
  drain-pipe-sizing, building-drain-capacity, drain-slope-calculator,
  vent-sizing, trap-arm-length, septic-tank-sizing,
  grease-interceptor-sizing
- Water Heating (6): water-heater-sizing, tankless-water-heater-sizing,
  expansion-tank-sizing, water-heater-energy-cost,
  recirculation-wait-time, water-softener-sizing
- Gas & Pumps (5): gas-pipe-sizing, sump-pump-sizing,
  sewage-ejector-sizing, well-pump-sizing, pump-head-calculator
- Business Tools (6): break-even-hourly-rate,
  markup-vs-margin-calculator, flat-rate-price-builder,
  trip-fee-calculator, hourly-rate-comparison, job-cost-estimator

**18 job cost guides** (`/costs/<slug>/`): water-heater replacement,
tankless installation, whole-house repipe, drain cleaning, hydro
jetting, sewer line replacement, slab leak repair, leak detection,
toilet installation, faucet installation, shower/tub installation,
garbage disposal installation, water line replacement, backflow
preventer, sump pump installation, water softener installation,
bathroom rough-in, service call.

**9 hub/trust pages**: home, calculators index, cost-guide index,
Plumb Pro product page, field-reference download page, about, method,
privacy, contact. Plus sitemap.xml (62 URLs), robots.txt, 404 page.

## Verification

- `python3 build.py` — clean, zero warnings.
- `python3 tests/run_tests.py` — **677 test checks across 53 pages,
  all passing** (each page's real compute code run in Node against
  published table cells, published worked examples, and the Plumb Pro
  workbook's own verified sample numbers). Details: BUILD-NOTES.md.
- Internal link check over all 63 generated HTML files: 0 broken.
- The free Field Reference PDF ships at
  `dist/downloads/plumb-pro-field-reference.pdf`.

## Placeholders that need Morgan before launch

1. **Gumroad checkout link** — `config.json` `gumroad_url` is
   `#plumb-pro-checkout-coming-soon`; the product page labels the
   button "checkout opens with the site launch." Swap in the real
   Gumroad URL at launch.
2. **Support email** — the contact page shows a marked placeholder
   (`[SUPPORT EMAIL — to be added before launch]`). This is the same
   open blank as the toolkit listings (support email + refund line
   are Morgan's calls).
3. **Domain/DNS** — site is built for https://plumbprohq.com/
   (config.json). Deployment (GitHub repo + Pages + custom domain)
   is a separate step, not done here.

## How to rebuild

```
cd ~/workspace/plumb-pro-site
python3 build.py            # renders dist/
python3 tests/run_tests.py  # formula test vectors (needs node)
```

Page definitions live in `calcs/*.py` (schema: `calcs/FORMAT.md`);
hubs in `hubs.py`; shared calculator engine and published data tables
in `assets_src/calc.js`; styling in `assets_src/style.css`. No build
dependencies beyond Python 3 and (for tests) Node.

## Possible later additions (not gaps — beyond the launch scope)

- Phase-2 calculators from the analysis (e.g. storm drainage,
  compressed-air/water specialty tools) if traffic data supports them.
- GA4 tag once the property exists (the other sites use GA4; the tag
  is a two-line addition to `build.py`'s head template).
- Real product screenshots on the Plumb Pro page once the listing
  assets are final.

# Calculator module format — Plumb Pro HQ

Each module in `calcs/` exposes `PAGES`, a list of page dicts. `build.py`
renders one page per dict. Follow this schema exactly — the build and the
test harness depend on it.

```python
PAGES = [
  {
    "slug": "pipe-volume",                 # URL slug, kebab-case, unique site-wide
    "title": "Pipe Volume Calculator",     # H1 / <title>
    "cluster": "supply",                   # supply|drainage|heating|gas-pumps|business|cost
    "kind": "calculator",                  # "calculator" or "cost"
    "meta": "One-sentence meta description, max ~155 characters.",
    "summary": "One short line used on hub cards.",
    "inputs": [
      {"id": "diameter", "label": "Inside diameter", "type": "number",
       "unit": "inches", "default": 1, "step": 0.01, "min": 0,
       "help": "Optional helper text under the field."},
      {"id": "material", "label": "Pipe material", "type": "select",
       "options": [["copper", "Copper"], ["pex", "PEX"]], "default": "copper",
       "help": "..."}
    ],
    "outputs": [
      {"id": "gallons", "label": "Water volume", "unit": "US gal", "decimals": 2},
      {"id": "note", "label": "Note", "type": "text"}   # free-text output row
    ],
    # Full JS function source. v = {inputId: number|string}. Return an
    # object keyed by output id. Optional keys: "verdict" ("ok"|"warn"|"bad")
    # and "verdict_text". Shared helpers/data live in the global PP object
    # (see assets_src/calc.js): PP.ID, PP.C, PP.hwPsiPer100, PP.velocity,
    # PP.flowFromVelocity, PP.interp, PP.densityAt, PP.fmt.
    "compute_js": "function compute(v){ var d=v.diameter; return {gallons: 1}; }",
    # HTML: the formula(s), every table named, units stated.
    "formula_html": "<p>Volume = &pi; &times; (d/2)<sup>2</sup> &times; L ...</p>",
    # A worked example computed from a cited source or a published table.
    "example_html": "<p>...</p>",
    # Supporting content. intro+how+inputs+rules+faq answers TOGETHER must
    # total at least 600 words. Plain trade English, US spelling.
    "content": {
      "intro": "...",        # what the tool does and who it is for
      "how": "...",          # how the calculation/method works
      "inputs": "...",       # each input explained
      "rules": "..."         # rules, code notes, limits, when NOT to use it
    },
    "faq": [["Question?", "Answer."], ["...", "..."]],   # at least 3
    "sources": ["IPC 2021 Table 704.1 (slope of horizontal drainage pipe)", "..."],
    # Optional reference table rendered under the tool.
    "ref_table": {"caption": "...", "head": ["A", "B"], "rows": [["1", "2"]]},
    # 3-5 test vectors. "in" keys must match input ids; select values are
    # strings. "out" values are checked with tolerance "tol" (relative for
    # numbers > 1, absolute otherwise is fine — harness uses abs tolerance
    # scaled: |got-want| <= tol * max(1,|want|)). "note" states where the
    # expected value comes from (published table cell, hand-computed from
    # the named formula, manufacturer's published example, ...).
    "tests": [
      {"in": {"diameter": 1, "length": 10}, "out": {"gallons": 0.41},
       "tol": 0.02, "note": "Hand-computed: pi*(0.5)^2*120 in = 94.25 in3 / 231 = 0.408 gal"}
    ],
    "related": ["pipe-flow-rate"]   # optional; defaults to same-cluster pages
  }
]
```

## Rules for every page

- Never invent a number. Every constant in a compute function must come
  from the data supplied in your brief (published code tables, standard
  formulas, the Plumb Pro catalog) or from `PP` in calc.js.
- Every page ends (via the template) with the planning-estimate
  disclaimer; your "rules" content must still state the governing code
  table/edition and that local amendments govern.
- Cost pages (`kind: "cost"`) use the Plumb Pro catalog math: price =
  labor hours x labor rate + material cost x (1 + markup); Good = base +
  trip fee; Better = Good x 1.25; Best = Good x 1.5. Defaults: labor rate
  $125/hr, markup 35%, trip fee $89 — all editable inputs on the page.
- No affiliate or shopping links. No prices for products other than the
  labor/material inputs the visitor supplies or the catalog starter
  values named in your brief.
- JS must be plain ES5-style (var, function) — no arrow functions, no
  template literals, no let/const — so the test harness and older
  browsers run it unchanged.

"""Formula test harness for Plumb Pro HQ.

For every calculator/cost page, extracts the page's compute_js, wraps it
with the shared PP helper library (assets_src/calc.js), runs the page's
declared test vectors in Node, and compares each output against the
expected value (tolerance from the page's test spec, default 1%).

Run:  python3 tests/run_tests.py
Exit code 0 = all vectors pass.
"""
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)

from build import load_pages  # noqa: E402

CALC_JS = open(os.path.join(ROOT, "assets_src", "calc.js")).read()
# calc.js is browser code; strip the DOM wiring for the harness.
CALC_JS_LIB = CALC_JS.split("document.addEventListener")[0]

RUNNER = r"""
var PP_CALC = null;
%(lib)s
var failures = [];
var total = 0;
%(cases)s
cases.forEach(function(c, ci) {
  PP_CALC = c.spec;
  var got;
  try { got = PP_CALC.compute(c.inputs); }
  catch (e) { failures.push(c.slug + " case " + ci + ": EXCEPTION " + e.message); return; }
  Object.keys(c.expect).forEach(function(k) {
    total++;
    var exp = c.expect[k], g = got[k];
    if (typeof exp === "number") {
      var t = c.tol * Math.max(1, Math.abs(exp));
      if (typeof g !== "number" || Math.abs(g - exp) > t) {
        failures.push(c.slug + " case " + ci + ": " + k + " expected " + exp + " got " + g);
      }
    } else {
      if (String(g) !== String(exp)) {
        failures.push(c.slug + " case " + ci + ": " + k + " expected '" + exp + "' got '" + g + "'");
      }
    }
  });
});
console.log(JSON.stringify({total: total, failures: failures}));
"""


def main():
    pages = load_pages()
    cases = []
    for p in pages:
        for t in p.get("tests", []):
            spec_inputs = [{"id": i["id"], "type": i["type"], "default": i.get("default", 0)}
                           for i in p["inputs"]]
            spec_outputs = [{"id": o["id"], "type": o.get("type", "number"),
                             "decimals": o.get("decimals", 2)} for o in p["outputs"]]
            cases.append({
                "slug": p["slug"],
                "spec": {"inputs": spec_inputs, "outputs": spec_outputs},
                "compute_src": p["compute_js"],
                "inputs": t["in"],
                "expect": t["out"],
                "tol": t.get("tol", 0.02),
            })
    if not cases:
        print("No test cases found.")
        return 1
    parts = []
    parts.append("var cases = [];")
    for c in cases:
        parts.append("cases.push(%s);" % json.dumps(
            {"slug": c["slug"], "spec": c["spec"], "inputs": c["inputs"],
             "expect": c["expect"], "tol": c["tol"]}))
        parts.append("cases[cases.length-1].spec.compute = %s;" % c["compute_src"])
    js = RUNNER % {"lib": CALC_JS_LIB, "cases": "\n".join(parts)}
    tmp = os.path.join(HERE, "_run.js")
    with open(tmp, "w") as f:
        f.write(js)
    try:
        r = subprocess.run(["node", tmp], capture_output=True, text=True, timeout=300)
    finally:
        os.remove(tmp)
    if r.returncode != 0:
        print("Node failed:", r.stdout, r.stderr)
        return 1
    res = json.loads(r.stdout.strip().splitlines()[-1])
    print("Test vectors: %d checks across %d pages" %
          (res["total"], len({c['slug'] for c in cases})))
    if res["failures"]:
        print("FAILURES (%d):" % len(res["failures"]))
        for f in res["failures"]:
            print("  -", f)
        return 1
    print("All test vectors pass.")
    return 0


if __name__ == "__main__":
    sys.exit(main())

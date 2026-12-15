// Plumb Pro HQ — shared calculator engine and published data tables.
// Every compute function on the site is a pure function compute(v) that
// reads input values by id and returns output values by id.
"use strict";

// ---- Shared published data (see BUILD-NOTES.md for sources) ----
var PP = {
  // Inside diameters, inches. Copper: ASTM B88 Type L. PEX: SDR-9 (ASTM F876).
  // PVC & steel: Schedule 40 dimensions.
  ID: {
    copperL: {"0.25":0.315,"0.375":0.430,"0.5":0.545,"0.75":0.785,"1":1.025,"1.25":1.265,"1.5":1.505,"2":1.985,"2.5":2.465,"3":2.945,"4":3.905},
    pex:     {"0.375":0.350,"0.5":0.475,"0.75":0.671,"1":0.863,"1.25":1.053,"1.5":1.243,"2":1.629},
    pvc40:   {"0.5":0.622,"0.75":0.824,"1":1.049,"1.25":1.380,"1.5":1.610,"2":2.067,"2.5":2.469,"3":3.068,"4":4.026},
    steel40: {"0.5":0.622,"0.75":0.824,"1":1.049,"1.25":1.380,"1.5":1.610,"2":2.067,"2.5":2.469,"3":3.068,"4":4.026}
  },
  // Hazen-Williams C factors (published design values).
  C: {copper:130, pex:140, pvc:140, cpvc:140, steelNew:120, steelAged:100, iron:100},
  // Water density, lb per US gallon, by temperature F (standard tables).
  DENSITY: [[32,8.345],[40,8.345],[50,8.339],[60,8.329],[70,8.316],[80,8.301],[90,8.284],[100,8.266],[110,8.246],[120,8.225],[130,8.202],[140,8.178],[150,8.152],[160,8.125],[170,8.096],[180,8.066],[190,8.034],[200,8.001],[212,7.961]],
  densityAt: function (t) {
    var d = PP.DENSITY;
    if (t <= d[0][0]) return d[0][1];
    for (var i = 1; i < d.length; i++) {
      if (t <= d[i][0]) {
        var t0 = d[i-1][0], t1 = d[i][0], v0 = d[i-1][1], v1 = d[i][1];
        return v0 + (v1 - v0) * (t - t0) / (t1 - t0);
      }
    }
    return d[d.length-1][1];
  },
  // Hazen-Williams friction loss. Standard published form (Engineering
  // ToolBox / ASPE): head loss ft per 100 ft =
  // 0.002083 * 100 * (100/C)^1.852 * Q^1.852 / d^4.8655, Q in gpm, d in inches.
  // Verified against published copper friction charts (see BUILD-NOTES.md).
  hwFtPer100: function (q, c, d) {
    if (q <= 0) return 0;
    return 0.002083 * 100 * Math.pow(100 / c, 1.852) * Math.pow(q, 1.852) / Math.pow(d, 4.8655);
  },
  hwPsiPer100: function (q, c, d) {
    return PP.hwFtPer100(q, c, d) * 0.4333;
  },
  // Velocity, feet per second, from gpm and ID inches.
  velocity: function (q, d) { return 0.408 * q / (d * d); },
  // Flow, gpm, from velocity fps and ID inches.
  flowFromVelocity: function (v, d) { return v * d * d / 0.408; },
  // Linear interpolation on a sorted [[x,y],...] table; clamps at the ends.
  interp: function (table, x) {
    if (x <= table[0][0]) return table[0][1];
    for (var i = 1; i < table.length; i++) {
      if (x <= table[i][0]) {
        var x0 = table[i-1][0], x1 = table[i][0], y0 = table[i-1][1], y1 = table[i][1];
        return y0 + (y1 - y0) * (x - x0) / (x1 - x0);
      }
    }
    return table[table.length-1][1];
  },
  fmt: function (n, dec) {
    if (typeof n !== "number" || !isFinite(n)) return "—";
    return n.toLocaleString("en-US", {minimumFractionDigits: dec, maximumFractionDigits: dec});
  }
};

// ---- Engine ----
function ppCollect(spec) {
  var v = {};
  spec.inputs.forEach(function (inp) {
    var el = document.getElementById("in_" + inp.id);
    if (!el) { v[inp.id] = inp.default; return; }
    if (inp.type === "select") v[inp.id] = el.value;
    else { var n = parseFloat(el.value); v[inp.id] = isNaN(n) ? 0 : n; }
  });
  return v;
}
function ppRun() {
  var spec = window.PP_CALC;
  if (!spec) return;
  var v = ppCollect(spec);
  var out;
  try { out = spec.compute(v); } catch (e) { return; }
  spec.outputs.forEach(function (o) {
    var cell = document.getElementById("out_" + o.id);
    if (!cell) return;
    var val = out[o.id];
    if (o.type === "text") { cell.textContent = (val == null ? "" : String(val)); return; }
    var dec = (o.decimals == null ? 2 : o.decimals);
    cell.textContent = PP.fmt(typeof val === "number" ? val : parseFloat(val), dec);
  });
  var box = document.getElementById("verdict");
  if (box) {
    if (out.verdict && out.verdict_text) {
      box.style.display = "block";
      box.className = "verdict " + out.verdict;
      box.textContent = out.verdict_text;
    } else { box.style.display = "none"; }
  }
}
document.addEventListener("DOMContentLoaded", function () {
  if (!window.PP_CALC) return;
  window.PP_CALC.inputs.forEach(function (inp) {
    var el = document.getElementById("in_" + inp.id);
    if (el) { el.addEventListener("input", ppRun); el.addEventListener("change", ppRun); }
  });
  var btn = document.getElementById("pp_print");
  if (btn) btn.addEventListener("click", function () { window.print(); });
  ppRun();
});

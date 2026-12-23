// Effect size explorer. Needs unit3-common.js. No network, nothing stored.
// Usage: <div class="u3-widget effect-explorer"></div> plus the two scripts (defer).
(function () {
  "use strict";
  var U = window.SOC317U3;
  if (!U) return;   // unit3-common.js did not load: the css shows the fallback message

  U.ready(".effect-explorer", function (root) {
    var P = U.panel(root);
    var W = 540, H = 330, X0 = 24, X1 = 516, Y0 = 270, TOP = 90, LO = -4, HI = 6;
    function sx(v) { return X0 + (v - LO) / (HI - LO) * (X1 - X0); }
    function density(z) { return Math.exp(-z * z / 2); }
    function sy(h) { return Y0 - h * (Y0 - TOP); }

    var dc = P.slider("d", "Cohen's d", 0, 2, 0.05, 0.1);
    var size = P.choices("n", "People per group (n)", [10, 25, 50, 100, 250, 500, 1000, 5000, 10000], 100);
    P.reset(update);
    var svg = P.svg(W, H);
    var key = P.text("u3-key", "Both groups have SD 1. Group A: solid blue curve. Group B: dashed orange curve. Hatched area: overlap.");
    var t = P.table("Effect size and significance", [["d", "Cohen's d"], ["size", "Rule-of-thumb label"], ["overlap", "Overlap of the two groups"],
      ["sup", "Chance that a random member of group B is higher than a random member of group A"],
      ["p", "p-value (two-tailed, two-sample t test)"], ["dec", "Decision at 0.05"]]);
    var desc = P.sentence();
    P.mount([P.controls, P.buttons, svg, key, t.table, desc]);

    function update() {
      var d = dc.value(), n = size.value(), narrow = P.narrow();
      var kind = d < 0.2 ? "smaller than small" : d < 0.5 ? "small" : d < 0.8 ? "medium" : "large";
      var overlap = 100 * 2 * U.ncdf(-d / 2), sup = 100 * U.ncdf(d / Math.SQRT2);
      var p = U.tp(d * Math.sqrt(n / 2), 2 * n - 2, "two"), reject = p < 0.05, shown = U.pText(p, 0.05);

      dc.show(d.toFixed(2)); size.show(U.count(n));
      t.cells.d.textContent = d.toFixed(2);
      t.cells.size.textContent = kind;
      t.cells.overlap.textContent = overlap.toFixed(1) + "%";
      t.cells.sup.textContent = sup.toFixed(1) + "%";
      t.cells.p.textContent = shown;
      t.cells.dec.textContent = U.decision(reject);
      P.say("With d = " + d.toFixed(2) + " (" + kind + "), the two groups overlap by " + overlap.toFixed(1) +
        "%. With " + U.count(n) + " people per group the p-value is " + shown + ", so you " + (reject ? "reject" : "fail to reject") + " the null at the 0.05 level.");

      // On a phone the chart is drawn narrower, so the same text is larger on the screen.
      W = narrow ? 360 : 540; X1 = W - 24;
      svg.setAttribute("viewBox", "0 0 " + W + " " + H);
      U.blank(svg);
      var defs = U.add(svg, "defs", {});
      var pat = U.add(defs, "pattern", { id: P.uid + "-hatch", width: 8, height: 8, patternUnits: "userSpaceOnUse", patternTransform: "rotate(45)" });
      U.add(pat, "rect", { x: 0, y: 0, width: 8, height: 8, fill: "#e3d3e0" });
      U.line(pat, 1, 0, 1, 8, "#8a1c4f", 2);
      function path(f) {
        var out = "";
        for (var i = 0; i <= 500; i++) {
          var v = LO + (HI - LO) * i / 500;
          out += (i ? "L" : "M") + sx(v).toFixed(2) + " " + sy(f(v)).toFixed(2);
        }
        return out;
      }
      U.add(svg, "path", { d: path(function (v) { return Math.min(density(v), density(v - d)); }) + "L" + X1 + " " + Y0 + "L" + X0 + " " + Y0 + "Z",
        fill: "url(#" + P.uid + "-hatch)" });
      U.add(svg, "path", { d: path(density), fill: "none", stroke: "#1f6f8b", "stroke-width": 3 });
      U.add(svg, "path", { d: path(function (v) { return density(v - d); }), fill: "none", stroke: "#8a3d00", "stroke-width": 3, "stroke-dasharray": "9 6" });
      U.line(svg, sx(0), TOP, sx(0), Y0, "#1f6f8b", 1.5);
      U.line(svg, sx(d), TOP, sx(d), Y0, "#8a3d00", 1.5, "5 4");
      U.line(svg, X0, Y0, X1, Y0, "#1f2933", 1.5);
      for (var v = LO; v <= HI; v += 2) {
        U.line(svg, sx(v), Y0, sx(v), Y0 + 5, "#1f2933", 1);
        U.label(svg, sx(v), Y0 + 22, U.num(v, 0));
      }
      U.label(svg, W / 2, H - 10, narrow ? "SDs from the Group A mean" : "Standard deviations from the Group A mean");
      U.label(svg, W / 2, 24, "Overlap: " + overlap.toFixed(1) + "%", "middle", 18, "#8a1c4f", 700);
      U.label(svg, W / 2, 48, "Gap between means: d = " + d.toFixed(2), "middle", 16);
      U.label(svg, sx(0) - 10, 78, narrow ? "A (solid)" : "Group A (solid)", "end", 16, "#1f6f8b", 700);
      U.label(svg, sx(d) + 10, 78, narrow ? "B (dashed)" : "Group B (dashed)", "start", 16, "#8a3d00", 700);

      svg.setAttribute("aria-label", "Two bell curves with SD 1 whose means are " + d.toFixed(2) +
        " standard deviations apart. Group A is solid and Group B is dashed. The hatched overlap is " + overlap.toFixed(1) + "%.");
    }

    [dc, size].forEach(function (c) { P.onChange(c, update); });
    P.onResize(update);
    update();
  });
})();

// Two-sample t test explorer. Needs unit3-common.js. No network, nothing stored.
// Usage: <div class="u3-widget t-explorer"></div> plus the two scripts (defer).
(function () {
  "use strict";
  var U = window.SOC317U3;
  if (!U) return;   // unit3-common.js did not load: the css shows the fallback message

  U.ready(".t-explorer", function (root) {
    var P = U.panel(root), num = U.num;
    var W = 540, H = 330, X0 = 24, X1 = 516, Y0 = 270, TOP = 92, LO = 0, HI = 30;
    function sx(v) { return X0 + (v - LO) / (HI - LO) * (X1 - X0); }

    var ma = P.slider("ma", "Group A mean (minutes)", 5, 20, 0.5, 10);
    var mb = P.slider("mb", "Group B mean (minutes)", 5, 20, 0.5, 12);
    var sd = P.slider("sd", "SD in both groups (minutes)", 1, 8, 0.5, 3);
    var size = P.choices("n", "People per group (n)", [5, 10, 20, 40, 80, 200], 20);
    var side = P.select("side", "Research hypothesis", [["two", "A is different from B (two-tailed)"],
      ["less", "A is less than B (one-tailed)"], ["greater", "A is greater than B (one-tailed)"]], "two");
    var alpha = P.select("alpha", "Significance level (\u03b1)", [["0.05", "0.05"], ["0.01", "0.01"]], "0.05");
    P.reset(update);
    var svg = P.svg(W, H);
    var KEY = "Bike trip lengths for individual riders. Group A: solid blue curve. Group B: dashed orange curve.";
    var key = P.text("u3-key", KEY);
    var t = P.table("Two-sample t test", [["gap", "Gap A \u2212 B (minutes)"], ["se", "Standard error (minutes)"], ["t", "t"],
      ["df", "Degrees of freedom"], ["p", "p-value"], ["dec", "Decision"]]);
    var desc = P.sentence();
    P.mount([P.controls, P.buttons, svg, key, t.table, desc]);

    function update() {
      var a = ma.value(), b = mb.value(), s = sd.value(), n = size.value(), kind = side.value(), level = +alpha.value();
      var gap = a - b, se = Math.sqrt(s * s / n + s * s / n), tv = gap / se, df = 2 * n - 2;
      var p = U.tp(tv, df, kind), reject = p < level, shown = U.pText(p, level);

      ma.show(a.toFixed(1)); mb.show(b.toFixed(1)); sd.show(s.toFixed(1)); size.show(String(n));
      t.cells.gap.textContent = num(gap, 1);
      t.cells.se.textContent = se.toFixed(3);
      t.cells.t.textContent = num(tv, 2);
      t.cells.df.textContent = String(df);
      t.cells.p.textContent = shown;
      t.cells.dec.textContent = U.decision(reject);
      var words = { two: "different from", less: "less than", greater: "greater than" }[kind];
      P.say("Testing whether the Group A mean is " + words + " the Group B mean gives t = " + num(tv, 2) +
        " and a p-value of " + shown + ", so you " + (reject ? "reject" : "fail to reject") + " the null at the " + alpha.value() + " level.");

      // On a phone the chart is drawn narrower, so the same text is larger on the screen.
      W = P.narrow() ? 360 : 540; X1 = W - 24;
      svg.setAttribute("viewBox", "0 0 " + W + " " + H);
      U.blank(svg);
      var peak = 1 / (s * Math.sqrt(2 * Math.PI));
      function curve(mean, color, dash) {
        var d = "";
        for (var i = 0; i <= 600; i++) {
          var v = LO + (HI - LO) * i / 600, z = (v - mean) / s;
          var y = Y0 - Math.exp(-z * z / 2) / (s * Math.sqrt(2 * Math.PI)) / peak * (Y0 - TOP);
          d += (i ? "L" : "M") + sx(v).toFixed(2) + " " + y.toFixed(2);
        }
        var path = { d: d, fill: "none", stroke: color, "stroke-width": 3 };
        if (dash) path["stroke-dasharray"] = dash;
        U.add(svg, "path", path);
      }
      curve(a, "#1f6f8b");
      curve(b, "#8a3d00", "9 6");
      U.line(svg, sx(a), 87, sx(a), Y0, "#1f6f8b", 2);
      U.line(svg, sx(b), 87, sx(b), Y0, "#8a3d00", 2, "5 4");
      U.line(svg, X0, Y0, X1, Y0, "#1f2933", 1.5);
      for (var v = LO; v <= HI; v += 5) {
        U.line(svg, sx(v), Y0, sx(v), Y0 + 5, "#1f2933", 1);
        U.label(svg, sx(v), Y0 + 22, String(v));
      }
      U.label(svg, W / 2, H - 10, "Trip length (minutes)");
      function clampX(x, half) { return Math.max(half + 4, Math.min(W - half - 4, x)); }
      U.label(svg, clampX(sx(a), 85), 22, "A mean " + a.toFixed(1) + " (solid)", "middle", 17, "#1f6f8b", 700);
      U.label(svg, clampX(sx(b), 95), 46, "B mean " + b.toFixed(1) + " (dashed)", "middle", 17, "#8a3d00", 700);
      U.label(svg, clampX((sx(a) + sx(b)) / 2, 95), 70, "Gap A \u2212 B = " + num(gap, 1), "middle", 17, "#8a1c4f", 700);
      U.line(svg, sx(a), 80, sx(b), 80, "#8a1c4f", 3);
      U.line(svg, sx(a), 73, sx(a), 87, "#8a1c4f", 3);
      U.line(svg, sx(b), 73, sx(b), 87, "#8a1c4f", 3);

      // Share of each normal curve that falls outside the plotted range (1 percent or more).
      var out = [], negative = false;
      [["A", a], ["B", b]].forEach(function (g) {
        var below = U.ncdf((LO - g[1]) / s), above = 1 - U.ncdf((HI - g[1]) / s);
        if (below >= 0.01) { out.push((100 * below).toFixed(0) + " percent of " + g[0] + " is below " + LO + " minutes"); negative = true; }
        if (above >= 0.01) out.push((100 * above).toFixed(0) + " percent of " + g[0] + " is above " + HI + " minutes");
      });
      var outside = out.length ? " Not shown in the plot: " + out.join("; ") + "." +
        (negative ? " Negative times are impossible; they come from the normal model." : "") : "";
      key.textContent = KEY + outside;

      svg.setAttribute("aria-label", "Two bell curves of trip lengths from 0 to 30 minutes, each with SD " + s.toFixed(1) +
        ". Group A, solid, has mean " + a.toFixed(1) + ". Group B, dashed, has mean " + b.toFixed(1) + ". The gap A minus B is " + num(gap, 1) + " minutes." + outside);
    }

    [ma, mb, sd, size, side, alpha].forEach(function (c) { P.onChange(c, update); });
    P.onResize(update);
    update();
  });
})();

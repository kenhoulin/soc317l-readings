// Significance of a correlation explorer. Needs unit3-common.js. No network, nothing stored.
// Usage: <div class="u3-widget r-explorer"></div> plus the two scripts (defer).
(function () {
  "use strict";
  var U = window.SOC317U3;
  if (!U) return;   // unit3-common.js did not load: the css shows the fallback message

  // Fixed standardized x, plus a standardized residual made exactly uncorrelated with x.
  function fixedSet(n) {
    var q = [], e = [], random = U.rng(1600 + n);
    for (var i = 0; i < n; i++) q.push(U.qnorm((i + 0.5) / n));
    var x = U.standardize(q);
    for (var j = 0; j < n; j++) e.push(U.normal(random));
    e = U.standardize(e);
    var b = 0;
    for (var k = 0; k < n; k++) b += x[k] * e[k] / (n - 1);
    e = U.standardize(e.map(function (v, m) { return v - b * x[m]; }));
    return { x: x, e: e };
  }

  U.ready(".r-explorer", function (root) {
    var P = U.panel(root), num = U.num;
    // LIM is wide enough for every point of every sample size, so no dot is moved to the edge.
    var W = 540, H = 400, X0 = 46, X1 = 524, Y0 = 358, Y1 = 46, LIM = 4.2;
    function sx(v) { return X0 + (Math.max(-LIM, Math.min(LIM, v)) + LIM) / (2 * LIM) * (X1 - X0); }
    function sy(v) { return Y0 - (Math.max(-LIM, Math.min(LIM, v)) + LIM) / (2 * LIM) * (Y0 - Y1); }
    var sets = {};

    var rc = P.slider("r", "Sample correlation (r)", -0.99, 0.99, 0.01, 0.3);
    var size = P.choices("n", "Sample size (n)", [5, 10, 20, 30, 50, 100, 225, 500], 20);
    var side = P.select("side", "Research hypothesis: the population correlation is",
      [["two", "different from 0 (two-tailed)"], ["less", "less than 0 (one-tailed)"], ["greater", "greater than 0 (one-tailed)"]], "two");
    var alpha = P.select("alpha", "Significance level (\u03b1)", [["0.05", "0.05"], ["0.01", "0.01"]], "0.05");
    P.reset(update);
    var svg = P.svg(W, H);
    var t = P.table("Test of a correlation", [["t", "t"], ["df", "Degrees of freedom"], ["p", "p-value"],
      ["crit", "Smallest r, ignoring its sign, that would be significant (the r control moves in steps of 0.01)"], ["dec", "Decision"]]);
    var desc = P.sentence();
    P.mount([P.controls, P.buttons, svg, t.table, desc]);

    function update() {
      var r = rc.value(), n = size.value(), kind = side.value(), a = +alpha.value(), df = n - 2;
      var tv = r * Math.sqrt(df) / Math.sqrt(1 - r * r);
      var p = U.tp(tv, df, kind), reject = p < a, shown = U.pText(p, a);
      var tc = U.tcrit(a, df), crit = tc / Math.sqrt(tc * tc + df);

      rc.show(num(r, 2)); size.show(String(n));
      t.cells.t.textContent = num(tv, 2);
      t.cells.df.textContent = String(df);
      t.cells.p.textContent = shown;
      t.cells.crit.textContent = crit.toFixed(3);
      t.rows.crit.hidden = kind !== "two";
      t.cells.dec.textContent = U.decision(reject);
      var words = { two: "different from 0", greater: "greater than 0", less: "less than 0" }[kind];
      P.say("With r = " + num(r, 2) + " from " + n + " cases, testing whether the correlation is " + words + " gives t = " +
        num(tv, 2) + " and a p-value of " + shown + ", so you " + (reject ? "reject" : "fail to reject") + " the null at the " + alpha.value() + " level.");

      // On a phone the chart is drawn narrower, so the same text is larger on the screen.
      W = P.narrow() ? 360 : 540; X1 = W - 16;
      svg.setAttribute("viewBox", "0 0 " + W + " " + H);
      var set = sets[n] || (sets[n] = fixedSet(n));
      U.blank(svg);
      U.line(svg, X0, Y0, X1, Y0, "#1f2933", 1.5);
      U.line(svg, X0, Y0, X0, Y1, "#1f2933", 1.5);
      var radius = n <= 30 ? 6 : n <= 100 ? 4.5 : n <= 225 ? 3.5 : 2.8;
      for (var i = 0; i < n; i++) {
        var y = r * set.x[i] + Math.sqrt(1 - r * r) * set.e[i];
        U.add(svg, "circle", { cx: sx(set.x[i]).toFixed(2), cy: sy(y).toFixed(2), r: radius, fill: "#1f6f8b", "fill-opacity": 0.75, "class": "u3-dot" });
      }
      U.label(svg, W / 2, 28, "r = " + num(r, 2) + ", n = " + n, "middle", 18, "#1f2933", 700);
      U.label(svg, W / 2, H - 14, "First variable");
      U.label(svg, 24, (Y0 + Y1) / 2, "Second variable").setAttribute("transform", "rotate(-90 24 " + (Y0 + Y1) / 2 + ")");

      svg.setAttribute("aria-label", "Scatterplot of " + n + " points with a sample correlation of " + num(r, 2) + ".");
    }

    [rc, size, side, alpha].forEach(function (c) { P.onChange(c, update); });
    P.onResize(update);
    update();
  });
})();

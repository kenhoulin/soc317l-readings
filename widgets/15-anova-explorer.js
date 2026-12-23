// One-way ANOVA explorer with three groups. Needs unit3-common.js. No network, nothing stored.
// Usage: <div class="u3-widget anova-explorer"></div> plus the two scripts (defer).
(function () {
  "use strict";
  var U = window.SOC317U3;
  if (!U) return;   // unit3-common.js did not load: the css shows the fallback message
  var K = 3;

  // Fixed values: normal quantiles in a scrambled order, mean exactly 0 and sample SD 1 in each group.
  function fixedSet(n) {
    var groups = [];
    for (var g = 0; g < K; g++) {
      var q = [];
      for (var i = 0; i < n; i++) q.push(U.qnorm((i + 0.5) / n));
      groups.push(U.standardize(U.shuffle(q, U.rng(151 + 17 * g))));
    }
    return groups;
  }

  function randomSet(n) {
    var groups = [];
    for (var g = 0; g < K; g++) {
      var z = [];
      for (var i = 0; i < n; i++) z.push(U.normal(Math.random));
      groups.push(z);
    }
    return groups;
  }

  // The analysis of variance for standard scores zs, moved to means 30 - g, 30, 30 + g with SD s.
  function anova(zs, g, s) {
    var n = zs[0].length, N = K * n, mu = [30 - g, 30, 30 + g];
    var data = zs.map(function (z, j) { return z.map(function (v) { return mu[j] + s * v; }); });
    var means = data.map(function (xs) { return xs.reduce(function (a, v) { return a + v; }, 0) / n; });
    var grand = (means[0] + means[1] + means[2]) / K;
    var ssb = 0, ssw = 0;
    data.forEach(function (xs, j) {
      ssb += n * (means[j] - grand) * (means[j] - grand);
      xs.forEach(function (v) { ssw += (v - means[j]) * (v - means[j]); });
    });
    var msb = ssb / (K - 1), msw = ssw / (N - K);
    if (msb < 1e-9) msb = 0;
    var F = msb / msw;
    return { n: n, N: N, data: data, means: means, grand: grand, msb: msb, msw: msw, F: F, p: U.fsf(F, K - 1, N - K) };
  }

  U.ready(".anova-explorer", function (root) {
    var P = U.panel(root), num = U.num;
    var W = 540, H = 376, X0 = 24, X1 = 516, LO = -60, HI = 120, TOP = 34, ROW = 92, BASE = TOP + K * ROW;
    function sx(v) { return X0 + (Math.max(LO, Math.min(HI, v)) - LO) / (HI - LO) * (X1 - X0); }
    var z, draws = 0, hits = 0;
    // Two decimals, with thousands separators.
    function f2(v) { var s = num(v, 2).split("."); return s[0].replace(/\B(?=(\d{3})+(?!\d))/g, ",") + "." + s[1]; }

    var gap = P.slider("g", "Distance between neighboring true means (days)", 0, 20, 1, 10);
    var sd = P.slider("sd", "SD inside each group (days)", 5, 40, 1, 15);
    var size = P.choices("n", "Dogs per group (n)", [5, 10, 20, 50], 10);
    // Draws k new sets of samples, counts the significant ones, and shows the last set.
    function draw(k) {
      for (var i = 0; i < k; i++) {
        z = randomSet(size.value());
        draws++;
        if (anova(z, gap.value(), sd.value()).p < 0.05) hits++;
      }
      tally();
      update();
    }
    P.button("Draw new random samples", "btn-primary", function () { draw(1); });
    P.button("Draw 100 samples", "btn-primary u3-draw100", function () { draw(100); });
    P.reset(function () { restart(); });
    var svg = P.svg(W, H);
    var key = P.text("u3-key", "Dots: dogs. Thick bar: group mean. Dashed line: grand mean. A triangle at an edge is a value beyond the axis. " +
      "The simulation can produce values below 0 days, although a real stay cannot be negative.");
    var t = P.table("Analysis of variance", [["msb", "Mean square between"], ["msw", "Mean square within"], ["F", "F"],
      ["df", "Degrees of freedom (between, within)"], ["p", "p-value"], ["dec", "Decision at 0.05"]]);
    var run = P.text("u3-note u3-run", "");
    var desc = P.sentence();
    P.mount([P.controls, P.buttons, svg, key, t.table, run, desc]);

    function tally() { run.textContent = "Random draws: " + U.count(draws) + ". Significant at 0.05: " + U.count(hits) + "."; }

    function restart() {
      z = fixedSet(size.value());
      draws = 0; hits = 0;
      tally();
      update();
    }

    function update() {
      var g = gap.value(), s = sd.value(), r = anova(z, g, s), n = r.n, means = r.means, grand = r.grand;
      var reject = r.p < 0.05, shown = U.pText(r.p, 0.05);

      gap.show(String(g)); sd.show(String(s)); size.show(String(n));
      t.cells.msb.textContent = f2(r.msb);
      t.cells.msw.textContent = f2(r.msw);
      t.cells.F.textContent = f2(r.F);
      t.cells.df.textContent = (K - 1) + ", " + (r.N - K);
      t.cells.p.textContent = shown;
      t.cells.dec.textContent = U.decision(reject);
      var meanText = means.map(function (m) { return num(m, 1); });
      // The tally is on the page already, so it is added for screen readers only.
      P.say("The three sample means are " + meanText[0] + ", " + meanText[1] + ", and " + meanText[2] +
        " days, and F = " + f2(r.F) + " with a p-value of " + shown + ", so you " + (reject ? "reject" : "fail to reject") +
        " the null at the 0.05 level.", draws ? run.textContent : "");

      // On a phone the chart is drawn narrower, so the same text is larger on the screen.
      var narrow = P.narrow();
      W = narrow ? 360 : 540; X1 = W - 24;
      svg.setAttribute("viewBox", "0 0 " + W + " " + H);
      U.blank(svg);
      var colors = ["#1f6f8b", "#8a3d00", "#8a1c4f"];
      r.data.forEach(function (xs, j) {
        var top = TOP + j * ROW, mid = top + 54;
        U.line(svg, X0, mid, X1, mid, "#d5dbe1", 1);
        xs.forEach(function (v, i) {
          var y = mid + (((i * 0.6180339887 + 0.5) % 1) - 0.5) * 36, x = sx(v);
          if (v < LO || v > HI) {
            var dir = v < LO ? -1 : 1;
            U.add(svg, "polygon", { points: (x + dir * 7) + "," + y + " " + (x - dir * 4) + "," + (y - 6) + " " + (x - dir * 4) + "," + (y + 6), fill: colors[j] });
          } else U.add(svg, "circle", { cx: x, cy: y, r: 4.5, fill: colors[j], "fill-opacity": 0.8, "class": "u3-dot" });
        });
        U.line(svg, sx(means[j]), mid - 27, sx(means[j]), mid + 27, "#1f2933", 6);
        U.label(svg, narrow ? 8 : X0, top + 18, "Group " + (j + 1) + ": mean " + meanText[j], "start", narrow ? 15 : 17, colors[j], 700);
      });
      U.line(svg, sx(grand), TOP - 4, sx(grand), BASE, "#1b6e3a", 2.5, "7 5");
      U.label(svg, sx(grand), 22, "Grand mean " + num(grand, 1), "middle", 16, "#1b6e3a", 700);
      U.line(svg, X0, BASE, X1, BASE, "#1f2933", 1.5);
      for (var v = LO; v <= HI; v += 30) {
        U.line(svg, sx(v), BASE, sx(v), BASE + 5, "#1f2933", 1);
        U.label(svg, sx(v), BASE + 22, num(v, 0));
      }
      U.label(svg, W / 2, H - 10, "Days in the shelter");

      var outside = r.data.map(function (xs) { return xs.filter(function (v) { return v < LO || v > HI; }).length; });
      svg.setAttribute("aria-label", "Dot plot of days in the shelter for three groups of " + n + " dogs. Sample means: " +
        meanText.join(", ") + ". Grand mean: " + num(grand, 1) + "." +
        " Values outside the axis, by group: " + outside.join(", ") + ".");
    }

    // Moving g or SD keeps the current draws and restarts the tally.
    [gap, sd].forEach(function (c) { P.onChange(c, function () { draws = 0; hits = 0; tally(); update(); }); });
    P.onChange(size, restart);
    P.onResize(update);
    restart();
  });
})();

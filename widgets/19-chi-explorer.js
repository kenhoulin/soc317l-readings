// Chi-square test of a 2x2 table. Needs unit3-common.js. No network, nothing stored.
// Usage: <div class="u3-widget chi-explorer"></div> plus the two scripts (defer).
(function () {
  "use strict";
  var U = window.SOC317U3;
  if (!U) return;   // unit3-common.js did not load: the css shows the fallback message
  var GROUPS = ["Renters", "Homeowners"], ANSWERS = ["Plans to leave", "Does not"];

  U.ready(".chi-explorer", function (root) {
    var P = U.panel(root), el = U.el;
    var W = 540, H = 232, X0 = 24, X1 = 516, BAR = 46;
    var LOW = "At least one expected count is below 5, so the chi-square p-value is not reliable.";

    var renters = P.slider("renters", "Renters who plan to leave (percent)", 0, 100, 1, 60);
    var owners = P.slider("owners", "Homeowners who plan to leave (percent)", 0, 100, 1, 50);
    var size = P.choices("n", "People in each group (n)", [20, 50, 100, 200, 400, 1000], 100);
    P.reset(update);
    var svg = P.svg(W, H);

    var two = el("table", { "class": "u3-table u3-two" });
    two.appendChild(el("caption", null, "Observed counts, expected counts, and contributions to chi-square"));
    var head = two.appendChild(el("thead")).appendChild(el("tr"));
    ["Group", ANSWERS[0], ANSWERS[1], "Total"].forEach(function (h) { head.appendChild(el("th", { scope: "col" }, h)); });
    var body = two.appendChild(el("tbody")), cells = [], rowTotals = [], colTotals = [], grand;
    GROUPS.forEach(function (g, i) {
      var tr = body.appendChild(el("tr"));
      tr.appendChild(el("th", { scope: "row" }, g));
      cells.push([0, 1].map(function (j) { return tr.appendChild(el("td", { "data-cell": "c" + i + j })); }));
      rowTotals.push(tr.appendChild(el("td", { "data-cell": "r" + i })));
    });
    var last = body.appendChild(el("tr"));
    last.appendChild(el("th", { scope: "row" }, "Total"));
    colTotals = [0, 1].map(function (j) { return last.appendChild(el("td", { "data-cell": "k" + j })); });
    grand = last.appendChild(el("td", { "data-cell": "N" }));

    var t = P.table("Chi-square test", [["chi", "Chi-square"], ["df", "Degrees of freedom"], ["p", "p-value"], ["dec", "Decision at 0.05"]]);
    var warn = P.note(LOW);
    var desc = P.sentence();
    P.mount([P.controls, P.buttons, svg, two, t.table, warn, desc]);

    // One line of a table cell: a plain label and a bold value.
    function part(td, name, value) {
      var s = td.appendChild(el("span", null, name + " "));
      s.appendChild(el("b", null, value));
    }

    function update() {
      // The sliders step by one person: 5 points with 20 people, 2 points with 50, 1 point otherwise.
      // So the percent shown beside a slider is always the percent in the table.
      var n = size.value(), step = n < 100 ? 100 / n : 1;
      renters.setStep(step); owners.setStep(step);
      var pct = [renters.value(), owners.value()];
      var obs = pct.map(function (q) { var yes = Math.round(q * n / 100); return [yes, n - yes]; });
      var col = [obs[0][0] + obs[1][0], obs[0][1] + obs[1][1]], N = 2 * n;
      var ok = col[0] > 0 && col[1] > 0, chi = 0, low = false;

      renters.show(pct[0] + "%"); owners.show(pct[1] + "%"); size.show(String(n));
      obs.forEach(function (row, i) {
        row.forEach(function (o, j) {
          var e = n * col[j] / N, c = e > 0 ? (o - e) * (o - e) / e : 0, td = cells[i][j];
          chi += c;
          if (e < 5) low = true;
          U.clear(td);
          part(td, "Observed", String(o));
          part(td, "Expected", String(e));          // half the column total, so exact
          part(td, "Adds to chi-square", ok ? c.toFixed(2) : "none");
        });
        rowTotals[i].textContent = String(n);
      });
      colTotals[0].textContent = String(col[0]);
      colTotals[1].textContent = String(col[1]);
      grand.textContent = String(N);

      var p = ok ? U.chisf(chi, 1) : null, reject = ok && p < 0.05, none = "cannot be computed";
      var shown = ok ? U.pText(p, 0.05) : none;
      low = low && ok;                 // when nothing can be computed, that message is enough
      t.cells.chi.textContent = ok ? chi.toFixed(2) : none;
      t.cells.df.textContent = "1";
      t.cells.p.textContent = shown;
      t.cells.dec.textContent = !ok ? none : low ? "Withhold decision" : U.decision(reject);
      warn.hidden = !low;
      var share = obs.map(function (row) { return String(100 * row[0] / n); });   // whole numbers: the sliders step by one person
      var lead = share[0] + "% of renters and " + share[1] + "% of homeowners plan to leave. ";
      // The warning is on the page already, so it is added for screen readers only.
      P.say(ok
        ? lead + "Chi-square is " + chi.toFixed(2) + " and the p-value is " + shown + (low
          ? ". Withhold the decision because an expected count is below 5."
          : ", so you " + (reject ? "reject" : "fail to reject") + " the null at the 0.05 level.")
        : lead + "Everyone gave the same answer, so chi-square cannot be computed.", low ? LOW : "");

      // On a phone the chart is drawn narrower and the key is stacked, so the same text is larger on the screen.
      var narrow = P.narrow();
      W = narrow ? 360 : 540; X1 = W - 24; H = narrow ? 256 : 232;
      svg.setAttribute("viewBox", "0 0 " + W + " " + H);
      U.blank(svg);
      var defs = U.add(svg, "defs", {});
      var pat = U.add(defs, "pattern", { id: P.uid + "-hatch", width: 9, height: 9, patternUnits: "userSpaceOnUse", patternTransform: "rotate(45)" });
      U.add(pat, "rect", { x: 0, y: 0, width: 9, height: 9, fill: "#ffffff" });
      U.line(pat, 1, 0, 1, 9, "#8a3d00", 2);
      function segment(x, y, w, fill) {
        if (w > 0) U.add(svg, "rect", { x: x, y: y, width: w, height: BAR, fill: fill, stroke: "#1f2933", "stroke-width": 1.5 });
      }
      obs.forEach(function (row, i) {
        var y = 34 + i * 80, w = (X1 - X0) * row[0] / n;
        U.label(svg, X0, y - 9, GROUPS[i] + ": " + share[i] + "% plan to leave" + (narrow ? "" : ", " + (100 - 100 * row[0] / n) + "% do not"), "start", 16, "#1f2933", 700);
        segment(X0, y, w, "#1f6f8b");
        segment(X0 + w, y, X1 - X0 - w, "url(#" + P.uid + "-hatch)");
      });
      U.add(svg, "rect", { x: X0, y: 194, width: 24, height: 18, fill: "#1f6f8b", stroke: "#1f2933" });
      U.label(svg, X0 + 32, 209, "Solid: plans to leave", "start");
      var kx = narrow ? X0 : 280, ky = narrow ? 220 : 194;
      U.add(svg, "rect", { x: kx, y: ky, width: 24, height: 18, fill: "url(#" + P.uid + "-hatch)", stroke: "#1f2933" });
      U.label(svg, kx + 32, ky + 15, "Striped: does not", "start");

      svg.setAttribute("aria-label", "Two stacked bars, each adding to 100%. Renters: " + share[0] + "% plan to leave. Homeowners: " + share[1] + "% plan to leave.");
    }

    [renters, owners, size].forEach(function (c) { P.onChange(c, update); });
    P.onResize(update);
    update();
  });
})();

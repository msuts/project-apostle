// Fills in the figures from progress.json. No figure is written into any page:
// if the file cannot be loaded, the pages say so.
(function () {
  "use strict";
  var MONTHS = ["January", "February", "March", "April", "May", "June", "July",
                "August", "September", "October", "November", "December"];
  var CELLS = 400;

  function el(id) { return document.getElementById(id); }
  function n(x) { return typeof x === "number" ? x.toLocaleString("en-US") : "Not given"; }
  function longDate(iso) {
    var p = String(iso).split("-");
    return Number(p[2]) + " " + MONTHS[p[1] - 1] + " " + p[0];
  }
  function make(tag, text, cls) {
    var e = document.createElement(tag);
    if (text !== undefined) e.textContent = text;
    if (cls) e.className = cls;
    return e;
  }
  function shape(tag, attrs, text) {
    var e = document.createElementNS("http://www.w3.org/2000/svg", tag);
    Object.keys(attrs).forEach(function (k) { e.setAttribute(k, attrs[k]); });
    if (text !== undefined) e.textContent = text;
    return e;
  }

  function drawMap(pct, slices) {
    var map = el("map");
    map.textContent = "";
    for (var i = 0; i < CELLS; i++) {
      var cell = make("i");
      var f = slices ? slices[i] : pct / 100 * CELLS - i;
      f = Math.max(0, Math.min(1, f));
      if (f > 0) {
        var fill = make("b");
        if (slices) fill.style.opacity = Math.max(0.12, f);
        else fill.style.right = (100 - f * 100) + "%";
        cell.appendChild(fill);
      }
      map.appendChild(cell);
    }
  }

  // Share over time, on a full 0 to 100 percent scale.
  function drawChart(h) {
    var svg = el("chart"), W = svg.clientWidth, H = svg.clientHeight;
    if (!W || !H) return;
    var L = 42, R = 8, T = 10, B = 28;
    var t0 = Date.parse(h[0][0]), span = Date.parse(h[h.length - 1][0]) - t0 || 1;
    function y(v) { return T + (H - T - B) * (1 - v / 100); }
    svg.textContent = "";
    svg.setAttribute("viewBox", "0 0 " + W + " " + H);
    [0, 25, 50, 75, 100].forEach(function (v) {
      svg.appendChild(shape("line", { x1: L, x2: W - R, y1: y(v), y2: y(v) }));
      svg.appendChild(shape("text", { x: L - 8, y: y(v) + 4, "text-anchor": "end" }, v + "%"));
    });
    var pts = h.map(function (p) {
      return [L + (W - L - R) * (Date.parse(p[0]) - t0) / span, y(p[1])];
    });
    var last = pts[pts.length - 1], latest = h[h.length - 1];
    svg.appendChild(shape("polyline", { points: pts.map(function (p) { return p.join(","); }).join(" ") }));
    svg.appendChild(shape("circle", { cx: last[0], cy: last[1], r: 4.5 }));
    svg.appendChild(shape("text", { "class": "last", x: W - R, y: last[1] < 30 ? last[1] + 22 : last[1] - 12, "text-anchor": "end" }, latest[1] + "%"));
    svg.appendChild(shape("text", { x: L, y: H - 6 }, longDate(h[0][0])));
    svg.appendChild(shape("text", { x: W - R, y: H - 6, "text-anchor": "end" }, longDate(latest[0])));
  }

  function showHistory(h) {
    if (!Array.isArray(h) || h.length < 2) { el("history").hidden = true; return; }
    var first = h[0], latest = h[h.length - 1];
    el("chart").setAttribute("aria-label", "Line chart of the matched share, from " + first[1] + "% on " +
      longDate(first[0]) + " to " + latest[1] + "% on " + longDate(latest[0]) + ".");
    h.forEach(function (p) {
      var tr = make("tr");
      tr.appendChild(make("td", longDate(p[0])));
      tr.appendChild(make("td", p[1] + "%"));
      el("history-rows").appendChild(tr);
    });
    el("history-table").hidden = false;
    drawChart(h);
    window.addEventListener("resize", function () { drawChart(h); });
  }

  function showModules(mods) {
    if (!Array.isArray(mods) || !mods.length) return;
    mods.forEach(function (m) {
      var p = m.total_bytes ? 100 * m.exact_bytes / m.total_bytes : 0;
      var li = make("li"), row = make("div", undefined, "row"), bar = make("div", undefined, "bar"), fill = make("span");
      row.appendChild(make("span", m.name));
      row.appendChild(make("span", p.toFixed(1) + "%"));
      fill.style.width = p + "%";
      bar.appendChild(fill);
      li.appendChild(row);
      li.appendChild(bar);
      li.appendChild(make("div", n(m.exact_bytes) + " of " + n(m.total_bytes) + " bytes", "small soft"));
      el("modules").appendChild(li);
    });
    el("modules-section").hidden = false;
  }

  function showHome(d) {
    var pct = 100 * d.exact_bytes / d.first_party_bytes, share = pct.toFixed(1) + "%";
    var slices = Array.isArray(d.map) && d.map.length === CELLS ? d.map : null;
    el("headline").textContent = share + " of Deus Ex: Invisible War's own code has been rebuilt to match the original, byte for byte.";
    drawMap(pct, slices);
    el("map").setAttribute("aria-label", "Map of the game's own code in " + CELLS + " squares. " + share + " of it is matched.");
    el("map-note").textContent = "Each square is one four-hundredth of the game's own code" + (slices
      ? ", in the order it sits in the original program. Darker means more of that slice is matched."
      : ". Squares fill in proportion to progress.");
    el("f-functions").textContent = n(d.exact_functions);
    el("f-bytes").textContent = n(d.exact_bytes);
    el("f-total").textContent = "of " + n(d.first_party_bytes) + " bytes matched";
    el("f-equivalent").textContent = n(d.equivalent_functions);
    if (d.checks && d.checks.recordings) {
      el("f-recordings").textContent = n(d.checks.recordings);
      el("f-frames").textContent = "recorded play sessions replayed identically at the last update" +
        (d.checks.frames ? ", " + n(d.checks.frames) + " frames in all" : "");
      el("checks").hidden = false;
    }
    showModules(d.modules);
    showHistory(d.history);
  }

  function failed() {
    el("as-of").textContent = "The date of the latest figures could not be loaded.";
    if (!home) return;
    document.querySelectorAll(".figures").forEach(function (e) { e.hidden = true; });
    var note = el("map-note"), link = make("a", "project's page on GitHub");
    link.href = "https://github.com/msuts/project-apostle#readme";
    note.textContent = "The current figures could not be loaded. Try again later, or see them on the ";
    note.appendChild(link);
    note.appendChild(document.createTextNode("."));
  }

  var home = el("map");
  if (home) drawMap(0, null);
  fetch("progress.json", { cache: "no-cache" })
    .then(function (r) {
      if (!r.ok) throw new Error("progress.json: " + r.status);
      return r.json();
    })
    .then(function (d) {
      if (!d.as_of || !(d.exact_bytes >= 0) || !(d.first_party_bytes > 0)) throw new Error("progress.json is incomplete");
      if (home) showHome(d);
      el("as-of").textContent = "Progress figures as of " + longDate(d.as_of) + ".";
    })
    .catch(failed);
})();

/* studio-workshop.js: the room's inputs, the decision ledger and the composer, for decks
 * that run a discussion. Plain JavaScript; inlined by build.py after studio-deck.js.
 *   [data-key="c1"]                      an input or textarea kept in this browser
 *   [data-ledger="x"] + [data-ledger-clear="x"] / [data-ledger-copy="x"] / [data-ledger-print]
 *   [data-composer="x"] > select[data-field] + [data-composer-out="x"]
 *     + a JSON script element [data-composer-rules="x"] holding {rules, none, labels}
 * Keys are prefixed with html[data-keep] (or the file name), so two decks never share notes.
 */
(function () {
  var D = document;
  function $$(s, el) { return Array.prototype.slice.call((el || D).querySelectorAll(s)); }
  function esc(s) { return String(s == null ? "" : s).replace(/[&<>"]/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]; }); }
  var P = "keep." + (D.documentElement.getAttribute("data-keep") || location.pathname.split("/").pop() || "deck") + ".";
  function get(k) { try { return localStorage.getItem(P + k); } catch (e) { return null; } }
  function put(k, v) { try { localStorage.setItem(P + k, v); } catch (e) {} }

  // inputs the room fills in
  $$("[data-key]").forEach(function (el) {
    var v = get(el.getAttribute("data-key")); if (v !== null) el.value = v;
    el.addEventListener("input", function () { put(el.getAttribute("data-key"), el.value); });
  });
  D.addEventListener("click", function (e) {
    var c = e.target.closest("[data-ledger-clear]");
    if (c) {
      var box = D.querySelector('[data-ledger="' + c.getAttribute("data-ledger-clear") + '"]');
      if (box && confirm("Clear what was typed here? This cannot be undone.")) $$("[data-key]", box).forEach(function (el) { el.value = ""; put(el.getAttribute("data-key"), ""); });
      return;
    }
    if (e.target.closest("[data-ledger-print]")) { window.print(); return; }
    var cp = e.target.closest("[data-ledger-copy]");
    if (cp) {
      var t = D.querySelector('[data-ledger="' + cp.getAttribute("data-ledger-copy") + '"]');
      if (!t) return;
      var rows = $$("tr", t).map(function (tr) {
        return "| " + $$("th,td", tr).map(function (c) { var i = c.querySelector("input,textarea"); return (i ? i.value : c.textContent).replace(/\s+/g, " ").replace(/\|/g, "/").trim(); }).join(" | ") + " |";
      });
      if (rows.length > 1) rows.splice(1, 0, rows[0].replace(/[^|]+/g, " --- "));
      var md = rows.join("\n");
      var done = function () { var old = cp.textContent; cp.textContent = "Copied as Markdown"; cp.classList.add("done"); setTimeout(function () { cp.textContent = old; cp.classList.remove("done"); }, 1600); };
      if (navigator.clipboard) navigator.clipboard.writeText(md).then(done, function () { prompt("Copy the ledger:", md); });
      else prompt("Copy the ledger:", md);
    }
  });

  // the composer: pick one value per field; the first rule that matches gives the verdict
  $$("[data-composer]").forEach(function (box) {
    var name = box.getAttribute("data-composer");
    var out = D.querySelector('[data-composer-out="' + name + '"]');
    var spec = {}; var tag = D.querySelector('[data-composer-rules="' + name + '"]');
    try { spec = JSON.parse(tag.textContent); } catch (e) { console.warn("composer " + name + ": rules are not valid JSON", e); return; }
    var sels = $$("select[data-field]", box), labels = spec.labels || { ok: "Exists today", later: "Exists, once a piece is built", no: "Not on our route" };
    sels.forEach(function (s) {
      var v = get("cmp." + name + "." + s.getAttribute("data-field"));
      if (v && $$("option", s).some(function (o) { return o.value === v; })) s.value = v;
      s.addEventListener("change", function () { put("cmp." + name + "." + s.getAttribute("data-field"), s.value); render(); });
    });
    function pick() { var o = {}; sels.forEach(function (s) { o[s.getAttribute("data-field")] = s.value; }); return o; }
    function text(f, v) { var s = sels.filter(function (x) { return x.getAttribute("data-field") === f; })[0]; var o = s && $$("option", s).filter(function (x) { return x.value === v; })[0]; return o ? o.textContent : v; }
    function hit(w, f, v) { var c = w[f]; return c == null || c === "*" || c === v || (Array.isArray(c) && c.indexOf(v) > -1); }
    function misses(r, sel) { return Object.keys(sel).filter(function (f) { return !hit(r.when || {}, f, sel[f]); }); }
    function fill(s, sel) { return String(s || "").replace(/\{(\w+)\}/g, function (_, f) { return esc(text(f, sel[f])); }); }
    function render() {
      var sel = pick(), r = (spec.rules || []).filter(function (x) { return !misses(x, sel).length; })[0];
      var v = r ? r.verdict || "ok" : "no";
      out.className = "verdictcard " + v;
      var h = '<p class="gtag">' + esc(labels[v] || v) + "</p><h4>" + (r ? fill(r.title, sel) : fill((spec.none || {}).title || "No route from {" + Object.keys(sel)[0] + "} with these choices", sel)) + "</h4>";
      if (r && r.chain) h += '<div class="chain">' + r.chain.map(function (c, i) { return (i ? "<i>→</i>" : "") + '<span class="' + esc(c.mark || "") + '"><b>' + esc(c.cap || "") + "</b>" + fill(c.text, sel) + "</span>"; }).join("") + "</div>";
      var why = r ? r.why : (spec.none || {}).why;
      if (why) h += "<p>" + fill(why, sel) + "</p>";
      if (r && r.needs && r.needs.length) h += "<p><b>Still to build</b></p><ul>" + r.needs.map(function (n) { return "<li>" + fill(n, sel) + "</li>"; }).join("") + "</ul>";
      else if (r && v === "ok") h += "<p><b>Nothing to build.</b></p>";
      var near = (spec.rules || []).filter(function (x) { return x !== r && misses(x, sel).length === 1; }).slice(0, 3);
      if (near.length) h += '<div class="alt compose-alt"><b>Closest</b> ' + near.map(function (x, i) {
        return '<button type="button" data-near="' + i + '">' + fill(x.title, Object.assign({}, sel, x.when)) + "</button>" + ' <span class="pill ' + esc(x.verdict === "ok" ? "today" : x.verdict === "later" ? "later" : "no") + '">' + esc(labels[x.verdict || "ok"] || "") + "</span>";
      }).join(" · ") + "</div>";
      if (r && r.link) h += '<p><a class="maplink" href="' + esc(r.link.href) + '">' + esc(r.link.label || "See it on the map") + "</a></p>";
      out.innerHTML = h;
      $$("[data-near]", out).forEach(function (b) {
        b.addEventListener("click", function () {
          var x = near[+b.getAttribute("data-near")];
          sels.forEach(function (s) { var w = x.when[s.getAttribute("data-field")]; var val = Array.isArray(w) ? w[0] : w; if (val && val !== "*") { s.value = val; put("cmp." + name + "." + s.getAttribute("data-field"), val); } });
          render();
        });
      });
    }
    render();
  });
})();

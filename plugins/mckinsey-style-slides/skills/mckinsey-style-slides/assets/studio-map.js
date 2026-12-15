/* studio-map.js: the explorable, multi-dimension map. Plain JavaScript, no dependencies.
 * Reads script#map-data (written by scripts/build_map.py). Every view is a URL hash, so
 * Back, Forward, links from a deck and bookmarks all work:
 *   #map?x=<dim>&y=<dim>&f=<dim>:<value>,…&n=<node>&h=<node>,…&all=1
 *   #path/<id>?step=<k>&n=<node>&all=1      #paths
 *   #compare   #compare/<id>               #coverage?d=<dim>&g=<dim>     #links
 */
(function () {
  var D = document, M = JSON.parse(D.getElementById("map-data").textContent);
  function $(s, el) { return (el || D).querySelector(s); }
  function $$(s, el) { return Array.prototype.slice.call((el || D).querySelectorAll(s)); }
  function esc(s) { return String(s == null ? "" : s).replace(/[&<>"]/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]; }); }
  function plain(s) { var d = D.createElement("div"); d.innerHTML = s || ""; return d.textContent; }
  var SVGNS = "http://www.w3.org/2000/svg";

  // ---- index ---------------------------------------------------------------------
  var byId = {}, dims = {}, kids = {}, relsOf = {}, paths = {}, comps = {};
  M.nodes.forEach(function (n) { byId[n.id] = n; relsOf[n.id] = []; });
  M.nodes.forEach(function (n) { if (n.in) (kids[n.in] = kids[n.in] || []).push(n.id); });
  M.dimensions.forEach(function (d) { dims[d.id] = d; d.pos = {}; d.values.forEach(function (v, i) { d.pos[v.id] = i; }); });
  M.relations.forEach(function (r) { relsOf[r.from].push(r); if (r.to !== r.from) relsOf[r.to].push(r); });
  M.paths.forEach(function (p) { paths[p.id] = p; });
  M.comparisons.forEach(function (c) { comps[c.id] = c; });
  var NONE = "—";
  function label(dim, v) { if (v === NONE) return "Not placed"; var d = dims[dim]; return d && d.values[d.pos[v]] ? d.values[d.pos[v]].label : v; }

  // ---- route ---------------------------------------------------------------------
  var VIEWS = ["map", "path", "paths", "compare", "coverage", "links"];
  // a link cut short by a mail client can end inside a %-escape: read it as typed instead of failing
  function dec(s) { try { return decodeURIComponent(s); } catch (e) { return s; } }
  function parse(hash) {
    var h = (hash || "").replace(/^#/, ""), i = h.indexOf("?"), q = {};
    var head = i < 0 ? h : h.slice(0, i), qs = i < 0 ? "" : h.slice(i + 1);
    qs.split("&").forEach(function (kv) { if (!kv) return; var p = kv.split("="); q[dec(p[0])] = dec(p.slice(1).join("=")); });
    var parts = head.split("/");
    // an unknown view (a typo, an old link) opens the map rather than an empty page
    return { view: VIEWS.indexOf(parts[0]) < 0 ? "map" : parts[0], arg: dec(parts.slice(1).join("/")), q: q };
  }
  function fmt(r) {
    var s = "#" + r.view + (r.arg ? "/" + encodeURIComponent(r.arg) : "");
    var ks = Object.keys(r.q).filter(function (k) { return r.q[k] !== "" && r.q[k] != null; });
    return ks.length ? s + "?" + ks.map(function (k) { return k + "=" + encodeURIComponent(r.q[k]).replace(/%2C/g, ",").replace(/%3A/g, ":"); }).join("&") : s;
  }
  var R = parse(location.hash);
  function go(r, replace) {
    var s = fmt(r);
    if (s !== location.hash) { try { history[replace ? "replaceState" : "pushState"](null, "", s); } catch (e) { location.hash = s; } }
    R = parse(s); render();
  }
  function set(ch, replace) {
    var r = { view: R.view, arg: R.arg, q: Object.assign({}, R.q) };
    Object.keys(ch).forEach(function (k) { if (k === "view") r.view = ch.view; else if (k === "arg") r.arg = ch.arg; else r.q[k] = ch[k]; });
    go(r, replace);
  }
  function open(view, arg, q) { go({ view: view, arg: arg || "", q: q || {} }); }
  window.addEventListener("popstate", function () { R = parse(location.hash); render(); });
  window.addEventListener("hashchange", function () { var r = parse(location.hash); if (fmt(r) !== fmt(R)) { R = r; render(); } });

  // ---- state helpers ---------------------------------------------------------------
  function axes() {
    var x = dims[R.q.x] ? R.q.x : M.layout.x, y = dims[R.q.y] ? R.q.y : M.layout.y;
    if (x === y) y = M.dimensions.filter(function (d) { return d.id !== x; })[0].id;
    return { x: x, y: y };
  }
  function filters() {
    var f = {};
    (R.q.f || "").split(",").forEach(function (kv) { var i = kv.indexOf(":"); if (i < 1) return; var k = kv.slice(0, i), v = kv.slice(i + 1); (f[k] = f[k] || []).push(v); });
    return f;
  }
  function setFilters(f) {
    var out = [];
    Object.keys(f).forEach(function (k) { f[k].forEach(function (v) { out.push(k + ":" + v); }); });
    set({ f: out.join(",") });
  }
  function passes(n, f) {
    return Object.keys(f).every(function (k) {
      if (k === "status") return f[k].indexOf(n.status) > -1;
      if (k === "kind") return f[k].indexOf(n.kind) > -1;
      var have = n.at[k] || [];
      return f[k].some(function (v) { return have.indexOf(v) > -1; });
    });
  }
  function neighbours(id) {
    var out = {};
    relsOf[id].forEach(function (r) { out[r.from === id ? r.to : r.from] = 1; });
    if (byId[id].in) out[byId[id].in] = 1;
    (kids[id] || []).forEach(function (k) { out[k] = 1; });
    delete out[id];
    return Object.keys(out);
  }
  // the run-time chain: relation types marked chain: true, followed downstream up to 3 levels
  function closure(id) {
    var out = {}, frontier = [id];
    for (var d = 0; d < 3; d++) {
      var next = [];
      frontier.forEach(function (x) {
        relsOf[x].forEach(function (r) {
          if (r.from === x && M.relation_types[r.type].chain && r.to !== id && !out[r.to]) { out[r.to] = r; next.push(r.to); }
        });
      });
      frontier = next;
    }
    return out;
  }
  function drawTypes() {
    if (R.q.rt != null) return R.q.rt.split(",").filter(Boolean);
    return Object.keys(M.relation_types).filter(function (t) { return M.relation_types[t].draw !== false; });
  }

  // ---- header, tabs, search ----------------------------------------------------------
  var meta = M.meta || {};
  $("#m-eyebrow").textContent = meta.eyebrow || "Map · Company X";
  $("#m-title").textContent = meta.title || "";
  $("#m-lede").innerHTML = meta.lede || "";
  if (meta.guide) { var g = $("#m-guide"); g.href = meta.guide; g.hidden = false; }
  var TABS = [["map", "Map"]];
  if (M.paths.length) TABS.push(["paths", "Paths"]);
  if (M.comparisons.length) TABS.push(["compare", "Compare"]);
  TABS.push(["coverage", "Coverage"]);
  if (M.relations.length) TABS.push(["links", "Links"]);
  $("#m-tabs").innerHTML = TABS.map(function (t) { return '<a role="tab" href="#' + t[0] + '" data-tab="' + t[0] + '">' + t[1] + "</a>"; }).join("");
  $("#m-back").onclick = function () { history.back(); };
  $("#m-fwd").onclick = function () { history.forward(); };
  var sugg = [];
  M.nodes.forEach(function (n) { sugg.push({ t: n.name + (n.sub ? " · " + n.sub : ""), go: function () { open("map", "", Object.assign(keepAxes(), { n: n.id })); }, n: n }); });
  M.paths.forEach(function (p) { sugg.push({ t: p.title + " · path", go: function () { open("path", p.id); } }); });
  M.comparisons.forEach(function (c) { sugg.push({ t: c.title + " · comparison", go: function () { open("compare", c.id); } }); });
  $("#m-sugg").innerHTML = sugg.map(function (s) { return '<option value="' + esc(s.t) + '">'; }).join("");
  function keepAxes() { var q = {}; if (R.q.x) q.x = R.q.x; if (R.q.y) q.y = R.q.y; if (R.q.f) q.f = R.q.f; return q; }
  var Q = $("#m-q");
  function matches(n, s) { s = s.toLowerCase(); return (n.name + " " + n.sub + " " + n.id + " " + n.tags.join(" ") + " " + plain(n.note)).toLowerCase().indexOf(s) > -1; }
  Q.addEventListener("input", function () {
    var hit = sugg.filter(function (s) { return s.t === Q.value; })[0];
    if (hit) { hit.go(); Q.value = ""; Q.blur(); paintSearch(); return; }
    paintSearch();
  });
  Q.addEventListener("keydown", function (e) {
    if (e.key === "Escape") { Q.value = ""; paintSearch(); Q.blur(); }
    if (e.key !== "Enter" || !Q.value.trim()) return;
    var s = Q.value.trim().toLowerCase();
    var hit = sugg.filter(function (x) { return x.t.toLowerCase().indexOf(s) === 0; })[0] ||
              sugg.filter(function (x) { return x.n ? matches(x.n, s) : x.t.toLowerCase().indexOf(s) > -1; })[0];
    if (hit) { hit.go(); Q.value = ""; Q.blur(); paintSearch(); }
  });
  function paintSearch() {
    var s = Q.value.trim();
    $$(".mnode, .mkid").forEach(function (el) { el.classList.toggle("is-nomatch", s.length > 1 && !matches(byId[el.getAttribute("data-id")], s)); });
  }

  // ---- render ----------------------------------------------------------------------
  var stage = $("#m-stage"), ctl = $("#m-ctl"), strip = $("#m-strip"), card = $("#m-card");
  // Every view is drawn again from the route, which would drop the keyboard focus: note what
  // had it (a box, a filter, a select, a step) and hand it back to the same control once redrawn.
  var HOLDS = ["data-id", "data-axis", "data-cov", "data-rt", "data-step", "data-f", "data-go", "data-all", "data-swap", "data-unfocus", "data-fclear"];
  function held() {
    var el = D.activeElement, box = [stage, ctl, strip, card].filter(function (b) { return el && b.contains(el); })[0];
    if (!box) return null;
    for (var i = 0; i < HOLDS.length; i++) {
      if (!el.hasAttribute(HOLDS[i])) continue;
      var name = HOLDS[i], val = el.getAttribute(name);
      var same = function (b) { return $$("[" + name + "]", b).filter(function (x) { return x.getAttribute(name) === val; }); };
      return { box: box, same: same, nth: same(box).indexOf(el) };
    }
    return null;
  }
  function render() {
    var keep = held();
    draw();
    if (keep && !keep.box.contains(D.activeElement)) {
      var again = keep.same(keep.box), el = again[keep.nth] || again[0];
      if (el && !keep.box.hidden) { try { el.focus({ preventScroll: true }); } catch (e) { el.focus(); } }
    }
  }
  function draw() {
    var v = R.view;
    if (v === "path" && !paths[R.arg]) v = "paths";
    if (v === "compare" && R.arg && !comps[R.arg]) R.arg = "";
    var tab = v === "path" ? "paths" : v;
    $$("#m-tabs [data-tab]").forEach(function (t) { t.setAttribute("aria-selected", t.getAttribute("data-tab") === tab ? "true" : "false"); });
    D.documentElement.setAttribute("data-view", v);
    strip.hidden = v !== "path";
    if (v === "map" || v === "path") renderMap(v === "path" ? paths[R.arg] : null);
    else { ctl.innerHTML = ""; card.hidden = true; }
    if (v === "paths") renderPaths();
    if (v === "compare") renderCompare();
    if (v === "coverage") renderCoverage();
    if (v === "links") renderLinks();
    renderLegend(v);
    paintSearch();
    var t = meta.title || "Map";
    D.title = (v === "path" ? paths[R.arg].title + " · " : R.q.n && byId[R.q.n] ? byId[R.q.n].name + " · " : "") + t;
  }

  // ---- the map -----------------------------------------------------------------------
  function renderMap(path) {
    var ax = axes(), X = dims[ax.x], Y = dims[ax.y], f = filters();
    var focus = R.q.n && byId[R.q.n] ? R.q.n : null;
    var hl = (R.q.h || "").split(",").filter(function (x) { return byId[x]; });
    var hi = null;
    if (path || focus || hl.length) {
      hi = {};
      if (path) { path.steps.forEach(function (s) { hi[s.node] = 1; }); path.also.forEach(function (x) { hi[x] = 1; }); }
      if (focus) { hi[focus] = 1; neighbours(focus).forEach(function (x) { hi[x] = 1; }); Object.keys(closure(focus)).forEach(function (x) { hi[x] = 1; }); }
      hl.forEach(function (x) { hi[x] = 1; });
    }
    var compact = !!hi && R.q.all !== "1";
    var filtered = Object.keys(f).length > 0;
    var shown = M.nodes.filter(function (n) { return passes(n, f) || (hi && hi[n.id]); });
    var shownIds = {}; shown.forEach(function (n) { shownIds[n.id] = 1; });
    function xs(n) { return (n.at[X.id] && n.at[X.id].length) ? n.at[X.id] : [NONE]; }
    function ys(n) { return (n.at[Y.id] && n.at[Y.id].length) ? n.at[Y.id] : [NONE]; }
    var cells = {}, used = { x: {}, y: {} }, usedHi = { x: {}, y: {} };
    function nestedIn(n, x, y) {
      var p = n.in && byId[n.in];
      return !!p && shownIds[p.id] && xs(p).indexOf(x) > -1 && ys(p).indexOf(y) > -1;
    }
    function inPlay(id) { return hi[id] || (kids[id] || []).some(function (k) { return hi[k]; }); }
    shown.forEach(function (n) {
      xs(n).forEach(function (x) {
        ys(n).forEach(function (y) {
          if (!nestedIn(n, x, y)) { var k = x + "|" + y; (cells[k] = cells[k] || []).push(n); }
          used.x[x] = used.y[y] = 1;
          if (hi && hi[n.id]) usedHi.x[x] = usedHi.y[y] = 1;
        });
      });
    });
    var cols = X.values.map(function (v) { return v.id; }), rows = Y.values.map(function (v) { return v.id; });
    if (used.x[NONE]) cols.push(NONE);
    if (used.y[NONE]) rows.push(NONE);
    if (compact) { cols = cols.filter(function (c) { return usedHi.x[c]; }); rows = rows.filter(function (r) { return usedHi.y[r]; }); }
    else if (filtered) { cols = cols.filter(function (c) { return used.x[c]; }); rows = rows.filter(function (r) { return used.y[r]; }); }
    if (path && compact) {
      var first = {};
      path.steps.forEach(function (s, i) { xs(byId[s.node]).forEach(function (x) { if (!(x in first)) first[x] = i; }); });
      cols.sort(function (a, b) { return (a in first ? first[a] : 1e3) - (b in first ? first[b] : 1e3); });
    }
    // badges: which steps each node is on
    var steps = {}, cur = path ? Math.max(0, Math.min(path.steps.length, +R.q.step || 0)) : 0;
    if (path) path.steps.forEach(function (s, i) { (steps[s.node] = steps[s.node] || []).push({ k: i + 1, mark: s.mark, gap: !!s.gap && s.mark === "today" }); });
    var cmp = comps[R.q.c] || null;
    function cls(n) {
      var c = "k-" + n.kind + " s-" + n.status;
      if (hi && !hi[n.id]) c += " is-dim";
      if (focus === n.id) c += " is-focus";
      if (path && cur && path.steps[cur - 1].node === n.id) c += " is-step";
      if (steps[n.id]) c += " on-path";
      if (path && !steps[n.id] && path.also.indexOf(n.id) > -1) c += " is-around";
      if (steps[n.id] && steps[n.id].some(function (s) { return s.gap; })) c += " has-gap";
      return c;
    }
    function badges(n) {
      var b = (steps[n.id] || []).map(function (s) { return '<i class="mstep m-' + s.mark + (s.k === cur ? " is-cur" : "") + '">' + s.k + "</i>"; }).join("");
      if ((steps[n.id] || []).some(function (s) { return s.gap; })) b += '<b class="mgapflag">GAP</b>';
      if (cmp && cmp.verdicts[n.id]) b += '<span class="mverdict v-' + cmp.verdicts[n.id].replace(/ /g, "-") + '">' + esc(cmp.verdicts[n.id]) + "</span>";
      return b;
    }
    function nodeHtml(n, x, y) {
      var ks = (kids[n.id] || []).map(function (k) { return byId[k]; }).filter(function (k) { return shownIds[k.id] && nestedIn(k, x, y); });
      var inner = '<span class="mn-top">' + (badges(n) ? '<span class="mn-badges">' + badges(n) + "</span>" : "") +
        '<span class="mn-name">' + esc(n.name) + "</span>" + (n.limits.length ? '<span class="mn-lim" title="' + n.limits.length + ' limit(s)">' + n.limits.length + "</span>" : "") + "</span>" +
        (n.sub ? '<span class="mn-sub">' + esc(n.sub) + "</span>" : "");
      if (ks.length) inner += '<span class="mn-kids">' + ks.map(function (k) { return nodeHtml(k, x, y).replace('class="mnode ', 'class="mkid mnode '); }).join("") + "</span>";
      return '<div class="mnode ' + cls(n) + '" role="button" tabindex="0" data-id="' + esc(n.id) + '" aria-pressed="' + (focus === n.id) + '">' + inner + "</div>";
    }
    var vx = function (c) { return X.values[X.pos[c]] || { group: "", status: "", note: "" }; };
    var vy = function (r) { return Y.values[Y.pos[r]] || { group: "", status: "", note: "" }; };
    var groupsX = cols.some(function (c) { return vx(c).group; });
    var html = '<div class="mgrid-wrap"><div class="mgrid' + (groupsX ? " has-groups" : "") + '" style="grid-template-columns:var(--rowh) repeat(' + cols.length + ',minmax(var(--colw),1fr))">';
    html += '<div class="mcorner"' + (groupsX ? ' style="grid-row:span 2"' : "") + "><span>" + esc(Y.label) + " ↓</span><span>" + esc(X.label) + " →</span></div>";
    if (groupsX) for (var gi = 0; gi < cols.length;) {
      var gname = vx(cols[gi]).group, span = 1;
      while (gi + span < cols.length && vx(cols[gi + span]).group === gname) span++;
      html += '<div class="mcolg" style="grid-column:span ' + span + '">' + esc(gname) + "</div>";
      gi += span;
    }
    cols.forEach(function (c) {
      var v = vx(c);
      html += '<div class="mcolh' + (v.status ? " st-" + esc(v.status) : "") + '" title="' + esc(plain(v.note)) + '">' + esc(label(X.id, c)) + (v.status && v.status !== "in-use" ? "<small>" + esc(v.status) + "</small>" : "") + "</div>";
    });
    var lastG = null;
    rows.forEach(function (r) {
      var v = vy(r);
      if (v.group && v.group !== lastG) html += '<div class="mrowg" style="grid-column:1/-1"><span>' + esc(v.group) + "</span></div>";
      lastG = v.group;
      html += '<div class="mrowh' + (v.status ? " st-" + esc(v.status) : "") + '" title="' + esc(plain(v.note)) + '">' + esc(label(Y.id, r)) + "</div>";
      cols.forEach(function (c) {
        var list = (cells[c + "|" + r] || []).filter(function (n) { return !compact || inPlay(n.id); });
        html += '<div class="mcell' + (list.length ? "" : " is-empty") + '">' + list.map(function (n) { return nodeHtml(n, c, r); }).join("") + "</div>";
      });
    });
    html += '</div><svg class="mwires" aria-hidden="true"></svg></div>';
    if (!cols.length || !rows.length) html = '<p class="mempty">Nothing matches these filters. <a href="' + fmt({ view: R.view, arg: R.arg, q: { x: R.q.x || "", y: R.q.y || "" } }) + '">Clear them</a>.</p>';
    stage.innerHTML = html;
    mapControls(ax, f, !!hi);
    if (path) renderStrip(path, cur); else strip.innerHTML = "";
    renderCard(focus);
    wires(path, cur, focus);
  }

  function mapControls(ax, f, focused) {
    var opts = function (sel) { return M.dimensions.map(function (d) { return '<option value="' + esc(d.id) + '"' + (d.id === sel ? " selected" : "") + ">" + esc(d.label) + "</option>"; }).join(""); };
    var nf = Object.keys(f).reduce(function (a, k) { return a + f[k].length; }, 0);
    var groups = M.dimensions.map(function (d) { return { id: d.id, label: d.label, values: d.values.map(function (v) { return [v.id, v.label]; }) }; });
    var st = {}, kd = {};
    M.nodes.forEach(function (n) { st[n.status] = 1; kd[n.kind] = 1; });
    groups.push({ id: "status", label: "Status", values: Object.keys(st).map(function (s) { return [s, M.statuses[s] || s]; }) });
    groups.push({ id: "kind", label: "Kind", values: Object.keys(kd).map(function (k) { return [k, M.kinds[k] || k]; }) });
    var h = '<label>Columns <select data-axis="x">' + opts(ax.x) + '</select></label><button type="button" class="mbtn" data-swap title="Swap columns and rows">⇄</button>' +
      '<label>Rows <select data-axis="y">' + opts(ax.y) + "</select></label>";
    h += '<details class="mfilters"' + (nf ? " open" : "") + "><summary>Filter" + (nf ? " (" + nf + ")" : "") + "</summary><div>";
    groups.forEach(function (g) {
      h += '<div class="mfg"><span>' + esc(g.label) + "</span>" + g.values.map(function (v) {
        var on = (f[g.id] || []).indexOf(v[0]) > -1;
        return '<button type="button" class="mchip' + (on ? " on" : "") + '" aria-pressed="' + on + '" data-f="' + esc(g.id) + ":" + esc(v[0]) + '">' + esc(v[1]) + "</button>";
      }).join("") + "</div>";
    });
    h += (nf ? '<button type="button" class="mbtn" data-fclear>Clear filters</button>' : "") + "</div></details>";
    if (focused) h += '<label class="mtoggle"><input type="checkbox" data-all' + (R.q.all === "1" ? " checked" : "") + "> Whole map</label>";
    if (R.q.n || R.q.h) h += '<button type="button" class="mbtn" data-unfocus>Clear the selection</button>';
    ctl.innerHTML = h;
  }

  function renderStrip(p, cur) {
    var i = M.paths.indexOf(p), prev = M.paths[i - 1], next = M.paths[i + 1];
    var marks = { today: 0, later: 0, build: 0 };
    p.steps.forEach(function (s) { marks[s.mark]++; });
    var h = '<div class="ms-head"><p class="kick">Path' + (p.group ? " · " + esc(p.group) : "") + " · " + p.steps.length + " steps</p><h2>" + esc(p.title) + "</h2>" +
      (p.lede ? '<div class="lede">' + p.lede + "</div>" : "") +
      (p.status === "proposed" ? '<p class="ms-proposed">Proposed path: nothing runs it end to end today.</p>' : "") + "</div>";
    if (p.facts.length) h += '<dl class="ms-facts">' + p.facts.map(function (x) { return "<div><dt>" + esc(x.label) + "</dt><dd>" + x.text + "</dd></div>"; }).join("") + "</dl>";
    h += '<ol class="ms-steps">' + p.steps.map(function (s, k) {
      var n = byId[s.node];
      return '<li class="m-' + s.mark + (k + 1 === cur ? " is-cur" : "") + '"><button type="button" data-step="' + (k + 1) + '"><i>' + (k + 1) + "</i><b>" + esc(s.label || n.name) + "</b>" + (s.text ? "<span>" + s.text + "</span>" : "") +
        (s.gap ? '<em class="ms-gap">' + (s.mark === "today" ? "Gap: " : "") + s.gap + "</em>" : "") + "</button></li>";
    }).join("") + "</ol>";
    if (p.also.length) h += '<p class="ms-also"><span>Around the path</span>' + p.also.map(function (id) { return '<a href="#" data-go="' + esc(id) + '">' + esc(byId[id].name) + "</a>"; }).join("") + "</p>";
    if (p.gaps.length) h += '<div class="ms-gaps"><span>Not there yet</span><ul>' + p.gaps.map(function (g) { return "<li>" + g + "</li>"; }).join("") + "</ul></div>";
    h += '<div class="ms-nav"><span class="ms-count">' + [marks.today ? marks.today + " today" : "", marks.later ? marks.later + " later" : "", marks.build ? marks.build + " to build" : ""].filter(Boolean).join(" · ") + "</span>" +
      (p.sheet && meta.guide ? '<a class="mbtn" href="' + esc(meta.guide.split("#")[0] + "#" + p.sheet) + '">Read it in the guide</a>' : "") +
      (prev ? '<a class="mbtn" href="#path/' + encodeURIComponent(prev.id) + '">‹ ' + esc(prev.title) + "</a>" : "") +
      (next ? '<a class="mbtn" href="#path/' + encodeURIComponent(next.id) + '">' + esc(next.title) + " ›</a>" : "") + "</div>";
    strip.innerHTML = h;
  }

  // ---- the card ------------------------------------------------------------------------
  function renderCard(id) {
    if (!id) { card.hidden = true; card.innerHTML = ""; return; }
    var n = byId[id], h = '<button type="button" class="mclose" data-unfocus aria-label="Close">×</button>';
    h += '<p class="kick"><span class="mpill k-' + n.kind + '">' + esc(M.kinds[n.kind] || n.kind) + '</span><span class="mpill s-' + n.status + '">' + esc(M.statuses[n.status] || n.status) + "</span></p>";
    h += "<h3>" + esc(n.name) + "</h3>" + (n.sub ? '<p class="mc-sub">' + esc(n.sub) + "</p>" : "");
    if (n.in) h += '<p class="mc-in">Part of <a href="#" data-go="' + esc(n.in) + '">' + esc(byId[n.in].name) + "</a></p>";
    if (n.note) h += '<p class="mc-note">' + n.note + "</p>";
    if (n.body) h += '<div class="mc-body">' + n.body + "</div>";
    var at = M.dimensions.filter(function (d) { return n.at[d.id] && n.at[d.id].length; });
    if (at.length) h += '<dl class="mc-at">' + at.map(function (d) {
      return "<div><dt>" + esc(d.label) + "</dt><dd>" + n.at[d.id].map(function (v) { return '<button type="button" class="mchip" data-f="' + esc(d.id) + ":" + esc(v) + '" title="Filter the map">' + esc(label(d.id, v)) + "</button>"; }).join("") + "</dd></div>";
    }).join("") + "</dl>";
    if (n.limits.length) h += '<h4>Limits</h4><ul class="mc-lim">' + n.limits.map(function (l) { return "<li>" + l + "</li>"; }).join("") + "</ul>";
    if ((kids[id] || []).length) h += "<h4>Inside</h4><p>" + kids[id].map(function (k) { return '<a href="#" data-go="' + esc(k) + '">' + esc(byId[k].name) + "</a>"; }).join(", ") + "</p>";
    var rs = relsOf[id];
    if (rs.length) {
      var types = {}, drawn = drawTypes();
      rs.forEach(function (r) { (types[r.type] = types[r.type] || []).push(r); });
      h += "<h4>Relations <small>(tick a type to draw it)</small></h4>";
      Object.keys(types).forEach(function (t) {
        var T = M.relation_types[t];
        h += '<div class="mc-rel"><label><input type="checkbox" data-rt="' + esc(t) + '"' + (drawn.indexOf(t) > -1 ? " checked" : "") + '><span class="mline t-' + T.tone + " y-" + T.style + '"></span>' + esc(T.label) + "</label><ul>" +
          types[t].map(function (r) {
            var out = r.from === id, o = byId[out ? r.to : r.from];
            return "<li>" + (out ? "→ " : "← ") + '<a href="#" data-go="' + esc(o.id) + '">' + esc(o.name) + "</a>" + (r.label ? ' <span class="mc-rl">' + esc(r.label) + "</span>" : "") + (r.note ? '<div class="mc-rn">' + r.note + "</div>" : "") + "</li>";
          }).join("") + "</ul></div>";
      });
    }
    var inPaths = M.paths.filter(function (p) { return p.steps.some(function (s) { return s.node === id; }); });
    if (inPaths.length) h += "<h4>On these paths</h4><p>" + inPaths.map(function (p) { return '<a href="#path/' + encodeURIComponent(p.id) + '">' + esc(p.title) + "</a>"; }).join("<br>") + "</p>";
    var inComps = M.comparisons.filter(function (c) { return c.nodes.indexOf(id) > -1; });
    if (inComps.length) h += "<h4>Compared in</h4><p>" + inComps.map(function (c) { return '<a href="#compare/' + encodeURIComponent(c.id) + '">' + esc(c.title) + "</a>" + (c.verdicts[id] ? ' <span class="mverdict v-' + c.verdicts[id].replace(/ /g, "-") + '">' + esc(c.verdicts[id]) + "</span>" : ""); }).join("<br>") + "</p>";
    if (n.sources.length) h += '<h4>Sources</h4><ul class="mc-src">' + n.sources.map(function (s) { return '<li><a href="' + esc(s.url) + '" target="_blank" rel="noopener">' + esc(s.title || s.url) + "</a>" + (s.date ? " · " + esc(s.date) : "") + "</li>"; }).join("") + "</ul>";
    if (n.links.length) h += '<p class="mc-links">' + n.links.map(function (l) { return '<a class="mbtn" href="' + esc(l.href) + '">' + esc(l.label) + "</a>"; }).join(" ") + "</p>";
    card.innerHTML = h; card.hidden = false;
  }

  // ---- wires: path steps and the selected box's relations --------------------------------
  var TONE = { today: "accent", later: "later", build: "stop" };
  function wires(path, cur, focus) {
    var wrap = $(".mgrid-wrap", stage), svg = $(".mwires", stage);
    if (!wrap || !svg) return;
    var list = [];
    if (path) {
      // a today or to-build step is drawn from the nearest step that runs today; a later step from the one before it
      var idx = {}; path.steps.forEach(function (s, i) { idx[s.id] = i; });
      path.steps.forEach(function (s, i) {
        if (s.from === false || (i === 0 && s.from == null)) return;
        var pi = s.from != null ? idx[s.from] : -1;
        if (s.from == null) {
          if (s.mark !== "later") for (var j = i - 1; j >= 0; j--) if (path.steps[j].mark === "today") { pi = j; break; }
          if (pi < 0) pi = i - 1;
        }
        var a = path.steps[pi].node, b = s.node;
        if (a !== b) list.push({ a: a, b: b, tone: TONE[s.mark], style: s.mark === "today" ? "solid" : "dashed", path: true, on: !cur || cur === i + 1 || cur === pi + 1 });
      });
      path.also.forEach(function (id) {
        var best = null;
        relsOf[id].forEach(function (r) {
          var o = r.from === id ? r.to : r.from, k = -1;
          path.steps.forEach(function (s, i) { if (k < 0 && s.node === o) k = i; });
          if (k > -1 && (!best || (path.steps[k].mark === "today" && path.steps[best.k].mark !== "today"))) best = { k: k, r: r };
        });
        if (best) list.push({ a: best.r.from, b: best.r.to, tone: "muted", style: "dotted", on: true });
      });
    }
    if (focus) {
      var drawn = drawTypes();
      relsOf[focus].forEach(function (r) {
        if (drawn.indexOf(r.type) < 0) return;
        var T = M.relation_types[r.type];
        list.push({ a: r.from, b: r.to, tone: T.tone, style: T.style, label: r.label || T.label, on: true });
      });
      var ch = closure(focus);
      Object.keys(ch).forEach(function (x) {
        var r = ch[x], T = M.relation_types[r.type];
        if (r.from !== focus) list.push({ a: r.from, b: r.to, tone: T.tone, style: T.style, label: r.label || T.label, on: true });
      });
    }
    var box = wrap.getBoundingClientRect();
    svg.setAttribute("width", wrap.scrollWidth); svg.setAttribute("height", wrap.scrollHeight);
    svg.setAttribute("viewBox", "0 0 " + wrap.scrollWidth + " " + wrap.scrollHeight);
    var defs = "<defs>" + ["muted", "accent", "link", "agent", "stop", "later", "good"].map(function (t) {
      return '<marker id="mk-' + t + '" markerWidth="9" markerHeight="7" refX="8" refY="3.5" orient="auto"><polygon points="0 0, 9 3.5, 0 7" class="t-' + t + '"/></marker>';
    }).join("") + "</defs>";
    function rects(id) {
      return $$('[data-id="' + id.replace(/"/g, '\\"') + '"]', wrap).map(function (el) {
        var r = el.getBoundingClientRect();
        return { l: r.left - box.left + wrap.scrollLeft, t: r.top - box.top + wrap.scrollTop, w: r.width, h: r.height };
      }).filter(function (r) { return r.w > 0; });
    }
    var out = [], labels = [], few = list.filter(function (w) { return w.label; }).length <= 14;
    list.forEach(function (w) {
      var A = rects(w.a), B = rects(w.b), best = null;
      A.forEach(function (a) { B.forEach(function (b) {
        var d = Math.abs(a.l + a.w / 2 - b.l - b.w / 2) + Math.abs(a.t + a.h / 2 - b.t - b.h / 2);
        if (!best || d < best.d) best = { a: a, b: b, d: d };
      }); });
      if (!best) return;
      var a = best.a, b = best.b, p;
      if (b.l >= a.l + a.w - 2) p = [a.l + a.w, a.t + a.h / 2, b.l, b.t + b.h / 2, "h"];
      else if (b.l + b.w <= a.l + 2) p = [a.l, a.t + a.h / 2, b.l + b.w, b.t + b.h / 2, "h"];
      else if (b.t >= a.t + a.h) p = [a.l + a.w / 2, a.t + a.h, b.l + b.w / 2, b.t, "v"];
      else p = [a.l + a.w / 2, a.t, b.l + b.w / 2, b.t + b.h, "v"];
      var x1 = p[0], y1 = p[1], x2 = p[2], y2 = p[3], c1x, c1y, c2x, c2y;
      if (p[4] === "h") { var dx = Math.max(28, Math.abs(x2 - x1) / 2) * (x2 > x1 ? 1 : -1); c1x = x1 + dx; c1y = y1; c2x = x2 - dx; c2y = y2; }
      else { var dy = Math.max(24, Math.abs(y2 - y1) / 2) * (y2 > y1 ? 1 : -1); c1x = x1; c1y = y1 + dy; c2x = x2; c2y = y2 - dy; }
      out.push('<path class="mw t-' + w.tone + " y-" + w.style + (w.path ? " is-path" : "") + (w.on ? "" : " is-off") + '" d="M' + x1 + "," + y1 + " C" + c1x + "," + c1y + " " + c2x + "," + c2y + " " + x2 + "," + y2 + '" marker-end="url(#mk-' + w.tone + ')"/>');
      if (w.label && few) labels.push([(x1 + 3 * c1x + 3 * c2x + x2) / 8, (y1 + 3 * c1y + 3 * c2y + y2) / 8, w.label, w.tone]);
    });
    svg.innerHTML = defs + out.join("") + labels.map(function (l) { return '<g class="mwl t-' + l[3] + '"><rect/><text x="' + l[0] + '" y="' + (l[1] + 4) + '" text-anchor="middle">' + esc(l[2]) + "</text></g>"; }).join("");
    $$(".mwl", svg).forEach(function (g) {
      var t = g.querySelector("text"), bb = t.getBBox(), r = g.querySelector("rect");
      r.setAttribute("x", bb.x - 5); r.setAttribute("y", bb.y - 2); r.setAttribute("width", bb.width + 10); r.setAttribute("height", bb.height + 4); r.setAttribute("rx", 3);
    });
  }
  var redraw = function () { if (R.view === "map" || R.view === "path") wires(R.view === "path" ? paths[R.arg] : null, +R.q.step || 0, R.q.n && byId[R.q.n] ? R.q.n : null); };
  if ("ResizeObserver" in window) new ResizeObserver(function () { requestAnimationFrame(redraw); }).observe(stage);
  if (D.fonts && D.fonts.ready) D.fonts.ready.then(redraw);
  window.addEventListener("beforeprint", redraw);

  // ---- paths index -------------------------------------------------------------------
  function renderPaths() {
    strip.innerHTML = "";
    var groups = {}, order = [];
    M.paths.forEach(function (p) { var g = p.group || ""; if (!groups[g]) { groups[g] = []; order.push(g); } groups[g].push(p); });
    stage.innerHTML = '<div class="mpage">' + order.map(function (g) {
      return (g ? "<h2>" + esc(g) + "</h2>" : "") + '<div class="mcards">' + groups[g].map(function (p) {
        var m = { today: 0, later: 0, build: 0 }; p.steps.forEach(function (s) { m[s.mark]++; });
        return '<a class="mpcard" href="#path/' + encodeURIComponent(p.id) + '"><h3>' + esc(p.title) + "</h3>" + (p.lede ? '<div class="lede">' + p.lede + "</div>" : "") +
          '<p class="mp-steps">' + p.steps.map(function (s, i) { return '<i class="mstep m-' + s.mark + '">' + (i + 1) + "</i>"; }).join("") + "</p>" +
          '<p class="mp-count">' + [m.today ? m.today + " today" : "", m.later ? m.later + " later" : "", m.build ? m.build + " to build" : ""].filter(Boolean).join(" · ") + (p.status === "proposed" ? " · proposed" : "") + "</p></a>";
      }).join("") + "</div>";
    }).join("") + "</div>";
  }

  // ---- comparisons -----------------------------------------------------------------------
  var CELLS = { y: ["●", "yes"], p: ["◐", "partly"], n: ["○", "no"], "-": ["–", "not relevant"] };
  function renderCompare() {
    strip.innerHTML = "";
    if (!R.arg) {
      stage.innerHTML = '<div class="mpage"><div class="mcards">' + M.comparisons.map(function (c) {
        return '<a class="mpcard" href="#compare/' + encodeURIComponent(c.id) + '"><h3>' + esc(c.title) + "</h3>" + (c.lede ? '<div class="lede">' + c.lede + "</div>" : "") +
          '<p class="mp-count">' + c.nodes.length + " options · " + c.criteria.length + " criteria</p></a>";
      }).join("") + "</div></div>";
      return;
    }
    var c = comps[R.arg];
    var h = '<div class="mpage"><p class="kick">Comparison</p><h2>' + esc(c.title) + "</h2>" + (c.lede ? '<div class="lede">' + c.lede + "</div>" : "");
    h += '<div class="mtable-wrap"><table class="mcmp"><thead><tr><th scope="col">Criterion</th>' + c.nodes.map(function (id) {
      var n = byId[id], v = c.verdicts[id];
      return '<th scope="col"' + (v === "chosen" ? ' class="is-chosen"' : "") + '><a href="' + fmt({ view: "map", arg: "", q: { n: id } }) + '">' + esc(n.name) + "</a>" + (n.sub ? "<small>" + esc(n.sub) + "</small>" : "") + (v ? '<span class="mverdict v-' + v.replace(/ /g, "-") + '">' + esc(v) + "</span>" : "") + "</th>";
    }).join("") + "</tr></thead><tbody>";
    c.criteria.forEach(function (k) {
      h += '<tr><th scope="row">' + esc(k.label) + (k.note ? "<small>" + k.note + "</small>" : "") + "</th>" + c.nodes.map(function (id) {
        var v = (c.values[id] || {})[k.id];
        if (v == null) return '<td class="c-none">?</td>';
        if (CELLS[v]) return '<td class="c-' + (v === "-" ? "na" : v) + (c.verdicts[id] === "chosen" ? " is-chosen" : "") + '"><span aria-hidden="true">' + CELLS[v][0] + '</span> <span class="c-t">' + CELLS[v][1] + "</span></td>";
        return '<td class="c-text' + (c.verdicts[id] === "chosen" ? " is-chosen" : "") + '">' + v + "</td>";
      }).join("") + "</tr>";
    });
    h += "</tbody></table></div>" + (c.note ? '<div class="mnote">' + c.note + "</div>" : "");
    h += '<p><a class="mbtn" href="' + fmt({ view: "map", arg: "", q: { h: c.nodes.join(","), c: c.id } }) + '">Show these on the map</a> <a class="mbtn" href="#compare">All comparisons</a></p></div>';
    stage.innerHTML = h;
  }

  // ---- coverage: boxes × the values of one dimension --------------------------------------
  function renderCoverage() {
    strip.innerHTML = "";
    var ax = axes(), f = filters();
    var d = dims[R.q.d] ? R.q.d : (M.dimensions.filter(function (x) { return x.id !== ax.x && x.id !== ax.y; })[0] || dims[ax.y]).id;
    var g = dims[R.q.g] && R.q.g !== d ? R.q.g : (ax.x !== d ? ax.x : ax.y);
    var Dm = dims[d], G = dims[g];
    var nodes = M.nodes.filter(function (n) { return passes(n, f); });
    var opts = function (sel, not) { return M.dimensions.filter(function (x) { return x.id !== not; }).map(function (x) { return '<option value="' + esc(x.id) + '"' + (x.id === sel ? " selected" : "") + ">" + esc(x.label) + "</option>"; }).join(""); };
    ctl.innerHTML = '<label>Columns <select data-cov="d">' + opts(d) + '</select></label><label>Group rows by <select data-cov="g">' + opts(g, d) + "</select></label>" +
      (Object.keys(f).length ? '<span class="mctl-note">' + nodes.length + " boxes match the map's filters</span>" : "");
    var count = {};
    Dm.values.forEach(function (v) { count[v.id] = 0; });
    nodes.forEach(function (n) { (n.at[d] || []).forEach(function (v) { count[v]++; }); });
    var h = '<div class="mpage"><p class="kick">Coverage</p><h2>' + esc(Dm.label) + " covered by each box</h2>" +
      '<p class="lede">A column with no mark is a gap: nothing on the map covers it.</p><div class="mtable-wrap"><table class="mcov"><thead><tr><th scope="col"></th>' +
      Dm.values.map(function (v) { return '<th scope="col"' + (count[v.id] ? "" : ' class="is-gap"') + '><span>' + esc(v.label) + "</span></th>"; }).join("") + "</tr></thead><tbody>";
    var groups = G.values.map(function (v) { return v.id; }).concat([NONE]);
    groups.forEach(function (gv) {
      var rows = nodes.filter(function (n) { var a = n.at[g] && n.at[g].length ? n.at[g] : [NONE]; return a[0] === gv; });
      if (!rows.length) return;
      h += '<tr class="mcov-g"><th colspan="' + (Dm.values.length + 1) + '">' + esc(label(g, gv)) + "</th></tr>";
      rows.forEach(function (n) {
        h += '<tr><th scope="row"><a class="k-' + n.kind + " s-" + n.status + '" href="' + fmt({ view: "map", arg: "", q: { n: n.id } }) + '">' + esc(n.name) + "</a></th>" +
          Dm.values.map(function (v) { var on = (n.at[d] || []).indexOf(v.id) > -1; return "<td" + (on ? ' class="on"' : "") + ">" + (on ? '<span aria-label="yes">●</span>' : "") + "</td>"; }).join("") + "</tr>";
      });
    });
    h += '</tbody><tfoot><tr><th scope="row">Boxes</th>' + Dm.values.map(function (v) { return "<td" + (count[v.id] ? "" : ' class="is-gap"') + ">" + (count[v.id] || "gap") + "</td>"; }).join("") + "</tr></tfoot></table></div></div>";
    stage.innerHTML = h;
  }

  // ---- links: who talks to whom ----------------------------------------------------------
  function renderLinks() {
    strip.innerHTML = "";
    var f = filters();
    var ok = {}; M.nodes.forEach(function (n) { if (passes(n, f)) ok[n.id] = 1; });
    var rels = M.relations.filter(function (r) { return ok[r.from] && ok[r.to]; });
    var involved = {}; rels.forEach(function (r) { involved[r.from] = involved[r.to] = 1; });
    var ax = axes(), X = dims[ax.x];
    var list = M.nodes.filter(function (n) { return involved[n.id]; });
    list.sort(function (a, b) { var pa = X.pos[(a.at[ax.x] || [])[0]], pb = X.pos[(b.at[ax.x] || [])[0]]; return (pa == null ? 1e3 : pa) - (pb == null ? 1e3 : pb); });
    ctl.innerHTML = '<span class="mctl-note">' + list.length + " boxes, " + rels.length + " relations" + (Object.keys(f).length ? " (the map's filters apply)" : "") + ". Rows act on columns; ordered by " + esc(X.label) + ".</span>";
    if (list.length > 90) { stage.innerHTML = '<div class="mpage"><p class="mempty">' + list.length + " boxes is too many for a readable matrix. Filter the map first (Map → Filter), then come back.</p></div>"; return; }
    var cell = {};
    rels.forEach(function (r) { var k = r.from + "|" + r.to; (cell[k] = cell[k] || []).push(r); });
    var h = '<div class="mpage"><p class="kick">Links</p><h2>Who acts on whom</h2><div class="mtable-wrap mlinks-wrap"><table class="mlinks"><thead><tr><th></th>' +
      list.map(function (n) { return '<th scope="col"><span>' + esc(n.name) + "</span></th>"; }).join("") + "</tr></thead><tbody>";
    list.forEach(function (a) {
      h += '<tr><th scope="row"><a href="' + fmt({ view: "map", arg: "", q: { n: a.id } }) + '">' + esc(a.name) + "</a></th>" + list.map(function (b) {
        var rs = cell[a.id + "|" + b.id];
        if (!rs) return a.id === b.id ? '<td class="self"></td>' : "<td></td>";
        var t = rs.map(function (r) { return a.name + " " + M.relation_types[r.type].label + " " + b.name + (r.label ? " (" + r.label + ")" : ""); }).join("\n");
        return '<td title="' + esc(t) + '"><a href="' + fmt({ view: "map", arg: "", q: { n: a.id, rt: rs.map(function (r) { return r.type; }).join(",") } }) + '">' +
          rs.map(function (r) { return '<i class="mline t-' + M.relation_types[r.type].tone + " y-" + M.relation_types[r.type].style + '"></i>'; }).join("") + "</a></td>";
      }).join("") + "</tr>";
    });
    stage.innerHTML = h + "</tbody></table></div></div>";
  }

  // ---- legend --------------------------------------------------------------------------
  function renderLegend(v) {
    var kinds = {}, sts = {}, types = {};
    M.nodes.forEach(function (n) { kinds[n.kind] = 1; sts[n.status] = 1; });
    M.relations.forEach(function (r) { types[r.type] = 1; });
    var h = '<div class="mleg"><span class="mleg-h">Boxes</span>' + Object.keys(kinds).map(function (k) { return '<span><i class="mswatch k-' + k + '"></i>' + esc(M.kinds[k] || k) + "</span>"; }).join("") + "</div>";
    h += '<div class="mleg"><span class="mleg-h">Status</span>' + Object.keys(sts).map(function (s) { return '<span><i class="mswatch k-platform s-' + s + '"></i>' + esc(M.statuses[s] || s) + "</span>"; }).join("") + "</div>";
    if (M.paths.length) h += '<div class="mleg"><span class="mleg-h">Paths</span>' + Object.keys(M.marks).map(function (m) { return '<span><i class="mstep m-' + m + '">1</i>' + esc(M.marks[m]) + "</span>"; }).join("") + "</div>";
    if (Object.keys(types).length) h += '<div class="mleg"><span class="mleg-h">Relations</span>' + Object.keys(types).map(function (t) { var T = M.relation_types[t]; return '<span><i class="mline t-' + T.tone + " y-" + T.style + '"></i>' + esc(T.label) + "</span>"; }).join("") + "</div>";
    if (meta.about) h += '<div class="mabout">' + meta.about + "</div>";
    $("#m-legend").innerHTML = h;
  }

  // ---- events --------------------------------------------------------------------------
  function focusNode(id) {
    if (R.view !== "map" && R.view !== "path") { open("map", "", Object.assign(keepAxes(), { n: id })); return; }
    set({ n: R.q.n === id ? "" : id, rt: "" });
  }
  D.addEventListener("click", function (e) {
    var t = e.target;
    var go = t.closest("[data-go]");
    if (go) { e.preventDefault(); focusNode(go.getAttribute("data-go")); return; }
    var nd = t.closest(".mnode");
    if (nd && stage.contains(nd)) { e.stopPropagation(); focusNode(nd.getAttribute("data-id")); return; }
    if (t.closest("[data-unfocus]")) { set({ n: "", h: "", rt: "", c: "" }); return; }
    var fb = t.closest("[data-f]");
    if (fb) {
      var kv = fb.getAttribute("data-f"), i = kv.indexOf(":"), k = kv.slice(0, i), v = kv.slice(i + 1), f = filters();
      f[k] = f[k] || [];
      var at = f[k].indexOf(v);
      if (at > -1 && !card.contains(fb)) f[k].splice(at, 1); else if (at < 0) f[k].push(v);
      if (!f[k].length) delete f[k];
      if (card.contains(fb)) { R.view = "map"; R.arg = ""; R.q.n = ""; }
      setFilters(f); return;
    }
    if (t.closest("[data-fclear]")) { set({ f: "" }); return; }
    if (t.closest("[data-swap]")) { var ax = axes(); set({ x: ax.y, y: ax.x }); return; }
    var st = t.closest("[data-step]");
    if (st) { var k2 = +st.getAttribute("data-step"); set({ step: +R.q.step === k2 ? "" : k2 }, true); return; }
    if (stage.contains(t) && t.closest(".mcell, .mgrid") && R.q.n) set({ n: "", rt: "" });
  });
  D.addEventListener("change", function (e) {
    var t = e.target;
    if (t.matches("[data-axis]")) { var ch = {}; ch[t.getAttribute("data-axis")] = t.value; set(ch); }
    if (t.matches("[data-all]")) set({ all: t.checked ? "1" : "" }, true);
    if (t.matches("[data-cov]")) { var c2 = {}; c2[t.getAttribute("data-cov")] = t.value; set(c2, true); }
    if (t.matches("[data-rt]")) {
      var on = drawTypes(), ty = t.getAttribute("data-rt");
      on = t.checked ? on.concat([ty]) : on.filter(function (x) { return x !== ty; });
      set({ rt: on.join(",") || "," }, true);
    }
  });
  D.addEventListener("keydown", function (e) {
    var typing = /INPUT|SELECT|TEXTAREA/.test((e.target.tagName || ""));
    if (e.key === "/" && !typing) { Q.focus(); e.preventDefault(); return; }
    if (typing) return;
    var nd = e.target.closest && e.target.closest(".mnode");
    if (nd && (e.key === "Enter" || e.key === " ")) { e.preventDefault(); focusNode(nd.getAttribute("data-id")); return; }
    if (e.key === "Escape" && (R.q.n || R.q.h)) { set({ n: "", h: "", rt: "" }); return; }
    if (R.view === "path" && (e.key === "ArrowRight" || e.key === "ArrowLeft")) {
      var p = paths[R.arg], k = (+R.q.step || 0) + (e.key === "ArrowRight" ? 1 : -1);
      set({ step: Math.max(0, Math.min(p.steps.length, k)) || "" }, true); e.preventDefault();
    }
  });

  if (!location.hash) history.replaceState(null, "", "#map");
  R = parse(location.hash);
  render();
})();

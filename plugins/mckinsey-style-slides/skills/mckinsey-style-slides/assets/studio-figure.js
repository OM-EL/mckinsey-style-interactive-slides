/* studio-figure.js: interactive figures for Company X decks, maps and standalone figure pages.
 * Plain JavaScript, no dependencies. It reads data-* attributes only: without
 * JavaScript, and in print, every figure shows complete.
 *
 *   [data-walk="intro"] + ol.walk-steps > li + [data-at="1 3"]
 *       click-through: step k highlights the elements whose data-at contains k.
 *       data-walk-mode="build" also hides what belongs to later steps.
 *   [data-ifig] + <script type="application/json" class="ifig-spec">
 *       {"views":[{id,label,hint,on}], "layers":[{id,label,on}],
 *        "detail":[{level,label,on}], "focus":true, "note":"…"}
 *     [data-view="a b"]    shown only in these views
 *     [data-layer="x"]     shown while layer x is on
 *     [data-detail="2"]    shown from detail level 2 up
 *     [data-id] + [data-from="a"][data-to="b c"]
 *                          click (or Enter on) a box: it, its neighbours and their
 *                          links stay; the rest fades. data-note is said under it.
 *   [data-variant][data-below="560"]
 *       the narrow drawing replaces the wide one while the figure is narrower.
 *   [data-zoom]   an Enlarge button: the figure opens full width in an overlay (Esc closes).
 *   [data-compare] > [data-side][data-label][data-caption]
 *       before/after that keeps both sides on screen: the chosen side is full, the other dims.
 *   [data-pick] > [data-pick-item="id"] + [data-pick-for="id"] (hidden) + [data-pick-panel]
 *       hover, focus or click an item: its detail fills the panel (a screen preview, a profile,
 *       a step's drawer). data-pick="click" ignores hover; data-pick-default="id" is shown first.
 * A standalone page (html[data-ifig-page]) keeps the state of its first figure in
 * the URL hash: #v=<view>&l=<layer,layer>&d=<level>&f=<id>&s=<step>.
 */
(function () {
  var D = document;
  function $$(s, el) { return Array.prototype.slice.call((el || D).querySelectorAll(s)); }
  function words(v) { return (v || "").trim().split(/\s+/).filter(Boolean); }
  function has(list, w) { return (" " + list + " ").indexOf(" " + w + " ") > -1; }
  function esc(s) { return String(s).replace(/[&<>"]/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]; }); }
  var page = D.documentElement.hasAttribute("data-ifig-page");
  var hashState = {};
  if (page) location.hash.replace(/^#/, "").split("&").forEach(function (kv) {
    var p = kv.split("="); if (p[0]) hashState[p[0]] = decodeURIComponent(p[1] || "");
  });
  var first = true;

  function button(cls, html, label) {
    var b = D.createElement("button"); b.type = "button"; b.className = cls; b.innerHTML = html;
    if (label) b.setAttribute("aria-label", label);
    return b;
  }

  // ---- click-through ---------------------------------------------------------
  function walk(w, onChange) {
    var texts = $$(".walk-steps > li", w), n = texts.length, k = 0;
    if (!n) return null;
    var build = w.getAttribute("data-walk-mode") === "build";
    var ctrl = D.createElement("div"); ctrl.className = "walk-ctrl";
    ctrl.innerHTML = '<button type="button" data-walk-go="-1" aria-label="Previous step">&#8249;</button><button type="button" data-walk-go="1" aria-label="Next step">&#8250;</button><p class="walk-text" aria-live="polite"></p>';
    w.appendChild(ctrl);
    function paint() {
      w.toggleAttribute("data-walking", k > 0);
      $$("[data-at]", w).forEach(function (el) {
        var at = el.getAttribute("data-at");
        el.classList.toggle("on", k > 0 && has(at, String(k)));
        if (build) el.toggleAttribute("data-later", k > 0 && Math.min.apply(null, words(at).map(Number)) > k);
      });
      ctrl.querySelector(".walk-text").innerHTML = k ? "<b>" + k + " / " + n + "</b>" + texts[k - 1].innerHTML
        : "<b>" + n + " steps</b>" + (w.getAttribute("data-walk") || "Use the arrows to walk through the figure.");
      if (onChange) onChange(k);
    }
    ctrl.addEventListener("click", function (e) {
      var b = e.target.closest("[data-walk-go]"); if (!b) return;
      k = Math.max(0, Math.min(n, k + (+b.getAttribute("data-walk-go")))); paint();
    });
    paint();
    return { set: function (v) { k = Math.max(0, Math.min(n, v | 0)); paint(); }, get: function () { return k; } };
  }

  // ---- views, layers, detail, focus -----------------------------------------------
  function ifig(fig, mine) {
    var spec = {}, tag = fig.querySelector("script.ifig-spec");
    if (tag) { try { spec = JSON.parse(tag.textContent); } catch (e) { console.warn("ifig-spec is not valid JSON", fig, e); } }
    var views = spec.views || [], layers = spec.layers || [], detail = spec.detail || [];
    function pick(list, key) { var on = list.filter(function (x) { return x.on; })[0] || list[0]; return on ? on[key] : null; }
    var st = { view: pick(views, "id"), detail: pick(detail, "level"), layers: {}, focus: null };
    layers.forEach(function (l) { st.layers[l.id] = l.on !== false; });
    if (mine) {
      if (hashState.v && views.some(function (v) { return v.id === hashState.v; })) st.view = hashState.v;
      if (hashState.d) st.detail = +hashState.d;
      if ("l" in hashState) layers.forEach(function (l) { st.layers[l.id] = has(hashState.l.replace(/,/g, " "), l.id); });
      if (hashState.f) st.focus = hashState.f;
    }
    var bar = D.createElement("div"); bar.className = "ifig-bar";
    function group(label, cls) {
      var g = D.createElement("div"); g.className = "ifig-group";
      g.innerHTML = "<span>" + esc(label) + "</span>";
      var inner = D.createElement("div"); inner.className = cls; inner.setAttribute("role", "group"); inner.setAttribute("aria-label", label);
      g.appendChild(inner); bar.appendChild(g); return inner;
    }
    var paints = [];
    if (views.length > 1) {
      var gv = group(spec.views_label || "View", "ifig-seg");
      views.forEach(function (v) {
        var b = button("", esc(v.label)); gv.appendChild(b);
        b.addEventListener("click", function () { st.view = v.id; paint(); });
        paints.push(function () { b.setAttribute("aria-pressed", st.view === v.id ? "true" : "false"); });
      });
    }
    if (detail.length > 1) {
      var gd = group(spec.detail_label || "Detail", "ifig-seg");
      detail.forEach(function (d) {
        var b = button("", esc(d.label)); gd.appendChild(b);
        b.addEventListener("click", function () { st.detail = d.level; paint(); });
        paints.push(function () { b.setAttribute("aria-pressed", st.detail === d.level ? "true" : "false"); });
      });
    }
    if (layers.length) {
      var gl = group(spec.layers_label || "Show", "ifig-chips");
      layers.forEach(function (l) {
        var b = button("ifig-chip", esc(l.label)); gl.appendChild(b);
        b.addEventListener("click", function () { st.layers[l.id] = !st.layers[l.id]; paint(); });
        paints.push(function () { b.setAttribute("aria-pressed", st.layers[l.id] ? "true" : "false"); });
      });
    }
    var nodes = $$("[data-id]", fig), edges = $$("[data-from][data-to]", fig);
    var focusable = spec.focus !== false && nodes.length > 0;
    var clear = button("ifig-clear", "Show all", "Clear the focus"); clear.hidden = true;
    clear.addEventListener("click", function () { st.focus = null; paint(); });
    bar.appendChild(clear);
    var note = D.createElement("p"); note.className = "ifig-note"; note.setAttribute("aria-live", "polite");
    var anchor = fig.querySelector(".dd-scroll, [data-variant], svg, .ifig-body") || fig.firstChild;
    if (bar.children.length > 1 || focusable) {
      if (anchor && anchor.parentNode) anchor.parentNode.insertBefore(bar, anchor); else fig.insertBefore(bar, fig.firstChild);
    }
    if (focusable) {
      var after = fig.querySelector("figcaption");
      fig.insertBefore(note, after || null);
      nodes.forEach(function (n) {
        n.setAttribute("tabindex", "0"); n.setAttribute("role", "button");
        if (!n.getAttribute("aria-label")) {
          var t = $$("text", n).map(function (x) { return x.textContent; }).filter(function (x) { return !/^\d+$/.test(x); });
          n.setAttribute("aria-label", (t.length ? t.join(", ") : n.textContent || n.getAttribute("data-id")).replace(/\s+/g, " ").trim());
        }
      });
      fig.addEventListener("click", function (e) {
        var n = e.target.closest("[data-id]");
        if (!n || !fig.contains(n)) { if (e.target.closest("svg, .ifig-body")) { st.focus = null; paint(); } return; }
        st.focus = st.focus === n.getAttribute("data-id") ? null : n.getAttribute("data-id"); paint();
      });
      fig.addEventListener("keydown", function (e) {
        var n = e.target.closest && e.target.closest("[data-id]");
        if (e.key === "Escape" && st.focus) { st.focus = null; paint(); e.stopPropagation(); return; }
        if (!n || (e.key !== "Enter" && e.key !== " ")) return;
        st.focus = st.focus === n.getAttribute("data-id") ? null : n.getAttribute("data-id"); paint(); e.preventDefault();
      });
    }
    function visible(el) {
      var v = el.getAttribute("data-view"), l = el.getAttribute("data-layer"), d = el.getAttribute("data-detail");
      if (v && st.view && !has(v, st.view)) return false;
      if (l && words(l).some(function (x) { return x in st.layers && !st.layers[x]; })) return false;
      if (d && st.detail != null && +d > st.detail) return false;
      return true;
    }
    function paint() {
      $$("[data-view],[data-layer],[data-detail]", fig).forEach(function (el) {
        var off = !visible(el); el.toggleAttribute("data-off", off);
        if (off) el.setAttribute("aria-hidden", "true"); else el.removeAttribute("aria-hidden");
      });
      var near = {}, f = st.focus;
      if (f && !nodes.some(function (n) { return n.getAttribute("data-id") === f && !n.closest("[data-off],[hidden]"); })) f = st.focus = null;
      edges.forEach(function (e) {
        var on = !!f && !e.closest("[data-off],[hidden]") && (has(e.getAttribute("data-from"), f) || has(e.getAttribute("data-to"), f));
        e.classList.toggle("is-near", on);
        if (on) words(e.getAttribute("data-from") + " " + e.getAttribute("data-to")).forEach(function (x) { near[x] = 1; });
      });
      var focusEl = null;
      nodes.forEach(function (n) {
        var id = n.getAttribute("data-id");
        n.classList.toggle("is-focus", id === f); n.classList.toggle("is-near", !!f && id !== f && !!near[id]);
        n.setAttribute("aria-pressed", id === f ? "true" : "false");
        if (id === f && !focusEl) focusEl = n;
      });
      fig.toggleAttribute("data-focusing", !!f);
      clear.hidden = !f;
      paints.forEach(function (p) { p(); });
      var viewHint = (views.filter(function (v) { return v.id === st.view; })[0] || {}).hint;
      if (focusEl) {
        var k = Object.keys(near).filter(function (x) { return x !== f; }).length;
        note.innerHTML = "<b>" + esc(focusEl.getAttribute("aria-label")) + "</b>" +
          (focusEl.getAttribute("data-note") ? " " + esc(focusEl.getAttribute("data-note")) : "") +
          ' <span class="ifig-count">' + k + (k === 1 ? " link" : " links") + "</span>";
      } else note.innerHTML = viewHint ? esc(viewHint) : esc(spec.note || "Select a box to see what it connects to.");
      if (mine) save();
    }
    function save() {
      var parts = [];
      if (views.length > 1 && st.view) parts.push("v=" + st.view);
      if (layers.length) parts.push("l=" + layers.filter(function (l) { return st.layers[l.id]; }).map(function (l) { return l.id; }).join(","));
      if (detail.length > 1 && st.detail != null) parts.push("d=" + st.detail);
      if (st.focus) parts.push("f=" + encodeURIComponent(st.focus));
      if (fig._walk && fig._walk.get()) parts.push("s=" + fig._walk.get());
      try { history.replaceState(null, "", parts.length ? "#" + parts.join("&") : location.pathname + location.search); } catch (e) {}
    }
    var saved = null;
    window.addEventListener("beforeprint", function () {
      saved = JSON.stringify(st); layers.forEach(function (l) { st.layers[l.id] = true; });
      if (detail.length) st.detail = Math.max.apply(null, detail.map(function (d) { return d.level; }));
      st.focus = null; paint();
    });
    window.addEventListener("afterprint", function () { if (saved) { st = JSON.parse(saved); saved = null; paint(); } });
    fig.addEventListener("ifig:variant", paint);
    paint();
    return { save: save };
  }

  // ---- wide and narrow drawings ---------------------------------------------------
  function variants(fig) {
    var vs = $$("[data-variant]", fig).filter(function (v) { return v.parentNode === fig || v.parentNode.parentNode === fig; });
    if (vs.length < 2) return;
    var narrow = vs.filter(function (v) { return v.hasAttribute("data-below"); })[0], wide = vs.filter(function (v) { return v !== narrow; })[0];
    if (!narrow || !wide) return;
    var below = +narrow.getAttribute("data-below") || 600, printing = false;
    function fit() {
      var small = !printing && fig.clientWidth > 0 && fig.clientWidth < below;
      narrow.hidden = !small; wide.hidden = small;
      if (fig.getAttribute("data-variant-on") !== (small ? "narrow" : "wide")) {
        fig.setAttribute("data-variant-on", small ? "narrow" : "wide");
        fig.dispatchEvent(new CustomEvent("ifig:variant"));
      }
    }
    if ("ResizeObserver" in window) new ResizeObserver(fit).observe(fig); else window.addEventListener("resize", fit);
    window.addEventListener("beforeprint", function () { printing = true; fit(); });
    window.addEventListener("afterprint", function () { printing = false; fit(); });
    D.addEventListener("hd:sheet", fit);
    fit();
  }

  // ---- click to enlarge ---------------------------------------------------------------
  var overlay = null;
  function closeZoom() { if (overlay) { overlay.remove(); overlay = null; D.documentElement.classList.remove("ifig-zoomed"); } }
  function zoom(fig) {
    var b = button("ifig-zoom", "&#10530;", "Enlarge the figure"); b.title = "Enlarge";
    fig.insertBefore(b, fig.firstChild);
    b.addEventListener("click", function () {
      var svg = $$("svg", fig).filter(function (x) { return !x.closest("[hidden]") && !x.closest(".ifig-bar") && x.getBoundingClientRect().width > 40; })[0];
      if (!svg) return;
      var c = svg.cloneNode(true), id = svg.id;
      if (id) { c.id = id + "-zoom"; $$("style", c).forEach(function (st) { st.textContent = st.textContent.split("#" + id + " ").join("#" + c.id + " "); }); }
      $$("[id]", c).forEach(function (el) { if (el !== c) el.removeAttribute("id"); });
      var t = svg.querySelector("title");
      c.removeAttribute("aria-labelledby"); c.setAttribute("aria-label", t ? t.textContent : "Figure");
      c.removeAttribute("style"); c.classList.add("ifig-zoomed-svg");
      overlay = D.createElement("div"); overlay.className = "ifig-overlay"; overlay.setAttribute("role", "dialog"); overlay.setAttribute("aria-modal", "true");
      var inner = D.createElement("div"); inner.className = "ifig-overlay-in";
      var close = button("ifig-close", "&times;", "Close"); inner.appendChild(close); inner.appendChild(c);
      var cap = fig.querySelector("figcaption"); if (cap) inner.appendChild(cap.cloneNode(true));
      overlay.appendChild(inner); D.body.appendChild(overlay); D.documentElement.classList.add("ifig-zoomed");
      overlay.addEventListener("click", function (e) { if (e.target === overlay || e.target.closest(".ifig-close")) closeZoom(); });
      close.focus();
    });
  }
  D.addEventListener("keydown", function (e) { if (e.key === "Escape" && overlay) { closeZoom(); e.stopPropagation(); } }, true);

  // ---- before/after, both kept on screen ---------------------------------------------
  function compare(box) {
    var sides = $$("[data-side]", box), cap = box.querySelector("[data-compare-caption]");
    if (sides.length < 2) return;
    var bar = D.createElement("div"); bar.className = "ifig-seg cmp-switch"; bar.setAttribute("role", "group"); bar.setAttribute("aria-label", "Compare");
    var btns = sides.map(function (sd) {
      var b = button("", esc(sd.getAttribute("data-label") || sd.getAttribute("data-side"))); bar.appendChild(b);
      b.addEventListener("click", function () { pick(sd); });
      return b;
    });
    box.insertBefore(bar, box.firstChild);
    function pick(sd) {
      sides.forEach(function (x, i) { var on = x === sd; x.classList.toggle("hi", on); x.classList.toggle("dim", !on); btns[i].setAttribute("aria-pressed", on ? "true" : "false"); });
      if (cap) cap.innerHTML = sd.getAttribute("data-caption") || "";
    }
    var first = sides.filter(function (x) { return x.getAttribute("data-side") === box.getAttribute("data-compare"); })[0] || sides[0];
    pick(first);
  }

  // ---- detail on hover, focus or click ------------------------------------------------
  function picker(box) {
    var panel = box.querySelector("[data-pick-panel]"); if (!panel) return;
    var items = $$("[data-pick-item]", box), hover = box.getAttribute("data-pick") !== "click";
    var placeholder = panel.innerHTML, pinned = box.getAttribute("data-pick-default") || null;
    function detail(id) { var d = box.querySelector('[data-pick-for="' + id + '"]'); return d ? d.innerHTML : ""; }
    function show(id) {
      panel.innerHTML = id ? detail(id) : placeholder;
      items.forEach(function (it) {
        var me = it.getAttribute("data-pick-item");
        it.classList.toggle("is-picked", me === pinned); it.classList.toggle("is-peek", !!id && me === id && me !== pinned);
        it.setAttribute("aria-pressed", me === pinned ? "true" : "false");
      });
      box.toggleAttribute("data-picking", !!id);
    }
    items.forEach(function (it) {
      var id = it.getAttribute("data-pick-item");
      it.setAttribute("tabindex", "0"); it.setAttribute("role", "button");
      if (hover) {
        it.addEventListener("mouseenter", function () { show(id); });
        it.addEventListener("mouseleave", function () { show(pinned); });
      }
      it.addEventListener("focus", function () { show(id); });
      it.addEventListener("blur", function () { show(pinned); });
      it.addEventListener("click", function () { pinned = pinned === id ? null : id; show(pinned || id); });
      it.addEventListener("keydown", function (e) { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); pinned = pinned === id ? null : id; show(pinned || id); } });
    });
    show(pinned);
  }

  $$("[data-zoom]").forEach(zoom);
  $$("[data-compare]").forEach(compare);
  $$("[data-pick]").forEach(picker);
  $$("[data-variant]").map(function (v) { return v.closest("figure, [data-ifig], [data-walk]") || v.parentNode; })
    .filter(function (f, i, a) { return a.indexOf(f) === i; }).forEach(variants);
  $$("[data-walk], [data-ifig]").forEach(function (fig) {
    var mine = page && first; first = false;
    var api = fig.hasAttribute("data-ifig") ? ifig(fig, mine) : null;
    if (fig.hasAttribute("data-walk")) {
      fig._walk = walk(fig, api && mine ? function () { api.save(); } : null);
      if (mine && hashState.s && fig._walk) fig._walk.set(+hashState.s);
    }
  });
})();

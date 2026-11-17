/* studio-deck.js: runtime for Company X decks (values + copy, hints, ticks,
 * one-sheet-at-a-time flow, gates, wait clocks, keyboard, print).
 * Reverse-engineered from the reference guide; storage keys are prefixed "hg.". */
(function() {
  var D = document, root = D.documentElement;
  var $$ = function(s, el) {
    return Array.prototype.slice.call((el || D).querySelectorAll(s));
  };
  var mem = {};
  var store = { get: function(k) {
    try {
      return JSON.parse(localStorage.getItem("hg." + k)) || {};
    } catch (e) {
      return mem[k] || {};
    }
  }, set: function(k, v) {
    mem[k] = v;
    try {
      localStorage.setItem("hg." + k, JSON.stringify(v));
    } catch (e) {}
  } };
  var COPY = JSON.parse((D.getElementById("hg-copy") || { textContent: "{}" }).textContent);
  var VARS = JSON.parse((D.getElementById("hg-vars") || { textContent: "{}" }).textContent);
  var values = store.get("values");
  // validation per value: "rule" (a regular expression) and "why" (the message) come from hg-vars
  var RULE = {}, WHY = {};
  Object.keys(VARS).forEach(function(k) {
    if (VARS[k].rule) { try { RULE[k] = new RegExp(VARS[k].rule); } catch (e) {} }
    if (VARS[k].why) WHY[k] = VARS[k].why;
  });
  function clean(k, v) {
    v = String(v || "").trim();
    if (VARS[k] && VARS[k].strip) v = v.replace(new RegExp(VARS[k].strip, "g"), "");
    return v;
  }
  function valid(k, v) {
    return !!v && (!RULE[k] || RULE[k].test(v));
  }
  function inCommand(k, v) {
    return VARS[k] && VARS[k].shell ? v.replace(/[^A-Za-z0-9_.,:\/~+@%=\u0080-\uFFFF-]/g, "\\$&") : v;
  }
  function paint() {
    $$(".v[data-v]").forEach(function(el) {
      var k = el.getAttribute("data-v"), ok = valid(k, values[k]);
      if (!el.hasAttribute("data-ph"))
        el.setAttribute("data-ph", el.textContent);
      el.textContent = ok ? inCommand(k, values[k]) : el.getAttribute("data-ph");
      el.classList.toggle("filled", ok);
    });
    $$(".rv[data-v]").forEach(function(el) {
      var k = el.getAttribute("data-v"), ok = valid(k, values[k]);
      el.textContent = ok ? values[k] : el.getAttribute("data-run");
      el.classList.toggle("mine", ok);
    });
    $$("[data-value-input]").forEach(function(el) {
      var k = el.getAttribute("data-value-input");
      if (D.activeElement !== el)
        el.value = values[k] || "";
      var bad = !!el.value && !valid(k, clean(k, el.value));
      el.classList.toggle("bad", bad);
      el.setAttribute("aria-invalid", bad ? "true" : "false");
      var box = el.closest("[data-field]"), msg = box && box.querySelector("[data-value-msg]");
      if (msg) {
        msg.textContent = bad ? WHY[k] || "" : "";
        msg.hidden = !bad;
      }
    });
    $$("[data-value-show]").forEach(function(el) {
      var k = el.getAttribute("data-value-show");
      el.textContent = valid(k, values[k]) ? values[k] : "—";
    });
    $$("[data-value-clear]").forEach(function(el) {
      el.hidden = !values[el.getAttribute("data-value-clear")];
    });
    $$("button[data-copy]").forEach(function(b) {
      var m = missing(b.getAttribute("data-copy"));
      b.classList.toggle("needs", m.length > 0);
      b.title = m.length ? "First fill in: " + m.map(label).join(", ") : "Copy";
    });
  }
  function setValue(k, v) {
    v = clean(k, v);
    values = store.get("values");
    if (v)
      values[k] = v;
    else
      delete values[k];
    store.set("values", values);
    paint();
  }
  function label(k) {
    return VARS[k] && VARS[k].label || k;
  }
  D.addEventListener("input", function(e) {
    var k = e.target.getAttribute && e.target.getAttribute("data-value-input");
    if (k)
      setValue(k, e.target.value);
  });
  function utcToday() {
    return new Date().toISOString().slice(0, 10);
  }
  $$("[data-value-suggest=date]").forEach(function(b) {
    b.textContent = b.textContent.replace("{today}", utcToday());
  });
  // the text to copy is read from <code data-cmd="id">; each .v[data-v] is a value to fill in
  function fromDom(id) {
    var code = D.querySelector('code[data-cmd="' + id + '"]');
    if (!code) return null;
    var c = code.cloneNode(true), v = [];
    Array.prototype.forEach.call(c.querySelectorAll(".v[data-v]"), function(el) {
      var ph = el.getAttribute("data-ph") || el.textContent;
      v.push([ph, el.getAttribute("data-v")]);
      el.textContent = ph;
    });
    return COPY[id] = { t: c.textContent, v: v };
  }
  function missing(id) {
    var c = COPY[id] || fromDom(id);
    if (!c)
      return [];
    return c.v.filter(function(p) {
      return !valid(p[1], values[p[1]]);
    }).map(function(p) {
      return p[1];
    }).filter(function(k, i, a) {
      return a.indexOf(k) === i;
    });
  }
  function filled(id) {
    var c = COPY[id] || fromDom(id), t = c.t;
    c.v.forEach(function(p) {
      t = t.split(p[0]).join(inCommand(p[1], values[p[1]]));
    });
    return t;
  }
  function put(text) {
    if (navigator.clipboard && navigator.clipboard.writeText)
      return navigator.clipboard.writeText(text).catch(function() {
        return legacy(text);
      });
    return legacy(text);
  }
  function legacy(text) {
    return new Promise(function(ok, no) {
      var ta = D.createElement("textarea");
      ta.value = text;
      ta.setAttribute("readonly", "");
      ta.style.cssText = "position:fixed;top:0;left:-9999px";
      D.body.appendChild(ta);
      ta.select();
      var done = false;
      try {
        done = D.execCommand("copy");
      } catch (e) {}
      D.body.removeChild(ta);
      done ? ok() : no();
    });
  }
  function say(b, msg, cls) {
    var l = b.querySelector("[data-copy-label]") || b;
    if (!b.hasAttribute("data-label0"))
      b.setAttribute("data-label0", l.textContent);
    l.textContent = msg;
    b.classList.add(cls);
    clearTimeout(b._t);
    b._t = setTimeout(function() {
      l.textContent = b.getAttribute("data-label0");
      b.classList.remove(cls);
    }, 2600);
  }
  function nextLabel(box) {
    var btn = box.querySelector("[data-hint-next]");
    if (!btn)
      return;
    var n = $$("[data-hint]", box).filter(function(h) {
      return h.hidden;
    })[0];
    if (!n) {
      btn.hidden = true;
      return;
    }
    btn.hidden = false;
    (btn.querySelector("[data-hint-label]") || btn).textContent = n.getAttribute("data-hint-ask") || "Show the next hint";
  }
  function revealAll(on) {
    $$("[data-hints]").forEach(function(box) {
      $$("[data-hint]", box).forEach(function(h) {
        if (on) {
          if (h.hidden)
            h.setAttribute("data-was-hidden", "");
          h.hidden = false;
        } else if (h.hasAttribute("data-was-hidden")) {
          h.hidden = true;
          h.removeAttribute("data-was-hidden");
        }
      });
      nextLabel(box);
    });
    $$("details").forEach(function(d) {
      if (on) {
        if (!d.open)
          d.setAttribute("data-was-closed", "");
        d.open = true;
      } else if (d.hasAttribute("data-was-closed")) {
        d.open = false;
        d.removeAttribute("data-was-closed");
      }
    });
    root.toggleAttribute("data-all-open", on);
  }
  var ticks = store.get("ticks");
  function paintTicks() {
    $$("input[data-check]").forEach(function(c) {
      c.checked = !!ticks[c.getAttribute("data-check")];
      var m = c.closest("[data-move]");
      if (m)
        m.classList.toggle("done", c.checked);
    });
    $$("[data-step]").forEach(function(s) {
      var cs = $$("input[data-check]", s), n = cs.filter(function(c) {
        return c.checked;
      }).length, id = s.getAttribute("data-step");
      var state = cs.length && n === cs.length ? "done" : n ? "partial" : "todo";
      s.setAttribute("data-state", state);
      $$('[data-map="' + id + '"]').forEach(function(m) {
        m.setAttribute("data-state", state);
      });
    });
    $$("input[data-check][data-gate]").forEach(function(c) {
      $$('[data-map-gate="' + c.getAttribute("data-gate") + '"]').forEach(function(g) {
        g.toggleAttribute("data-signed", c.checked);
      });
    });
    var all = $$("input[data-check]"), got = all.filter(function(c) {
      return c.checked;
    }).length;
    $$("[data-progress]").forEach(function(p) {
      p.style.setProperty("--p", all.length ? got / all.length : 0);
      p.setAttribute("aria-valuenow", got);
      p.setAttribute("aria-valuemax", all.length);
    });
    $$("[data-progress-text]").forEach(function(p) {
      p.textContent = got + " of " + all.length;
    });
  }
  D.addEventListener("change", function(e) {
    var t = e.target;
    if (t.matches && t.matches("input[data-check]")) {
      var id = t.getAttribute("data-check");
      ticks = store.get("ticks");
      if (t.checked)
        ticks[id] = 1;
      else
        delete ticks[id];
      store.set("ticks", ticks);
      paintTicks();
    }
    if (t.matches && t.matches("input[data-open-all]")) {
      revealAll(t.checked);
      $$("input[data-open-all]").forEach(function(o) {
        o.checked = t.checked;
      });
    }
  });
  D.addEventListener("click", function(e) {
    var b = e.target.closest && e.target.closest("button, [role=button]");
    if (!b)
      return;
    if (b.hasAttribute("data-copy")) {
      var id = b.getAttribute("data-copy"), m = missing(id);
      if (m.length) {
        say(b, "First fill in " + m.map(label).join(" and "), "warned");
        var scope = b.closest("[data-move]") || D;
        var f = scope.querySelector('[data-value-input="' + m[0] + '"]') || D.querySelector('[data-value-input="' + m[0] + '"]');
        if (f) {
          var dd = f.closest("details");
          if (dd)
            dd.open = true;
          f.focus({ preventScroll: false });
        }
        return;
      }
      put(filled(id)).then(function() {
        say(b, "Copied", "copied");
      }, function() {
        say(b, "Select the text and copy it", "warned");
        var code = (b.closest("[data-hint], [data-move], section") || D).querySelector('code[data-cmd="' + id + '"]');
        if (code) {
          var r = D.createRange();
          r.selectNodeContents(code);
          var s = getSelection();
          s.removeAllRanges();
          s.addRange(r);
        }
        b.focus();
      });
    } else if (b.hasAttribute("data-hint-next")) {
      var box = b.closest("[data-hints]"), n = $$("[data-hint]", box).filter(function(h) {
        return h.hidden;
      })[0];
      if (n) {
        n.hidden = false;
        n.classList.add("fresh");
      }
      nextLabel(box);
    } else if (b.hasAttribute("data-value-clear")) {
      setValue(b.getAttribute("data-value-clear"), "");
    } else if (b.hasAttribute("data-value-suggest")) {
      setValue(b.getAttribute("data-value-suggest"), utcToday());
    } else if (b.hasAttribute("data-reset")) {
      if (confirm("Clear your ticks and your values in this browser?")) {
        ticks = {};
        values = {};
        store.set("ticks", ticks);
        store.set("values", values);
        paint();
        paintTicks();
        D.dispatchEvent(new CustomEvent("hg:reset"));
      }
    }
  });
  if ("IntersectionObserver" in window) {
    var io = new IntersectionObserver(function(es) {
      es.forEach(function(x) {
        if (x.isIntersecting) {
          var id = x.target.getAttribute("data-step") || x.target.id;
          $$("[data-map]").forEach(function(m) {
            m.toggleAttribute("data-here", m.getAttribute("data-map") === id);
          });
        }
      });
    }, { rootMargin: "-20% 0px -70% 0px" });
    $$("[data-step], [data-section]").forEach(function(s) {
      io.observe(s);
    });
  }
  window.addEventListener("storage", function(e) {
    if (e.key === "hg.values" || e.key === null) {
      values = store.get("values");
      paint();
    }
    if (e.key === "hg.ticks" || e.key === null) {
      ticks = store.get("ticks");
      paintTicks();
      D.dispatchEvent(new CustomEvent("hg:ticks"));
    }
  });
  $$("[data-copy-label]").forEach(function(l) {
    l.setAttribute("aria-live", "polite");
  });
  $$("[data-hints]").forEach(nextLabel);
  paint();
  paintTicks();
  if (/[#&?]open\b/.test(location.hash + location.search)) {
    revealAll(true);
    $$("input[data-open-all]").forEach(function(o) {
      o.checked = true;
    });
  }
  root.setAttribute("data-js", "");
})();
(function() {
  var D = document, R = D.documentElement;
  var $ = function(s, el) {
    return (el || D).querySelector(s);
  };
  var $$ = function(s, el) {
    return Array.prototype.slice.call((el || D).querySelectorAll(s));
  };
  var mem = null;
  function load() {
    try {
      return JSON.parse(localStorage.getItem("hg.flow")) || {};
    } catch (e) {
      return mem || {};
    }
  }
  function norm(s) {
    s.done = s.done || {};
    s.timers = s.timers || {};
    return s;
  }
  function change(fn) {
    S = norm(load());
    fn(S);
    mem = S;
    try {
      localStorage.setItem("hg.flow", JSON.stringify(S));
    } catch (e) {}
  }
  var S = norm(load());
  var calm = window.matchMedia && matchMedia("(prefers-reduced-motion: reduce)").matches;
  var docs = $$("[data-step], [data-section]");
  if (!docs.length)
    return;
  var cur = null, bar = $("[data-flow-bar]");
  function docOf(el) {
    return el && el.closest("[data-step], [data-section]");
  }
  function movesOf(doc) {
    return $$("details[data-move]", doc);
  }
  function idOf(m) {
    return m.getAttribute("data-move");
  }
  function kind(m) {
    return m.getAttribute("data-kind");
  }
  function box(m) {
    return $("input[data-check]", m);
  }
  function isDone(m) {
    var c = box(m);
    return c ? c.checked : !!S.done[idOf(m)];
  }
  function skipd(m) {
    return !!S.short && m.hasAttribute("data-optional") && !R.hasAttribute("data-all-open");
  }
  function free(doc) {
    return R.hasAttribute("data-all-open") || doc.hasAttribute("data-flow-unfolded");
  }
  function text(el, t) {
    if (el && el.textContent !== t)
      el.textContent = t;
  }
  function paint() {
    var i = docs.indexOf(cur), prev = docs[i - 1], next = docs[i + 1];
    docs.forEach(function(d) {
      d.toggleAttribute("data-flow-off", d !== cur);
    });
    R.toggleAttribute("data-flow-short", !!S.short);
    $$("input[data-flow-short]").forEach(function(c) {
      c.checked = !!S.short;
    });
    R.setAttribute("data-flow-doc", cur.id);
    R.setAttribute("data-flow-part", cur.getAttribute("data-part") || "");
    var chains = $$("[data-flow-chain]"), part = cur.getAttribute("data-part") || "";
    var hit = chains.filter(function(c) { return c.getAttribute("data-flow-chain") === part; })[0] || chains[0];
    chains.forEach(function(c) { c.toggleAttribute("data-on", c === hit); });
    $$("[data-map]").forEach(function(m) {
      m.toggleAttribute("data-flow-current", m.getAttribute("data-map") === cur.id);
    });
    $$("details[data-move]").forEach(function(m) {
      var done = isDone(m);
      if (!box(m))
        m.classList.toggle("done", done);
      m.toggleAttribute("data-flow-now", m.open && docOf(m) === cur);
      var st = m.open && docOf(m) === cur && !free(docOf(m)) ? "now" : done ? "done" : "todo";
      $$('[data-flow-move="' + idOf(m) + '"]').forEach(function(x) {
        x.setAttribute("data-state", st);
        if (st === "now")
          x.setAttribute("aria-current", "true");
        else
          x.removeAttribute("aria-current");
      });
      $$('[data-flow-undo="' + idOf(m) + '"]').forEach(function(u) {
        u.hidden = !done;
      });
      var msg = $("[data-flow-msg]", m);
      if (msg && !msg.hidden && (done || !$("button[data-copy].needs", m)))
        msg.hidden = true;
      var all = movesOf(docOf(m)).filter(function(x) {
        return !skipd(x);
      }), last = all[all.length - 1] === m, l = $("[data-flow-done-label]", m);
      if (l && kind(m) !== "gate")
        text(l, (box(m) ? "Yes" : "Done") + (last ? ", end of the step" : ", next move"));
      $$('[data-flow-done="' + idOf(m) + '"], [data-flow-skip="' + idOf(m) + '"]').forEach(function(b) {
        b.hidden = done && kind(m) === "gate";
      });
    });
    $$("[data-flow-goto]").forEach(function(a) {
      var t = a.getAttribute("data-flow-goto") === "prev" ? prev : next;
      a.hidden = !t;
      if (t) {
        a.setAttribute("href", "#" + t.id);
        a.setAttribute("aria-label", (t === prev ? "Previous: " : "Next: ") + name(t));
      } else
        a.removeAttribute("href");
      if (a.getAttribute("data-flow-goto") === "next")
        a.toggleAttribute("data-flow-ready", cur.getAttribute("data-state") === "done" || !cur.hasAttribute("data-step"));
    });
    function name(d) {
      return d ? ((d.getAttribute("data-flow-label") || "").replace(/^Part \d · step /, "") + " " + (d.getAttribute("data-flow-name") || "")).trim() : "";
    }
    $$("[data-flow-prev-title]").forEach(function(e) {
      text(e, name(prev));
    });
    $$("[data-flow-next-title]").forEach(function(e) {
      text(e, name(next));
    });
    $$("[data-flow-title]").forEach(function(e) {
      if (!e.firstChild) {
        e.appendChild(D.createElement("b"));
        e.appendChild(D.createTextNode(" "));
        e.appendChild(D.createElement("span"));
      }
      text(e.firstChild, cur.getAttribute("data-flow-label") || "");
      text(e.lastChild, cur.getAttribute("data-flow-name") || "");
    });
    $$("[data-flow-unfold]").forEach(function(b) {
      var d = D.getElementById(b.getAttribute("data-flow-unfold")), on = d && d.hasAttribute("data-flow-unfolded");
      b.setAttribute("aria-pressed", String(!!on));
      text($("[data-flow-unfold-label]", b), on ? "One at a time" : "Unfold all");
    });
    $$("[data-flow-count]").forEach(function(c) {
      var d = D.getElementById(c.getAttribute("data-flow-count"));
      if (d) {
        var ms = movesOf(d);
        ms = ms.filter(function(x) {
          return !skipd(x);
        });
        text(c, ms.filter(isDone).length + " of " + ms.length);
      }
    });
    var node = $("[data-flow-chain] [data-flow-current]");
    if (node && node.parentNode.scrollWidth > node.parentNode.clientWidth)
      node.parentNode.scrollLeft = Math.max(0, node.offsetLeft - 40);
  }
  function openOnly(m) {
    var d = docOf(m);
    if (!free(d))
      movesOf(d).forEach(function(o) {
        if (o !== m && o.open)
          o.open = false;
      });
    m.open = true;
  }
  function firstTodo(doc) {
    var ms = movesOf(doc);
    for (var i = 0;i < ms.length; i++)
      if (!isDone(ms[i]) && !skipd(ms[i]))
        return ms[i];
    return null;
  }
  function bring(el, focus) {
    if (!el)
      return;
    el.scrollIntoView({ block: "start", behavior: calm ? "auto" : "smooth" });
    if (focus) {
      var s = $("summary", el);
      if (s)
        s.focus({ preventScroll: true });
    }
  }
  var moving = false;
  function advance(m) {
    moving = true;
    setTimeout(function() {
      moving = false;
    }, 400);
    var ms = movesOf(docOf(m)), k = ms.indexOf(m) + 1;
    while (ms[k] && skipd(ms[k]))
      k++;
    var nx = ms[k];
    if (free(docOf(m))) {
      paint();
      if (nx)
        bring(nx, true);
      return;
    }
    m.open = false;
    if (nx) {
      openOnly(nx);
      paint();
      bring(nx, true);
    } else {
      paint();
      var end = $("[data-flow-end]", docOf(m)) || $("footer", docOf(m)) || m;
      bring(end, false);
      var ln = $("a[href]", end) || $('[data-flow-bar] [data-flow-goto="next"]');
      if (ln)
        ln.focus({ preventScroll: true });
    }
  }
  function setDone(m, on) {
    var c = box(m);
    if (c) {
      if (c.checked !== on) {
        c.checked = on;
        c.dispatchEvent(new Event("change", { bubbles: true }));
      }
    } else
      change(function(s) {
        if (on)
          s.done[idOf(m)] = 1;
        else
          delete s.done[idOf(m)];
      });
  }
  function refuse(m, b) {
    var need = $("button[data-copy].needs", m);
    if (!need)
      return false;
    var f = $$("[data-value-input]", m).filter(function(i) {
      return !i.value || i.classList.contains("bad");
    })[0] || $("[data-value-input]", m);
    b.setAttribute("data-flow-refused", "");
    setTimeout(function() {
      b.removeAttribute("data-flow-refused");
    }, 1500);
    var msg = $("[data-flow-msg]", m);
    if (!msg) {
      msg = D.createElement("p");
      msg.setAttribute("data-flow-msg", "");
      msg.setAttribute("role", "status");
      (b.closest("[data-flow-foot]") || m).appendChild(msg);
    }
    msg.hidden = false;
    text(msg, "No stamp yet. " + (need.title || "First fill in your values") + ".");
    if (f)
      f.focus();
    return true;
  }
  D.addEventListener("click", function(e) {
    var t = e.target;
    if (!t.matches || !t.matches("input[data-check][data-gate]") || !t.checked)
      return;
    var m = t.closest("details[data-move]");
    if (m && refuse(m, t.closest("label") || t))
      e.preventDefault();
  }, true);
  D.addEventListener("toggle", function(e) {
    var m = e.target;
    if (!m.matches || !m.matches("details[data-move]"))
      return;
    if (m.open && !free(docOf(m))) {
      var shut = false;
      movesOf(docOf(m)).forEach(function(o) {
        if (o !== m && o.open) {
          o.open = false;
          shut = true;
        }
      });
      if (shut && !moving)
        requestAnimationFrame(function() {
          var y = m.getBoundingClientRect().top, h = bar ? bar.offsetHeight : 0;
          if (y < h || y > innerHeight * 0.6)
            bring(m, false);
        });
    }
    paint();
  }, true);
  var byHand = true;
  D.addEventListener("change", function(e) {
    var t = e.target;
    if (!t.matches)
      return;
    if (t.matches("input[data-check]")) {
      var m = t.closest("details[data-move]");
      if (m && t.checked && byHand && kind(m) !== "gate" && docOf(m) === cur && e.isTrusted) {
        setTimeout(function() {
          advance(m);
        }, calm ? 0 : 260);
      } else
        paint();
    }
    if (t.matches("input[data-open-all]"))
      setTimeout(paint, 0);
    if (t.matches("input[data-flow-short]")) {
      change(function(s) {
        s.short = t.checked ? 1 : 0;
      });
      var o = movesOf(cur).filter(function(x) {
        return x.open;
      })[0];
      if (o && skipd(o)) {
        o.open = false;
        var f = firstTodo(cur);
        if (f)
          openOnly(f);
      }
      paint();
    }
  });
  function show(hash, user) {
    var el = hash && hash !== "open" ? D.getElementById(hash) : null, doc = docOf(el) || (cur || docs[0]), changed = doc !== cur;
    cur = doc;
    R.removeAttribute("data-flow-rail-open");
    var m = el && el.closest("details[data-move]");
    if (m)
      openOnly(m);
    else if (changed && !movesOf(doc).some(function(x) {
      return x.open;
    })) {
      var f = firstTodo(doc);
      if (f)
        openOnly(f);
    }
    for (var p = el && el.parentElement;p && p !== doc; p = p.parentElement)
      if (p.tagName === "DETAILS")
        p.open = true;
    paint();
    var begun = changed && !m && movesOf(doc).some(isDone) && movesOf(doc).filter(function(x) {
      return x.open;
    })[0];
    if (el && el !== doc)
      el.scrollIntoView({ block: "start", behavior: "instant" });
    else if (begun && user)
      begun.scrollIntoView({ block: "start", behavior: "instant" });
    else if (changed || el === doc)
      window.scrollTo({ top: 0, behavior: "instant" });
    railFollow();
    var n = cur.getAttribute("data-flow-name");
    if (n) {
      if (!show.base)
        show.base = D.title;
      D.title = ((cur.getAttribute("data-flow-label") || "").replace(/^Part (\d) · step /, "$1.") + " " + n).trim() + " | " + show.base;
    }
    if (user && changed) {
      if (!doc.hasAttribute("tabindex"))
        doc.setAttribute("tabindex", "-1");
      doc.focus({ preventScroll: true });
    }
  }
  function railFollow() {
    var rail = $("[data-flow-rail]"), it = rail && $("[data-flow-current] > a, [data-flow-current]", rail);
    if (!it)
      return;
    var a = it.getBoundingClientRect(), b = rail.getBoundingClientRect();
    if (a.top < b.top + 8 || a.bottom > b.bottom - 8)
      rail.scrollTop += a.top - b.top - b.height / 3;
  }
  function here() {
    try {
      return decodeURIComponent(location.hash.slice(1));
    } catch (e) {
      return location.hash.slice(1);
    }
  }
  window.addEventListener("hashchange", function() {
    show(here(), true);
  });
  function go(d) {
    if (d)
      location.hash = d.id;
  }
  D.addEventListener("click", function(e) {
    var b = e.target.closest && e.target.closest("button, [data-flow-scrim]");
    if (!b)
      return;
    var id, m;
    if (id = b.getAttribute("data-flow-done")) {
      m = D.getElementById(id);
      if (kind(m) === "gate") {
        if (refuse(m, b))
          return;
        byHand = false;
        setDone(m, true);
        byHand = true;
        paint();
      } else {
        byHand = false;
        setDone(m, true);
        byHand = true;
        advance(m);
      }
    } else if (id = b.getAttribute("data-flow-skip") || b.getAttribute("data-flow-next-move"))
      advance(D.getElementById(id));
    else if (id = b.getAttribute("data-flow-undo")) {
      m = D.getElementById(id);
      setDone(m, false);
      openOnly(m);
      paint();
    } else if (id = b.getAttribute("data-flow-unfold")) {
      var d = D.getElementById(id), on = !d.hasAttribute("data-flow-unfolded");
      d.toggleAttribute("data-flow-unfolded", on);
      var ms = movesOf(d);
      if (on)
        ms.forEach(function(x) {
          x.open = true;
        });
      else {
        var keep = firstTodo(d) || ms[0];
        ms.forEach(function(x) {
          x.open = x === keep;
        });
      }
      paint();
    } else if (b.hasAttribute("data-flow-rail-toggle")) {
      var o = R.toggleAttribute("data-flow-rail-open");
      b.setAttribute("aria-expanded", String(o));
    } else if (b.hasAttribute("data-flow-scrim"))
      R.removeAttribute("data-flow-rail-open");
    else if (b.hasAttribute("data-flow-wait-start")) {
      var w = b.closest("[data-flow-wait]"), k = w.getAttribute("data-flow-wait");
      change(function(s) {
        if (s.timers[k])
          delete s.timers[k];
        else
          s.timers[k] = Date.now();
      });
      tick();
    }
  });
  D.addEventListener("click", function(e) {
    var b = e.target.closest && e.target.closest("[data-hint-next]");
    if (!b)
      return;
    var hs = $$("[data-hint]", b.closest("[data-hints]")).filter(function(h) {
      return !h.hidden;
    }), h = hs[hs.length - 1];
    if (!h)
      return;
    var t = $("button[data-copy]", h);
    if (!t) {
      h.setAttribute("tabindex", "-1");
      t = h;
    }
    t.focus({ preventScroll: true });
  });
  function onScreen(el) {
    return !!el && el.getClientRects().length > 0 && getComputedStyle(el).visibility !== "hidden";
  }
  D.addEventListener("click", function(e) {
    var b = e.target.closest && e.target.closest("button[data-copy]");
    if (!b || !b.classList.contains("needs"))
      return;
    setTimeout(function() {
      var a = D.activeElement;
      if (a && a.hasAttribute("data-value-input") && onScreen(a))
        return;
      var holder = b.parentElement;
      while (holder && !$("code[data-cmd]", holder))
        holder = holder.parentElement;
      var v = holder && $(".v[data-v]:not(.filled)", holder), f = v && $('[data-flow-rail] [data-value-input="' + v.getAttribute("data-v") + '"]');
      if (!f)
        return;
      R.setAttribute("data-flow-rail-open", "");
      for (var p = f.parentElement;p; p = p.parentElement)
        if (p.tagName === "DETAILS")
          p.open = true;
      requestAnimationFrame(function() {
        f.focus();
      });
    }, 0);
  });
  D.addEventListener("input", function(e) {
    if (e.target.hasAttribute && e.target.hasAttribute("data-value-input") && $("[data-flow-msg]:not([hidden])"))
      setTimeout(paint, 0);
  });
  D.addEventListener("hg:reset", function() {
    change(function(s) {
      s.done = {};
      s.timers = {};
    });
    paint();
    tick();
  });
  D.addEventListener("hg:ticks", function() {
    paint();
  });
  window.addEventListener("storage", function(e) {
    if (e.key === "hg.flow" || e.key === null) {
      S = norm(load());
      paint();
      tick();
    } else if (e.key === "hg.ticks")
      setTimeout(paint, 0);
  });
  D.addEventListener("keydown", function(e) {
    if (e.altKey || e.ctrlKey || e.metaKey || /^(INPUT|TEXTAREA|SELECT)$/.test(e.target.tagName) || e.target.isContentEditable)
      return;
    var i = docs.indexOf(cur);
    if (e.key === "ArrowRight")
      go(docs[i + 1]);
    else if (e.key === "ArrowLeft")
      go(docs[i - 1]);
    else if (e.key === "h" || e.key === "H") {
      var n = $$("details[data-move][open] [data-hint-next]", cur).filter(function(x) {
        return !x.hidden;
      })[0];
      if (n) {
        n.click();
        n.closest("[data-hints]").scrollIntoView({ block: "nearest" });
      }
    } else if (e.key === "u" || e.key === "U") {
      var u = $("[data-flow-unfold]", cur);
      if (u)
        u.click();
    } else if (e.key === "Escape")
      R.removeAttribute("data-flow-rail-open");
  });
  function mmss(s) {
    s = Math.max(0, Math.floor(s));
    return Math.floor(s / 60) + ":" + ("0" + s % 60).slice(-2);
  }
  function tick() {
    $$("[data-flow-wait]").forEach(function(w) {
      var t0 = S.timers[w.getAttribute("data-flow-wait")], ref = +w.getAttribute("data-ref") || 0, el = t0 ? (Date.now() - t0) / 1000 : 0, ring = $("[data-flow-ring]", w);
      text($("[data-flow-clock]", w), mmss(el));
      w.toggleAttribute("data-flow-running", !!t0);
      w.toggleAttribute("data-flow-over", !!t0 && ref > 0 && el > ref);
      if (ring) {
        var C = parseFloat(ring.getAttribute("stroke-dasharray"));
        ring.setAttribute("stroke-dashoffset", (C * (1 - (ref ? Math.min(1, el / ref) : 0))).toFixed(1));
      }
      text($("[data-flow-wait-label]", w), t0 ? "Reset the clock" : "Start the clock");
      var rows = $$("[data-flow-timeline] > li", w), live = -1;
      rows.forEach(function(r, i) {
        if (t0 && el >= +r.getAttribute("data-at"))
          live = i;
      });
      rows.forEach(function(r, i) {
        r.setAttribute("data-state", !t0 ? "next" : i < live ? "past" : i === live ? "now" : "next");
      });
    });
  }
  if ($("[data-flow-wait]"))
    setInterval(tick, 1000);
  function barH() {
    if (bar)
      R.style.setProperty("--flow-bar-h", bar.offsetHeight + "px");
  }
  if (bar && "ResizeObserver" in window)
    new ResizeObserver(barH).observe(bar);
  barH();
  if ($("[data-flow-rail]") && !$("[data-flow-scrim]")) {
    var sc = D.createElement("div");
    sc.setAttribute("data-flow-scrim", "");
    D.body.appendChild(sc);
  }
  R.setAttribute("data-flow", "");
  show(here(), false);
  tick();
})();
(function() {
  document.addEventListener("click", function(e) {
    var b = e.target.closest && e.target.closest("[data-print]");
    if (b)
      window.print();
  });
})();

/* ---- slides: present mode, builds, notes, tabs, click-through figures ---- */
(function() {
  var D = document, R = D.documentElement;
  var $ = function(s, el) { return (el || D).querySelector(s); };
  var $$ = function(s, el) { return Array.prototype.slice.call((el || D).querySelectorAll(s)); };
  var sheets = $$("[data-step], [data-section]");
  if (!sheets.length) return;
  function cur() { return sheets.filter(function(s) { return !s.hasAttribute("data-flow-off"); })[0] || sheets[0]; }
  var calm = window.matchMedia && matchMedia("(prefers-reduced-motion: reduce)").matches;

  // slide numbers in footers: <span class="n"></span>
  var slides = $$(".slide");

  // reading view: wrap what comes before the body in .s-lead, and copy the source and the
  // speaker notes into a margin card (.s-side). Present mode keeps the footer and hides the card.
  slides.forEach(function(s, i) {
    var inn = $(".s-in", s);
    if (inn) { inn.setAttribute("data-n", i + 1); inn.toggleAttribute("data-n-wide", i + 1 >= 10); }
    if (!inn || $(".s-side", inn)) return;
    var lead = D.createElement("div"); lead.className = "s-lead";
    var kids = Array.prototype.slice.call(inn.children), body = $(":scope > .s-body", inn);
    kids.forEach(function(k) {
      if (k === body || (body && (k.compareDocumentPosition(body) & 2))) return;   // at or after the body
      if (k.matches(".ghost-num, .s-foot, .notes")) return;
      lead.appendChild(k);
    });
    inn.insertBefore(lead, body || $(":scope > .s-foot, :scope > .notes", inn) || null);
    var src = $(".s-foot .src", inn), notes = $(":scope > .notes", inn), side = D.createElement("aside");
    side.className = "s-side";
    if (src && src.textContent.trim()) side.innerHTML += '<div><span class="nlab">Source</span><p></p></div>';
    if (notes) side.innerHTML += '<div class="s-notes"><span class="nlab">Notes</span><div></div></div>';
    if (src && src.textContent.trim()) $("p", side).innerHTML = src.innerHTML.replace(/^\s*(Sources?|Source)\s*:\s*/i, "");
    if (notes) $(".s-notes > div", side).innerHTML = notes.innerHTML;
    if (side.children.length) inn.insertBefore(side, lead.nextSibling);
  });
  slides.forEach(function(s, i) {
    $$(".s-foot .n", s).forEach(function(n) { if (!n.textContent) n.textContent = (i + 1) + " / " + slides.length; });
  });

  // present button, hud, progress bar
  var bar = $("[data-flow-bar]");
  if (bar && slides.length && !$("[data-present-toggle]", bar)) {
    var pb = D.createElement("button");
    pb.type = "button"; pb.className = "presentbtn"; pb.setAttribute("data-present-toggle", "");
    pb.setAttribute("aria-label", "Present (P)");
    pb.innerHTML = '<svg viewBox="0 0 12 12" aria-hidden="true"><path d="M3 1.5l7 4.5-7 4.5z"/></svg>Present';
    var next = $('[data-flow-goto="next"]', bar);
    bar.insertBefore(pb, next || null);
  }
  var hud = D.createElement("div"); hud.className = "present-hud";
  hud.innerHTML = '<button type="button" data-hud="prev" aria-label="Previous">&#8249;</button><span data-hud-n></span><button type="button" data-hud="next" aria-label="Next">&#8250;</button><button type="button" data-hud="notes" aria-label="Notes (N)">N</button><button type="button" data-hud="exit" aria-label="Exit (Esc)">&#215;</button>';
  var prog = D.createElement("div"); prog.className = "present-bar";
  D.body.appendChild(hud); D.body.appendChild(prog);
  var notes = null;

  function builds(s) { return $$("[data-build]", s).sort(function(a, b) { return (+a.getAttribute("data-build") || 0) - (+b.getAttribute("data-build") || 0); }); }
  function pending(s) { return builds(s).filter(function(b) { return !b.classList.contains("built"); }); }
  function setBuilds(s, all) { builds(s).forEach(function(b) { b.classList.toggle("built", all); }); }
  function hudPaint() {
    var s = cur(), i = sheets.indexOf(s);
    var n = $("[data-hud-n]", hud); if (n) n.textContent = (i + 1) + " / " + sheets.length;
    prog.style.width = (100 * (i + 1) / sheets.length) + "%";
    if (notes) fillNotes();
  }
  function fillNotes() {
    var src = $(".notes", cur());
    notes.innerHTML = "<b>Notes</b>" + (src ? src.innerHTML : "<i>No notes on this slide.</i>");
  }
  function toggleNotes() {
    if (notes) { notes.remove(); notes = null; return; }
    notes = D.createElement("div"); notes.className = "notes-panel"; notes.setAttribute("aria-live", "polite");
    D.body.appendChild(notes); fillNotes();
  }
  function present(on) {
    R.toggleAttribute("data-present", on);
    if (on) {
      if (D.fullscreenEnabled && !D.fullscreenElement) R.requestFullscreen().catch(function() {});
      setBuilds(cur(), false);
    } else {
      if (D.fullscreenElement) D.exitFullscreen().catch(function() {});
      if (notes) toggleNotes();
      sheets.forEach(function(s) { setBuilds(s, true); });
    }
    hudPaint();
  }
  D.addEventListener("fullscreenchange", function() { if (!D.fullscreenElement && R.hasAttribute("data-present")) present(false); });

  // navigation order: reveal the next build before moving to the next sheet
  var last = sheets.indexOf(cur());
  window.addEventListener("hashchange", function() {
    var i = sheets.indexOf(cur());
    if (R.hasAttribute("data-present")) setBuilds(cur(), i < last);   // going back shows the slide complete
    last = i; hudPaint();
    D.dispatchEvent(new CustomEvent("hd:sheet"));
  });
  function step(dir) {
    var s = cur();
    if (R.hasAttribute("data-present") && dir > 0) {
      var p = pending(s);
      if (p.length) { var k = p[0].getAttribute("data-build"); p.forEach(function(b) { if (b.getAttribute("data-build") === k) b.classList.add("built"); }); return true; }
    }
    if (R.hasAttribute("data-present") && dir < 0) {
      var done = builds(s).filter(function(b) { return b.classList.contains("built"); });
      if (done.length) { var k2 = done[done.length - 1].getAttribute("data-build"); done.forEach(function(b) { if (b.getAttribute("data-build") === k2) b.classList.remove("built"); }); return true; }
    }
    var i = sheets.indexOf(s), t = sheets[i + dir];
    if (t) location.hash = t.id;
    return true;
  }
  window.addEventListener("keydown", function(e) {
    if (e.altKey || e.ctrlKey || e.metaKey || /^(INPUT|TEXTAREA|SELECT)$/.test(e.target.tagName) || e.target.isContentEditable) return;
    var k = e.key, P = R.hasAttribute("data-present");
    if ((k === "p" || k === "P") && slides.length) { present(!P); e.preventDefault(); return; }
    if (!P) return;
    if (k === "ArrowRight" || k === "PageDown" || k === " " || k === "Enter") { step(1); e.preventDefault(); e.stopImmediatePropagation(); }
    else if (k === "ArrowLeft" || k === "PageUp" || k === "Backspace") { step(-1); e.preventDefault(); e.stopImmediatePropagation(); }
    else if (k === "n" || k === "N") { toggleNotes(); e.stopImmediatePropagation(); }
    else if (k === "Escape") { present(false); }
  }, true);
  D.addEventListener("click", function(e) {
    var b = e.target.closest && e.target.closest("[data-present-toggle], [data-hud]");
    if (!b) return;
    if (b.hasAttribute("data-present-toggle")) return present(true);
    var a = b.getAttribute("data-hud");
    if (a === "prev") step(-1); else if (a === "next") step(1); else if (a === "notes") toggleNotes(); else if (a === "exit") present(false);
  });
  sheets.forEach(function(s) { setBuilds(s, true); });
  if (/[#&?]present\b/.test(location.search)) present(true);

  // tabs: [data-tabs] > [role=tablist] > [role=tab][aria-controls] + [role=tabpanel][id]
  $$("[data-tabs]").forEach(function(box) {
    var tabs = $$("[role=tab]", box);
    function pick(t) {
      tabs.forEach(function(x) {
        var on = x === t, p = D.getElementById(x.getAttribute("aria-controls"));
        x.setAttribute("aria-selected", on ? "true" : "false"); x.tabIndex = on ? 0 : -1;
        if (p) p.hidden = !on;
      });
    }
    tabs.forEach(function(t, i) {
      t.addEventListener("click", function() { pick(t); });
      t.addEventListener("keydown", function(e) {
        var d = e.key === "ArrowRight" ? 1 : e.key === "ArrowLeft" ? -1 : 0;
        if (d) { var n = tabs[(i + d + tabs.length) % tabs.length]; pick(n); n.focus(); e.preventDefault(); e.stopPropagation(); }
      });
    });
    pick(tabs.filter(function(t) { return t.getAttribute("aria-selected") === "true"; })[0] || tabs[0]);
  });

  // click-through, views, layers and focus on figures: assets/studio-figure.js (inlined after this file)

  // count-up on first view: <b data-count="91.2" data-dec="1">91,2</b> (keeps the written text as the final value)
  if ("IntersectionObserver" in window && !calm) {
    var io = new IntersectionObserver(function(es) {
      es.forEach(function(x) {
        if (!x.isIntersecting) return;
        var el = x.target, end = parseFloat(el.getAttribute("data-count")), dec = +el.getAttribute("data-dec") || 0, txt = el.textContent, t0 = null;
        io.unobserve(el);
        if (isNaN(end)) return;
        var sep = /,\d/.test(txt) ? "," : ".";
        function f(ts) {
          if (!t0) t0 = ts;
          var p = Math.min(1, (ts - t0) / 900), v = end * (1 - Math.pow(1 - p, 3));
          el.firstChild.nodeValue = v.toFixed(dec).replace(".", sep);
          if (p < 1) requestAnimationFrame(f); else el.firstChild.nodeValue = el.getAttribute("data-final");
        }
        if (el.firstChild && el.firstChild.nodeType === 3) { el.setAttribute("data-final", el.firstChild.nodeValue); requestAnimationFrame(f); }
      });
    }, { threshold: .6 });
    $$("[data-count]").forEach(function(el) { io.observe(el); });
  }
  // a slide must fit 16:9: flag the ones whose content made them taller (authoring check, see check.py)
  // measured on the 16:9 frame (html[data-fit] applies the present-mode layout for one synchronous layout pass)
  function measure() {
    if (innerWidth < 701) return;
    var had = R.hasAttribute("data-fit");
    R.setAttribute("data-fit", "");
    slides.forEach(function(s) {
      if (s.hasAttribute("data-flow-off")) return;
      var over = s.offsetHeight > s.offsetWidth * 9 / 16 + 2;
      s.toggleAttribute("data-overflow", over);
      if (over) console.warn("slide overflows 16:9:", s.id);
    });
    if (!had) R.removeAttribute("data-fit");
  }
  D.addEventListener("hd:sheet", function() { requestAnimationFrame(measure); });
  window.addEventListener("load", measure);
  window.addEventListener("beforeprint", function() { $$("[data-count][data-final]").forEach(function(el) { if (el.firstChild) el.firstChild.nodeValue = el.getAttribute("data-final"); }); });
  hudPaint();
})();

/* two-digit numbers in the gutter get a smaller size */
(function() {
  Array.prototype.forEach.call(document.querySelectorAll(".bignum"), function(b) {
    if (b.textContent.trim().length > 1) b.classList.add("n2");
  });
})();

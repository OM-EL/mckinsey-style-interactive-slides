#!/usr/bin/env python3
"""Build a multi-dimension explorable map: one self-contained HTML file from data.

usage: build_map.py <map.yaml | map.json | parts-dir/> <out.html> [--json out.json] [--check]

The data (schema in references/34-maps.md, a filled example in examples/map-demo/):
  meta          title, lede, eyebrow, guide (link to the deck), about (reading notes)
  dimensions    the axes a reader can lay the map out by: id, label, values [{id, label, note, group, status}]
  layout        x, y: the default columns and rows (two dimension ids)
  nodes         id, name, sub, kind, status, at {dimension: value or [values]}, in (parent id),
                note, body, limits [..], tags [..], sources [{title, url}], links [{label, href}]
  relation_types  id: {label, style: solid|dashed|dotted, tone: muted|accent|link|agent|stop|later|good,
                draw (drawn when a box is selected), chain (followed several levels: the run-time chain)}
  relations     from, to, type, label, note
  paths         id, title, lede, group, status (today|proposed), facts {label: text}, sheet (deck link),
                steps [{node, text, mark: today|later|build, id, from (step id, or false: no line), gap (runs, with a gap)}],
                also [node ids around the path], gaps [what is not there yet]
  comparisons   id, title, lede, nodes [ids], criteria [{id, label}], values {node: {criterion: y|p|n|text}},
                verdicts {node: chosen|option|later|not needed|to build|people}, note
A directory is read as parts: every .yaml/.yml/.json file in name order, lists appended,
mappings merged. Text fields accept **bold**, *em*, `code` and [links](url).
YAML needs PyYAML (pip install pyyaml); JSON needs nothing. Exit 1 on errors.
"""
import argparse, html, json, pathlib, re, sys

ASSETS = pathlib.Path(__file__).resolve().parent.parent / "assets"
KINDS = {"platform": "Platform or service", "agent": "Agent (runs a model loop)", "person": "Person, decision",
         "code": "Plain code, rules, CI", "store": "Store, data", "ext": "Outside, third party",
         "candidate": "Candidate", "gap": "To build", "later": "Later", "good": "Proven, kept"}
STATUSES = {"today": "Runs today", "later": "Comes later", "build": "To build before production",
            "option": "Option, not chosen", "not-needed": "Not needed", "candidate": "Candidate, not assessed"}
MARKS = {"today": "Runs today", "later": "Later: the path works without it", "build": "To build before production"}
TONES = {"muted", "accent", "link", "agent", "stop", "later", "good"}
STYLES = {"solid", "dashed", "dotted"}
VERDICTS = {"chosen", "option", "later", "not needed", "to build", "people", "today", "kept", "dropped"}
CELL = {"y", "p", "n", "-"}


def load_file(p):
    try:
        text = p.read_text(encoding="utf-8")
    except OSError as e:
        sys.exit(f"{p}: cannot read the map data ({e.strerror or e})")
    if p.suffix == ".json":
        try:
            return json.loads(text)
        except json.JSONDecodeError as e:
            sys.exit(f"{p}: not valid JSON at line {e.lineno}, column {e.colno}: {e.msg}")
    try:
        import yaml
    except ImportError:
        sys.exit(f"{p}: PyYAML is needed for YAML (pip install pyyaml), or write the data as JSON")
    try:
        return yaml.safe_load(text) or {}
    except yaml.YAMLError as e:
        m = getattr(e, "problem_mark", None)
        where = f" at line {m.line + 1}, column {m.column + 1}" if m else ""
        sys.exit(f"{p}: not valid YAML{where}: {getattr(e, 'problem', e)}. "
                 "Quote any value that contains ':', '?', '#', '{' or ',' inside an inline {…} mapping.")


def merge(a, b):
    for k, v in b.items():
        if k in a and isinstance(a[k], list) and isinstance(v, list):
            a[k] = a[k] + v
        elif k in a and isinstance(a[k], dict) and isinstance(v, dict):
            a[k] = merge(dict(a[k]), v)
        else:
            a[k] = v
    return a


def load(src):
    p = pathlib.Path(src)
    if p.is_dir():
        data = {}
        for f in sorted(x for x in p.iterdir() if x.suffix in (".yaml", ".yml", ".json")):
            part = load_file(f)
            if not isinstance(part, dict):
                sys.exit(f"{f}: a part must be a mapping")
            data = merge(data, part)
        if not data:
            sys.exit(f"{p}: no .yaml, .yml or .json part in this folder")
        return data
    data = load_file(p)
    if not isinstance(data, dict):
        sys.exit(f"{p}: the map data must be a mapping (meta, dimensions, nodes, ...), not a {type(data).__name__}")
    return data


def inline(s):
    """A safe subset of Markdown, inline only: **b**, *em*, `code`, [text](url), blank line = new paragraph."""
    if s is None:
        return ""
    t = html.escape(str(s).strip(), quote=False)
    t = re.sub(r"`([^`]+)`", r"<code>\1</code>", t)
    t = re.sub(r"\*\*([^*]+)\*\*", r"<b>\1</b>", t)
    t = re.sub(r"(?<![\w*])\*([^*\n]+)\*(?![\w*])", r"<em>\1</em>", t)
    t = re.sub(r"\[([^\]]+)\]\(([^)\s]+)\)", lambda m: f'<a href="{html.escape(m.group(2), quote=True)}">{m.group(1)}</a>', t)
    paras = [x.strip().replace("\n", " ") for x in re.split(r"\n\s*\n", t) if x.strip()]
    return paras[0] if len(paras) == 1 else "".join(f"<p>{x}</p>" for x in paras)


def as_list(v):
    if v is None:
        return []
    return [str(x) for x in v] if isinstance(v, (list, tuple)) else [str(v)]


def normalise(d):
    err, warn = [], []
    meta = d.get("meta") or {}
    if not meta.get("title"):
        err.append("meta.title is missing")
    dims = d.get("dimensions") or []
    if len(dims) < 2:
        err.append("at least two dimensions are needed (the map lays nodes out by two of them)")
    dim_ids, values = [], {}
    for dm in dims:
        did = str(dm.get("id", ""))
        if not did or did in values:
            err.append(f"dimension id missing or repeated: {did!r}")
            continue
        dim_ids.append(did)
        dm["label"] = dm.get("label") or did
        vals = []
        for v in dm.get("values") or []:
            v = {"id": str(v)} if not isinstance(v, dict) else v
            v["id"] = str(v.get("id"))
            v["label"] = v.get("label") or v["id"]
            v["note"] = inline(v.get("note"))
            v["group"] = str(v.get("group") or "")
            v["status"] = str(v.get("status") or "")   # in-use | candidate | out: how the header is drawn
            vals.append(v)
        if len({v["id"] for v in vals}) != len(vals):
            err.append(f"dimension {did}: repeated value ids")
        dm["values"] = vals
        values[did] = {v["id"] for v in vals}
    lay = d.get("layout") or {}
    lay.setdefault("x", dim_ids[0] if dim_ids else None)
    lay.setdefault("y", dim_ids[1] if len(dim_ids) > 1 else None)
    for k in ("x", "y"):
        if lay.get(k) not in values:
            err.append(f"layout.{k} = {lay.get(k)!r} is not a dimension")
    kinds = dict(KINDS); kinds.update(d.get("kinds") or {})
    statuses = dict(STATUSES); statuses.update(d.get("statuses") or {})
    nodes, ids = [], {}
    for n in d.get("nodes") or []:
        if not isinstance(n, dict):
            err.append(f"node {n!r}: a node is a mapping with at least an id")
            continue
        nid = str(n.get("id", ""))
        if not re.match(r"^[A-Za-z0-9][A-Za-z0-9._-]*$", nid):
            err.append(f"node id {nid!r}: use letters, digits, dot, dash, underscore")
            continue
        if nid in ids:
            err.append(f"node {nid}: repeated id")
            continue
        n["id"] = nid
        n["name"] = str(n.get("name") or nid)
        n["kind"] = n.get("kind") or "platform"
        if n["kind"] not in kinds:
            err.append(f"node {nid}: unknown kind {n['kind']!r} (add it under kinds:)")
        n["status"] = n.get("status") or "today"
        if n["status"] not in statuses:
            err.append(f"node {nid}: unknown status {n['status']!r} (add it under statuses:)")
        at = {}
        if n.get("at") and not isinstance(n["at"], dict):
            err.append(f"node {nid}: at must be a mapping of dimension to value(s)")
            n["at"] = {}
        for k, v in (n.get("at") or {}).items():
            if k not in values:
                err.append(f"node {nid}: at.{k} is not a dimension")
                continue
            vs = as_list(v)
            bad = [x for x in vs if x not in values[k]]
            if bad:
                err.append(f"node {nid}: at.{k} has unknown value(s) {bad}")
            at[k] = [x for x in vs if x in values[k]]
        n["at"] = at
        for k in ("x", "y"):
            if lay.get(k) in values and not at.get(lay[k]) and not n.get("in"):
                warn.append(f"node {nid}: no {lay[k]} value, it goes to the 'not placed' {'column' if k == 'x' else 'row'}")
        n["sub"] = n.get("sub") or ""
        for k in ("note", "body"):
            n[k] = inline(n.get(k))
        n["limits"] = [inline(x) for x in as_list(n.get("limits"))]
        n["tags"] = as_list(n.get("tags"))
        n["sources"] = [s if isinstance(s, dict) else {"title": str(s), "url": str(s)} for s in (n.get("sources") or [])]
        n["links"] = [l if isinstance(l, dict) else {"label": str(l), "href": str(l)} for l in (n.get("links") or [])]
        ids[nid] = n
        nodes.append(n)
    for n in nodes:
        par = n.get("in")
        if par and str(par) not in ids:
            err.append(f"node {n['id']}: in = {par!r} is not a node")
            par = None
        n["in"] = str(par) if par else None
    for n in nodes:   # parent cycles
        chain, p = [n["id"]], n["in"]
        while p:
            if p in chain:
                err.append(f"node {n['id']}: its 'in' chain loops ({' > '.join(chain + [p])})")
                n["in"] = None
                break
            chain.append(p); p = ids[p]["in"]
    placed = set()

    def place(n):
        """A child without its own position takes its parent's, whatever the depth and the order in the file."""
        if n["id"] in placed:
            return
        placed.add(n["id"])
        if n["in"]:
            place(ids[n["in"]])
            for k, v in ids[n["in"]]["at"].items():
                n["at"].setdefault(k, list(v))
    for n in nodes:
        place(n)
    rtypes = {}
    for k, v in (d.get("relation_types") or {}).items():
        v = v or {}
        rtypes[str(k)] = {"label": v.get("label") or str(k), "style": v.get("style") or "solid",
                          "tone": v.get("tone") or "muted", "draw": v.get("draw", True), "chain": bool(v.get("chain")),
                          "note": inline(v.get("note"))}
        if rtypes[str(k)]["style"] not in STYLES:
            err.append(f"relation type {k}: style must be one of {sorted(STYLES)}")
        if rtypes[str(k)]["tone"] not in TONES:
            err.append(f"relation type {k}: tone must be one of {sorted(TONES)}")
    rels = []
    for i, r in enumerate(d.get("relations") or []):
        a, b, t = str(r.get("from", "")), str(r.get("to", "")), str(r.get("type") or "relates")
        if a not in ids or b not in ids:
            err.append(f"relation {i + 1} ({a} → {b}): unknown node {a if a not in ids else b!r}")
            continue
        if t not in rtypes:
            warn.append(f"relation type {t!r} is not declared; drawn as a plain line")
            rtypes[t] = {"label": t, "style": "solid", "tone": "muted", "draw": True, "chain": False, "note": ""}
        rels.append({"from": a, "to": b, "type": t, "label": str(r.get("label") or ""), "note": inline(r.get("note"))})
    linked = {r["from"] for r in rels} | {r["to"] for r in rels}
    for n in nodes:
        if n["id"] not in linked and not n.get("in") and not any(c.get("in") == n["id"] for c in nodes):
            warn.append(f"node {n['id']}: no relations")
    paths = []
    for p in d.get("paths") or []:
        pid = str(p.get("id", ""))
        if not pid or any(q["id"] == pid for q in paths):
            err.append(f"path id missing or repeated: {pid!r}")
            continue
        steps = []
        for j, s in enumerate(p.get("steps") or []):
            s = {"node": str(s)} if not isinstance(s, dict) else s
            if str(s.get("node")) not in ids:
                err.append(f"path {pid}, step {j + 1}: unknown node {s.get('node')!r}")
                continue
            m = s.get("mark") or "today"
            if m not in MARKS:
                err.append(f"path {pid}, step {j + 1}: mark must be one of {list(MARKS)}")
            steps.append({"node": str(s["node"]), "text": inline(s.get("text")), "mark": m, "label": str(s.get("label") or ""),
                          "id": str(s.get("id") or j + 1), "from": s.get("from"), "gap": inline(s.get("gap"))})
        if not steps:
            err.append(f"path {pid}: no steps")
        sids = [x["id"] for x in steps]
        for x in steps:
            f = x["from"]
            if f is not None and f is not False and str(f) not in sids:
                err.append(f"path {pid}, step {x['id']}: from = {f!r} is not a step id")
            x["from"] = None if f is None else (False if f is False else str(f))
        also = [str(x) for x in p.get("also") or []]
        for x in also:
            if x not in ids:
                err.append(f"path {pid}: also has unknown node {x!r}")
        paths.append({"id": pid, "title": str(p.get("title") or pid), "lede": inline(p.get("lede")),
                      "group": str(p.get("group") or ""), "status": p.get("status") or "today",
                      "facts": [{"label": str(k), "text": inline(v)} for k, v in (p.get("facts") or {}).items()],
                      "sheet": str(p.get("sheet") or ""), "steps": steps, "also": [x for x in also if x in ids],
                      "gaps": [inline(x) for x in as_list(p.get("gaps"))]})
    comps = []
    for c in d.get("comparisons") or []:
        cid = str(c.get("id", ""))
        cn = [str(x) for x in c.get("nodes") or []]
        for x in cn:
            if x not in ids:
                err.append(f"comparison {cid}: unknown node {x!r}")
        cn = [x for x in cn if x in ids]
        crit = [{"id": str(k.get("id")), "label": str(k.get("label") or k.get("id")), "note": inline(k.get("note"))}
                if isinstance(k, dict) else {"id": str(k), "label": str(k), "note": ""} for k in c.get("criteria") or []]
        vals = {}
        for nid, row in (c.get("values") or {}).items():
            if str(nid) not in cn:
                err.append(f"comparison {cid}: values for {nid!r}, which is not in its nodes")
                continue
            vals[str(nid)] = {}
            for k, v in (row or {}).items():
                if k not in {x["id"] for x in crit}:
                    err.append(f"comparison {cid}: {nid}.{k} is not a criterion")
                    continue
                v = "y" if v is True else "n" if v is False else str(v)
                vals[str(nid)][k] = v if v in CELL else inline(v)
        verd = {str(k): str(v) for k, v in (c.get("verdicts") or {}).items()}
        for k, v in verd.items():
            if v not in VERDICTS:
                err.append(f"comparison {cid}: verdict {v!r} for {k} (one of {sorted(VERDICTS)})")
        rank = ["chosen", "today", "kept", "option", "people", "later", "to build", "not needed", "dropped"]
        cn.sort(key=lambda x: rank.index(verd[x]) if verd.get(x) in rank else len(rank))
        comps.append({"id": cid, "title": str(c.get("title") or cid), "lede": inline(c.get("lede")), "nodes": cn,
                      "criteria": crit, "values": vals, "verdicts": verd, "note": inline(c.get("note"))})
    m = {k: (inline(v) if k in ("lede", "about") else v) for k, v in meta.items()}
    out = {"meta": m, "dimensions": dims, "layout": {"x": lay.get("x"), "y": lay.get("y")}, "kinds": kinds,
           "statuses": statuses, "marks": MARKS, "nodes": nodes, "relation_types": rtypes, "relations": rels,
           "paths": paths, "comparisons": comps}
    return out, err, warn


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("src"); ap.add_argument("out", nargs="?")
    ap.add_argument("--json", help="also write the normalised data as JSON")
    ap.add_argument("--check", action="store_true", help="validate only")
    a = ap.parse_args()
    data, err, warn = normalise(load(a.src))
    for w in warn:
        print("WARN ", w)
    for e in err:
        print("ERROR", e)
    n = data
    print(f"{len(n['nodes'])} nodes, {len(n['relations'])} relations, {len(n['dimensions'])} dimensions, "
          f"{len(n['paths'])} paths, {len(n['comparisons'])} comparisons · {len(err)} error(s), {len(warn)} warning(s)")
    if err:
        return 1
    if a.json:
        pathlib.Path(a.json).write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    if a.check or not a.out:
        return 0
    deck_css = (ASSETS / "studio-deck.css").read_text(encoding="utf-8")
    tokens = re.search(r":root\s*\{.*?\n\}", deck_css, re.S)
    css = (tokens.group(0) if tokens else "") + "\n" + (ASSETS / "studio-map.css").read_text(encoding="utf-8")
    page = (ASSETS / "studio-map.html").read_text(encoding="utf-8")
    if "</script" in (ASSETS / "studio-map.js").read_text(encoding="utf-8").lower():
        sys.exit('assets/studio-map.js contains "</script", which would end the inlined script early')
    payload = json.dumps(data, ensure_ascii=False).replace("</", "<\\/")
    title = html.escape(str(data["meta"].get("title")))
    page = (page.replace("{{TITLE}}", title).replace("/*@css*/", css)
            .replace("/*@js*/", (ASSETS / "studio-map.js").read_text(encoding="utf-8"))
            .replace("{{DATA}}", payload))
    pathlib.Path(a.out).write_text(page, encoding="utf-8")
    print(f"wrote {a.out} ({len(page) // 1024} KB)")
    return 0


if __name__ == "__main__":
    sys.exit(main())

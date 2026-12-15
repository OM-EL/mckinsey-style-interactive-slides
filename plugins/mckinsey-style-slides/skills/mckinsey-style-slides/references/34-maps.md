# The explorable map: `scripts/build_map.py`

When a system has more dimensions than one figure can carry (platforms,
roles, phases, teams, status), give the reader a map: one self-contained
HTML file built from data, where any two dimensions become the axes and the
others filter. It generalises the architecture atlas map (platforms × roles,
phase paths with three marks, overlaps, dependencies) and adds pivoting,
coverage, a links matrix, and every state in the URL.

    python3 scripts/build_map.py map.yaml map.html          # or a directory of parts, or JSON
    python3 scripts/build_map.py map.yaml --check           # validate only
    python3 scripts/build_map.py parts/ map.html --json map.json

Start from `templates/map.yaml`; the filled example is `examples/map-demo/map.yaml`.
YAML needs PyYAML; JSON needs nothing.

## 1. When a map, when a figure

A map is for **exploring**; the deck **tells**. Use a map when readers will
come back to it with their own questions (which piece covers this phase,
what runs on that platform, what is missing), when the system has more than
about 20 boxes, or when the same boxes must be seen along several dimensions.
Then link the deck's sheets into the map (`map.html#path/code`) and the map
back to the deck (`meta.guide`, each path's `sheet`).

## 2. The data

```yaml
meta: {title, lede, eyebrow, guide: "deck.html", about: "how to read the map"}
dimensions:                      # two or more; values are ordered
  - id: platform
    label: Platform
    values: [{id: github, label: GitHub, group: Code, status: in-use|candidate|out, note: …}]
layout: {x: platform, y: role}   # the default columns and rows
kinds: {route: "Model route"}    # optional extra kinds, on top of the defaults
statuses: {}                     # optional extra statuses
nodes:
  - id: claude-code              # letters, digits, dot, dash, underscore
    name: Claude Code
    sub: headless, one step
    kind: agent                  # platform agent person code store ext candidate gap later good
    status: today                # today later build option not-needed candidate
    at: {platform: openshift, role: agent, phase: [design, code]}   # one value or several
    in: parent-id                # nested: drawn inside the parent when they share a cell
    note: one line, said in the card
    body: longer text
    limits: ["…"]
    sources: [{title, url, date}]
    links: [{label, href}]
relation_types:
  runs-on: {label: runs on, style: solid|dashed|dotted, tone: muted|accent|link|agent|stop|later|good,
            draw: true, chain: true}   # draw: on selection; chain: followed 3 levels (the run-time chain)
relations: [{from, to, type, label, note}]
paths:
  - id: code
    group: Phases
    title: "Code: a ticket becomes a draft PR"
    lede: …
    status: today|proposed       # proposed: nothing runs it end to end today
    facts: {Trigger: …, "Who decides": …}
    sheet: s7                    # the deck sheet that tells it
    steps:
      - {node: jira-status, text: …}                     # mark: today (default)
      - {node: gateway, mark: build, text: …}            # to build before production
      - {node: temporal-wf, mark: later, text: …}        # later: the path works without it
      - {node: actions, text: …, gap: "cannot wait"}     # runs, with a gap: red ring + GAP
      - {node: x, from: 2}                               # draw from step id 2; from: false = no line
    also: [arc, egress]          # around the path: dotted, tied by their best relation
    gaps: ["…"]                  # not there yet
comparisons:
  - id: loop-owner
    title: Who owns the loop
    nodes: [a, b, c]
    criteria: [{id: wait, label: "Waits days for a person"}]
    values: {a: {wait: y}, b: {wait: n}, c: {wait: "text is fine too"}}   # y p n - or text
    verdicts: {a: chosen, b: option, c: not needed}      # columns sort by verdict
    note: …
```

Text accepts `**bold**`, `*em*`, `` `code` `` and `[links](url)`. A directory is
read as parts in name order (lists appended, mappings merged), so a large map
can keep one file per platform, as the atlas does.

A nested node takes each position its own `at` leaves out from its parent, at
any depth and whatever the order of the nodes in the file: place the
platform, and what runs inside it follows.

## 3. What the reader can do

| View | Hash | Does |
|---|---|---|
| Map | `#map?x=<dim>&y=<dim>&f=<dim>:<value>,…` | pivot (Columns / Rows, ⇄ swaps), filter by any dimension, status or kind; column and row groups; frozen headers |
| Path | `#path/<id>?step=<k>` | the strip lists the steps with their marks, facts, around and gaps; the map keeps only the rows and columns in play, ordered by the path (Whole map shows all); ← → walk the steps |
| Selection | `&n=<node>` on map or path | the card: kind, status, position, limits, relations by type (tick a type to draw it), paths and comparisons it appears in, sources; the map keeps the box, its neighbours and its run-time chain |
| Paths | `#paths` | every path, grouped, with its marks |
| Compare | `#compare/<id>` | criteria × options with ● ◐ ○ and verdicts, the chosen column in blue; "Show these on the map" (`&h=…&c=<id>`) puts the verdicts on the boxes |
| Coverage | `#coverage?d=<dim>&g=<dim>` | boxes × the values of one dimension; a column with nothing is flagged as a gap |
| Links | `#links` | who acts on whom, rows on columns, one mark per relation type; the map's filters apply |

Search (`/` to focus) finds boxes, paths and comparisons and dims the boxes
that do not match while you type. Back and Forward work everywhere, and every
state is a link you can put in a deck, a ticket or a chat.

## 4. Reading rules to state in `meta.about`

Say them once on the map and once in the deck: a **blue number** runs today; a
**grey dashed** number comes later and the path works without it; a **red
dashed** number must be built before production; a red ring with GAP runs
with a gap to close; dotted boxes sit around the path.

## 5. Checks

The build refuses unknown dimensions, values, kinds, statuses, relation ends,
path nodes, `from` targets, comparison nodes and criteria, verdicts outside
the vocabulary, and parent loops. It warns on boxes without relations, boxes
without a position on the default axes, and undeclared relation types. Then
look at it: the default map, one path, one selection, the pivot you expect
readers to use, and the phone view (`scripts/shoot.py map.html#path/code`).
A link with an unknown view or a hash cut short opens the default map, never
an empty page; the keyboard focus stays on a box, filter or select when the
view is redrawn.

## 6. Limits

The grid is HTML with drawn links, not a routed diagram: past about 150 boxes,
filter or split into parts and give each path its own compact view. For a
printed poster of the whole system, draw a figure with the kit instead.

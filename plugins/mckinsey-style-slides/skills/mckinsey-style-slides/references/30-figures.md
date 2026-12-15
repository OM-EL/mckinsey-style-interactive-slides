# Phase 4: choose the figure

A figure earns its place when it answers a question faster than a sentence
would. Most sheets need none. Never reuse one figure on every sheet to look
consistent: consistency comes from the identity (colours, glyphs, type), not
from repeating a picture.

## 0. Five engines, one identity

Pick the figure from the question (section 1, and the full catalogue in
`31-figure-catalogue.md`), then the engine that draws it best:

| Engine | Draws | Read |
|---|---|---|
| `scripts/diagram.py` (built-in, JSON) | the ten common types: flow, cycle, lanes, timeline, matrix, stack, tree, bars, hub, funnel, with tall twins for phones | section 3 |
| `scripts/figkit.py` (Python) | architecture and mechanism figures with numbered paths, verdicts and limits, plus brackets, decisions, scoring and coverage matrices, time-down lanes, log rulers, milestones, waterfalls, 2 × 2 bubbles, unit grids, threshold bars | `32-figure-kit.md` |
| the interactive layer (`assets/studio-figure.js`) | any of the above made interactive: steps, views, layers, detail levels, focus, a narrow drawing, enlarge, before/after, detail on demand | `33-interactive-figures.md` |
| diagram-design (44 types, brand profile) | sequence, state, fishbone, sankey, gantt, journey, treemap, wardley, ER, … | section 6 |
| the explorable map (`scripts/build_map.py`) | a whole system across several dimensions: pivot, paths, focus, compare, coverage, links | `34-maps.md` |

For figures inside Markdown documents (a design note, a README), use Mermaid
with the Company X classes in `35-doc-figures.md`.

## 0b. Rules every figure follows (learnt from Product X and the atlas)

- **At most two hot colours per figure**: Brand Blue for the decision or the
  current position, teal for the agent; everything else neutral.
- **The emphasis ladder**: fill, then line, then text; never two rungs on the
  same element.
- **Label directly** when you can; keep a key only for encodings that repeat
  (kinds, marks, line styles).
- **Two kinds of caption**: *how to read it* (when the encoding is new) and
  *what to keep* (the take-away). Say which one you write.
- **Say what is left out** ("Simplified: the non-resident branch is not
  drawn").
- **Real versus illustrative**: mark the real case in the figure (a ring, a
  tag) and write "illustrative" next to invented values; never invent a metric.
- **Labels word for word** when the figure shows a real system (field names,
  screen labels, ticket statuses).
- **Order only means no axis**: a milestone chain with equal spacing is not a
  timeline; do not fake a time scale.
- **Compare and defer**: when the reader must choose, no option is
  highlighted as the winner, in the figure or in its caption.
- **Motion means something**: a flow dot on the main path only, a pulse on
  the one decision of the moment; both stop under reduced motion and in print.

## 1. Start from the reader's question

| The reader is asking… | Figure | Engine type |
|---|---|---|
| In what order does this happen? | ordered steps, optional decision points, optional loop-back | `flow` |
| Does this repeat? Where does it restart? | stages on a ring, decision points on the arcs, an inner fast loop | `cycle` |
| Who does what, and in what order? | swimlanes, one lane per actor | `lanes` (or the HTML "who does what" list inside a move) |
| When did it happen, how long did it take? | real time axis | `timeline` |
| Which option, against which criteria? | 2 x 2 positioning | `matrix` (or a compare table for 3+ criteria) |
| What relies on what? What protects what? | layers | `stack` |
| What do I do if…? | yes/no branches, depth 3 max | `tree` |
| How much, compared with what? | up to 8 bars | `bars` |
| What belongs to this thing? | centre + related things | `hub` |
| How many make it through? | narrowing stages with counts | `funnel` |
| Where is the whole process now? | artifacts and decision dots in a row | HTML `progress-chain` |
| Did each check pass? | steps with pass / fail states | `flow` with `"state":"pass"` / `"fail"` |
| How does it work, step by step? | a figure you walk through | any engine type with `"at"` + `[data-walk]` |
| How was it before, and how is it now? | both in sight, the other dimmed | `[data-compare]` (`33-interactive-figures.md`); tabs only when the two cannot sit side by side |
| What runs on what, in which order, today and in the target? | architecture with a numbered path | figkit, with views and steps |
| Where does one case sit among many? | one square per unit, a linked detail | figkit `unit_grid` + `[data-pick]` |
| How does the whole system fit, from any angle? | a multi-dimension map | `build_map.py` |
| Anything else (architecture, sequence, state, fishbone, sankey, gantt, journey, …) | see section 6 | the **diagram-design** skill, brand profile |
| How is my time split between me and the machine? | proportional strip | HTML rhythm strip |
| What will I see on screen? | captured output | HTML screen / paper / browser frame |
| What are the three roles? | three cards | HTML actor cards |
| What are the key numbers? | three big figures | HTML facts row |

If two figures could answer, pick the one with fewer marks. If none fits,
first try a table; then a bespoke SVG that follows section 4.

## 2. Do not draw when

- the content is a list of 3 to 5 parallel items: use a list or cards;
- the figure would only restate the title;
- you need more than 8 boxes: group first (phases), draw the groups, and
  draw the inside of each group on its own sheet;
- the relationships are not real: a hub of unrelated words is decoration;
- the reader is on a phone and the figure is wider than tall and dense: give a
  tall twin (the engine does this for flow, lanes and timeline).

## 3. The engine: `scripts/diagram.py`

Write specs in a JSON list, each with an `id`, then render all at once:

    python3 scripts/diagram.py figures.json --dir figures/
    python3 scripts/diagram.py --gallery gallery.html     # one of each type, to look at

Include a figure in the source with `<!-- @include figures/<id>.html -->`.
`--dir` creates the folder and names each file after its spec's `id`, which
also prefixes the ids inside the SVG: figures rendered in separate runs can
share a deck. A spec the engine cannot draw (unknown type, missing field,
label too long for its box) stops the run with one line that names the figure
and what to change.
Every spec takes `title` and `desc` (read by screen readers), an optional
`caption` (HTML allowed) and an optional `key` (`{"agent":"the assistant works",
"person":"a handler decides"}`), rendered with the deck's glyphs.

Specs by type (all fields besides those shown are optional):

```json
{"id":"spine","type":"flow","steps":[{"label":"Notice","sub":"customer","actor":"person|agent|code","state":"done|now|todo|off"}],
 "gates":{"2":1},"gates_out":[3],"back":{"from":2,"to":1,"label":"missing document"}}
{"id":"loop","type":"cycle","stages":[{"label":"Plan","out":"intent.md","state":"off"}],"gates":{"0":1},"gates_out":[3],
 "inner":{"between":[2],"label":"fast loop"},"center":{"big":"each hand-over leaves a trace","small":"a commit or an approval"}}
{"id":"who","type":"lanes","actors":[{"id":"h","label":"Handler","kind":"person"}],"steps":[{"who":"h","label":"opens the claim"}]}
{"id":"t","type":"timeline","unit":"seconds after the command","events":[{"at":6,"time":"+0:06","label":"opens the notice","who":"agent"}]}
{"id":"m","type":"matrix","x":{"label":"complexity","lo":"simple","hi":"complex"},"y":{"label":"volume","lo":"rare","hi":"frequent"},
 "quadrants":["TL","TR","BL","BR"],"highlight":[1],"items":[{"label":"motor collision","x":0.6,"y":0.7,"hi":true}]}
{"id":"s","type":"stack","layers":[{"label":"A handler signs","sub":"every payout","tag":"person","hi":true}],"taper":0}
{"id":"d","type":"tree","root":{"q":"Policy active?","yes":{"outcome":"Go on","actor":"agent"},"no":{"outcome":"Close","actor":"person"}}}
{"id":"b","type":"bars","unit":"hours, median","items":[{"label":"Before","value":26,"display":"26 h"},{"label":"After","value":4,"display":"4 h","hi":true}]}
{"id":"h","type":"hub","center":"Claim file","spokes":[{"label":"Notice"},{"label":"Decision","actor":"person","state":"todo"}]}
{"id":"f","type":"funnel","stages":[{"label":"Notified","value":1200,"display":"1,200"},{"label":"Fast-tracked","value":510,"hi":true}]}
```

`gates` maps a position to a gate number: in `flow`, key *i* puts the gate
before step *i*; in `cycle`, key *i* puts it on the arc leaving stage *i*.
`gates_out` lists the positions whose gate is explained but not exercised
(dashed).

## 4. Rules every figure follows (engine or bespoke)

1. **Drawn at reading size.** The viewBox equals the intended width in CSS
   pixels (720 for a body-width figure, 360 for a tall twin). 15px labels,
   13px secondary text, never under 12px.
2. **Text on paper or on a pale tint.** Never on Brand Blue at full strength,
   never on a photo, never on a texture. Contrast 7:1 for labels.
3. **Colour is the actor.** Brand Blue = person/decision, Teal = agent/AI,
   Slate = plain code/rules, neutral grey = everything else. Highlight "now"
   with a 2.5px Brand Blue border and the pale blue tint; dim the irrelevant with
   opacity, do not recolour it.
4. **Decision points are numbered blue dots** on the edge where the decision
   sits, the same numbers everywhere in the deck (map, bar, ledger, figures).
5. **Labels are short.** Two lines at most; the engine refuses longer ones.
   Write "asks for a document", not "the assistant asks the customer for the
   police report".
6. **One figure, one idea.** A caption in italic serif says what to see,
   not what the figure is ("The claim stops twice. At each numbered dot a
   handler decides." not "Figure 3: claim process").
7. **No decoration.** No shadows on shapes, no gradients, no 3D, no roughness
   filters, no icons inside boxes unless the icon is the information.
8. **Narrow screens.** Wide figures ship a tall twin; the CSS swaps them
   below 620px of available width.

## 5. Sizing a figure in the page

- Body-width figure: inside `.row.gblk.wide > .body` (cover, document sheets)
  or inside a move's `.sub`.
- Margin figure: avoid. If needed, a bespoke SVG of 220px drawn at that size.
- Part opener: the spine figure with the current part's stages `now` and the
  others `off`.
- Inside a panel narrower than 620px (a wait, a fold), expect the tall twin.

## 6. Beyond the ten: the diagram-design skill, in the brand skin

The built-in engine covers the questions most decks ask. For the rest, use the
**diagram-design** skill (github.com/cathrynlavery/diagram-design, MIT, 44
types, its own connector rules and geometry checker), skinned with the Company X
profile shipped here.

**Setup, once per machine:**

    /plugin marketplace add https://github.com/cathrynlavery/diagram-design
    python3 scripts/setup_diagram_design.py              # saves ~/.diagram-design/profiles/brand.md
    python3 scripts/setup_diagram_design.py --project .  # optional: pins this project to the brand profile

The profile (`assets/diagram-design-brand-profile.md` is a copy for reading)
maps diagram-design's roles to the deck: `paper` white (diagrams sit on white
sheets, and label masks must match), `ink` navy-black, `accent` Brand Blue for
the 1 to 2 focal elements, `link` Ocean Blue, the series palette from Company X's
secondary colours, Publico / Source Serif 4 + Source Sans 3 + Source Code Pro.

**When to route to diagram-design** (pick by the question, as in section 1):

| The reader is asking… | diagram-design type |
|---|---|
| What are the parts of the system and how are they wired? | architecture (zones = trust boundaries) |
| What changed in the system between before and after? | architecture delta |
| Who sends what to whom, in time order? | sequence |
| What states can it be in, and what moves it? | state machine (lifecycle phase map) |
| What decides the path, with branches and loops? | flowchart (when `tree` is too simple) |
| Why did this happen? (causes by category) | fishbone |
| Where does the volume go? | sankey |
| How did a total move from A to B? | waterfall |
| What runs where? | deployment |
| What depends on what, with cycles? | dependency graph |
| What does a person go through, and how does it feel? | user journey |
| How is the work planned over time? | gantt |
| What overlaps? | venn |
| How do several options score on 3 to 5 criteria? | radar |
| Where are the hot spots in a grid of values? | heatmap |
| How is a whole split, by size? | treemap |
| What do we build, buy, or let evolve? | wardley map |
| Who owns, reports to or escalates to whom? | org chart |
| Data entities and relations / physical tables | ER / database schema |

Keep `flow`, `cycle`, `lanes`, `timeline`, `matrix`, `stack`, `tree`, `bars`,
`hub` and `funnel` in the built-in engine: it draws them at reading size,
with tall twins for phones and `data-at` hooks for click-through figures.

**Procedure:**

1. Load the diagram-design skill and its type reference; it resolves the Company X
   profile from the project marker or the profile library.
2. **Apply the brand type floor, which overrides diagram-design's default
   ramp**: node names 15px, sublabels 11.5px, eyebrows / tags / arrow labels /
   zone labels 9.5 to 10.5px, callouts 16px, inside a 960-wide viewBox. Its
   default 7 to 9px labels are unreadable once a figure sits in a slide.
3. **Shape the viewBox for its destination**: a slide band is 960 x 280 to
   340 (move the legend and any callout out of the SVG, into the caption or
   the slide text); a document figure can be 960 x 400 to 560.
4. Check it with diagram-design's own tools:
   `python3 <diagram-design repo>/scripts/verify-geometry.py fig.html` and
   `python3 <diagram-design skill>/scripts/self_check.py fig.html`.
5. Embed it: `python3 scripts/embed_figure.py fig.html figures/<id>.html
   --caption "…"` (uses diagram-design's `export_svg.py`: scoped styles,
   prefixed ids), then `<!-- @include figures/<id>.html -->`.

`examples/figures-src/mig-architecture.html` is a worked example (an
architecture of two shared constraints, in French) and
`examples/migration-review.src.html` slide 10 shows it embedded.

## 7. Figures inside 16:9 slides

- A slide figure gets a **height budget**: `--fig-h` on the slide (default
  30% of the slide width). The figure keeps its ratio inside it. Raise the
  budget for a figure-only slide, lower it when the slide also has a lede.
- Prefer wide, short drawings in slides (flows of 3 to 5 steps, slide-band
  architectures); a tall drawing shrinks its text.
- A wide figure stays wide inside a slide (the tall twin is only for phones).
- One figure per slide. Two figures that must be compared go in **tabs**
  (`[data-tabs]`, before / after), not side by side.
- A figure with more than 4 steps worth explaining becomes a **click-through**
  (`[data-walk]`): elements carry `data-at="n"`, an `ol.walk-steps` holds one
  sentence per step, the arrows light one step at a time. The engine adds
  `data-at` from a step's `"at": "2"` in the spec.
- After building, the runtime outlines any slide taller than 16:9 in red and
  logs it: fix by cutting, never by shrinking type.

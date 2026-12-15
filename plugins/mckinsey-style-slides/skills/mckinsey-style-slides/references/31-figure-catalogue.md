# The figure catalogue: every type, by the reader's question

Merged from the reference guide, the Product X experience report (deck, report and
story brief), the storyteller kit's product pages and the architecture atlas
(its figures, its guide and its map). Pick the row whose question is the
reader's question at this sheet; the engine column says how to draw it.

Engines: **D** `scripts/diagram.py` (JSON) · **K** `scripts/figkit.py` (Python,
`32-figure-kit.md`) · **DD** diagram-design in the brand profile · **H** HTML
components (`60-components.md`) · **M** the explorable map (`34-maps.md`) ·
**MM** Mermaid in a Markdown document (`35-doc-figures.md`). Interaction names
refer to `33-interactive-figures.md`.

## 1. Order and process

| Type | The reader asks | Encoding | Engine | Interaction that fits | Example |
|---|---|---|---|---|---|
| Flow | In what order does it happen? | boxes by actor, arrows, gate badges | D `flow` | steps | `examples/migration-review.html` |
| Gate chain with brackets | Which checks pass, and which one does nobody run? | ✓ green / ✕ red boxes; brackets under groups: measured vs not measured; a teal case line | K `node` + `bracket` + `chip` | steps | `figures/kit-gates.html` |
| Method spine with decisions | How does the method run, where does a person decide, where do you go back? | phase boxes, a decision diamond, YES green, NO dashed back; the last phase pulses | K `diamond` + `arrow` | steps in build mode | `figures/kit-method.html` |
| Decision gauntlet | Should we build this at all, and if not, what instead? | a vertical chain of diamonds; each NO exits right to a "simpler alternative" box | K `diamond` | none | storyteller kit framework page |
| Classification tree | What kind of unit is this, and what does it return? | one test, typed outcome cards with their returns | D `tree` (depth ≤ 3) or K | none | framework page |
| Cycle | Does it repeat, where does it restart? | stages on a ring, gates on arcs, an inner loop | D `cycle` | none | atlas `sdlc-loop` |
| Staged flow in columns | From many entries, through one core, to a few exits: what reaches the core today? | column zones = stages; accent = runs today; gates as person nodes | K `zone` + `node` | views (today / target) | atlas `ways-in-out`, `pr-to-deploy` |
| Chain with slots | What is fixed in every repetition, what varies per instance? | a fixed accent chain; dashed SLOT boxes under the parts that vary; green chips for one worked instance | K | layers (the instance) | atlas `loop-slots` |
| Control loop | What happens in one step, and how is the next move decided? | a program box with a decide diamond and labelled exits | MM `flowchart` or K | none | atlas FACTORY-ARCHITECTURE |
| Gate pipeline with feedback | Cheapest checks first; where do failures return? | solid forward, dotted labelled returns | MM or K | steps | atlas FACTORY-ARCHITECTURE |
| Retrieve, answer, reflect loop | What decides the path: a floor, a retry, an exit? | parallel lanes fused, a floor with a fixed exit, a reflect diamond looping back, max 2 | K | steps | tech-architecture page |

## 2. Who does what

| Type | The reader asks | Encoding | Engine | Interaction | Example |
|---|---|---|---|---|---|
| Swimlanes | Who does what, in what order? | one band per actor, steps left to right | D `lanes` | none | atlas `journey` |
| Time-down lane sequence | Over time, who does what, what runs today, where does it wait? | lanes = actors, one row per step, numbers = today, TO BUILD red dashed, LATER grey; WAIT chip, LOOP self-arrow, GATE ring | K `lanes` | tabs for 3 to 4 flows | `figures/kit-lanes.html`; atlas `flow-*` |
| Message contract sequence | What passes between stations, in what shape? | participants, numbered messages, alt / else | MM `sequenceDiagram` or DD sequence | none | atlas FACTORY-ARCHITECTURE |
| Principle strip (three-up) | Which three roles split the responsibility? | three wide boxes, one chip under each | K or H actor cards | none | atlas `read-write-approve` |
| Variant swimlane matrix | Same outcome, N variants: what differs at each fixed stage? | one row per variant, fixed column heads, verdict on the loop cell | K | none | atlas `four-starts` |

## 3. Structure and architecture

| Type | The reader asks | Encoding | Engine | Interaction | Example |
|---|---|---|---|---|---|
| Architecture with a numbered path | What are the parts of one run, in order, what runs today, what is to build, what is later? | an outer zone = the run; boxes by kind; blue numbers in order; focal agent with a 2.5px blue stroke; TO BUILD and LATER pills; uppercase verb labels on arrows | K | steps, views today / target, layers (controls), detail, focus, narrow | `figures/kit-architecture.html`; atlas `solution-architecture` |
| Zoned architecture | What are the blocks and what passes between them? | zones by role; labelled interactions; `store` for state; a red zone for what is lost | K or DD architecture | focus | atlas `factory-design`; `figures-src/mig-architecture.html` |
| Two-environment contrast | Where does X work and where is it blocked? | two equal zones, same row slots, RUNS / BLOCKED | K | views | atlas `github-instances` |
| Anatomy (nested boundaries) | What is inside the boundary, and where does the call leave it? | outer zone ⊃ inner zone; the leaving arrow is `link` when native, red dashed WORKAROUND otherwise; limit chips | K | layers | atlas `ghaw-anatomy`, `openshift-langgraph` |
| Nested levels (clocks) | Which loop owns which timescale? | concentric zones per level, a limit chip per clock | K | detail | atlas `orchestration-levels` |
| Fan-out routes / fan-in | Every way one source reaches a target, and which is blocked | elbow arrows fan out to mechanisms, then merge; blocked = gap with a red dashed arrow | K | focus | atlas `jira-paths`, `model-routes` |
| Typed connections | Which kinds of channel connect the tools? | arrows labelled with a numbered pattern (1 EVENT, 2 MCP, …) | K | layers (one per pattern) | atlas `integration-patterns` |
| Repository containment | What is in the repo, what is read-only, how does it run? | outer dashed repo; grey read-only folders; an inner new project; profile cards | K or DD nested | none | Product X deck |
| Scope by containment | What can one actor see, and what stays invisible? | nested containers; invisible siblings greyed | K or DD nested | focus | tech-architecture page |
| Small core in a big platform | How small is the AI part compared with what surrounds it? | a dashed platform container; the agent as one small node; share pills | K | none | framework page |
| Layered input stack | What goes into one call, in which layers? | bands FIXED / TEMPLATE / UPSTREAM / EVIDENCE merging into one assembly | D `stack` or K | layers | tech-architecture page |
| Stack | What relies on what? | layers | D `stack` | none | `examples/decision-demo.html` |
| Hub | What belongs to this thing? | centre + satellites | D `hub` | none | built-in gallery |
| Anatomy with callouts | What is this one object made of? | a central card with leader lines to labelled callouts | K | focus | product-vision page |
| Homes / containment (doc) | Where does each kind of thing live? | subgraphs by lifetime; a red dashed NOT node | MM | none | atlas FACTORY-ARCHITECTURE |
| State machine | Every state, wait, loop counter and exit | states, labelled transitions, notes | MM `stateDiagram-v2` or DD state | none | atlas FACTORY-ARCHITECTURE |

## 4. Comparison and choice

| Type | The reader asks | Encoding | Engine | Interaction | Example |
|---|---|---|---|---|---|
| Criteria scoring matrix | Which candidate meets every criterion? | ✓ ~ ✕ tiles; criteria in groups (jobs, conditions); the recommended row framed in blue | K `matrix(best=)` | none | `figures/kit-matrix.html`; atlas `what-owns-the-loop` |
| Verdict / comparison table | Options side by side, with our verdict and why | `table.compare`, `.pill` verdicts, `.mk` marks, the chosen column in blue | H | links to the map | atlas guide; map Compare view |
| Taxonomy columns with verdicts | Every option, classified by one dimension, with our verdict | column zones = classes; stacked nodes; CHOSEN / OPTION / LATER / NOT NEEDED pills | K `node(verdict=)` | focus | atlas `harness-types` |
| 2 × 2 with bubbles | Which first? | effort × impact; radius = a third metric; at most ~6; one quadrant tinted; direct labels | K `bubbles` (or D `matrix` without size) | none | `figures/kit-bubbles.html` |
| Choice points with a room column | For each choice: default, options, what would change it, what the room says | a table with an input column | H `.choices` | inputs kept | `examples/studio-tour.html` |
| Composer | Does the flow I propose exist, what does it need, what is closest? | three selects → a verdict card with a chain, needs and the closest routes | H `[data-composer]` | live | `examples/studio-tour.html` |
| Comparison on the map | Same as the table, then where each sits | the map's Compare view, then "Show these on the map" with verdict pills | M | full | `examples/map-demo` |

## 5. Quantity and change

| Type | The reader asks | Encoding | Engine | Interaction | Example |
|---|---|---|---|---|---|
| Bars | How much, compared with what? | up to 8 bars | D `bars` | none | built-in gallery |
| Threshold bars with a target | How far is each from the bar? | red < 50, amber < 80, green above; the target row navy | K `bars` | none | `figures/kit-bars.html` |
| Waterfall bridge | What drove the change from A to B? | start and end navy, drivers floating, green good / red bad, causal order, a value on every bar | K `waterfall(better=)` | steps (one driver at a time) | `figures/kit-waterfall.html` |
| Log-scale ruler | How do limits compare, within one kind? | bars on a log axis 10 s to 60 days; dashed = default you can change; "no limit →" teal | K `ruler` | none | `figures/kit-ruler.html`; atlas `limits-ruler` |
| Funnel | How many make it through? | narrowing stages with counts | D `funnel` | none | built-in gallery |
| Crossover share curve | How does new vs inherited effort change as cases accumulate? | two complementary lines labelled at their ends | DD line | none | framework page |
| Budget block | How is a fixed budget divided? | proportional spans in one row | MM `block-beta` or H | none | atlas FACTORY-ARCHITECTURE |
| Score roll-up | How do item scores roll up to one verdict? | criterion bars → section bars → a score pill → decision chips | K | steps | product-vision page |
| Key numbers | What are the key numbers? | 3 to 5 big values, each with a meaning and a source; bad news in red | H `.facts` + count-up | count-up | `examples/migration-review.html` |

## 6. Time and order

| Type | The reader asks | Encoding | Engine | Interaction | Example |
|---|---|---|---|---|---|
| Timeline | When did it happen, how long did it take? | a real time axis | D `timeline` | none | built-in gallery |
| Milestones (order only) | In what order did it happen, what is still open? | equal spacing; navy done, pulsing now, amber open, red dashed abandoned start; a lesson under each stop | K `milestones(lessons=)` | none | `figures/kit-milestones.html` |
| Roadmap in steps | What do we deliver in each step, what must be decided first? | column zones per step with duration; deliverables by kind; amber decision chips | K | views (per step) | atlas `roadmap` |
| Failure and recovery timeline | What happens when it fails mid-way, and how does it recover? | events on a line; the failure dot larger; retries → dead letter | K or DD sequence | steps | tech-architecture page |
| Gantt | How is the work planned over time? | bars on a calendar | DD gantt | none | — |

## 7. Coverage and gaps

| Type | The reader asks | Encoding | Engine | Interaction | Example |
|---|---|---|---|---|---|
| Coverage heatmap | Where do the holes line up, rows × parts? | tiles G runs / A to set up / R to build / N not needed, with a word | K `matrix` | none | `figures/kit-coverage.html`; atlas `coverage-matrix` |
| Coverage on the map | Which values does nothing cover? | boxes × the values of any dimension; an empty column = a gap | M Coverage | full | `examples/map-demo` |
| Grouped catalogue | Every route from each source: verdict, mechanism, actor, landing | grouped rows with pills, cut text | K + `raw` or H table | none | atlas `every-way-in` |
| Ladder | All end states, lightest to heaviest, and which are gates | numbered rows; gate rows banded blue | K or H | none | atlas `every-way-out` |
| Status-tagged reserves | What is not proven yet, and what kind of gap is each? | a label, a coloured status chip, one sentence | H `dl.reserves` | none | `examples/migration-review.html` |

## 8. Before and after, and position among many

| Type | The reader asks | Encoding | Engine | Interaction | Example |
|---|---|---|---|---|---|
| Before / after, both in sight | How different is the new one? | two panels with the same values; the chosen full, the other dimmed | H `[data-compare]` | compare | `examples/studio-tour.html` |
| Stacked A/B pipelines | What changes when a readable artefact sits in between? | two pipelines in one frame, a trust boundary, a checkpoint pill above | K | views | Product X deck |
| Convergence and one divergence | Do independent sources agree, and where exactly do they differ? | a row of shared steps, verdict under each; one fork into two branch panels | K | focus | Product X deck |
| Drift with a governed toggle | How does a small early difference compound, and what does governance do? | two runs either side of an intended spine; Δ pills; a cone | K (two views) | views | product-vision page |
| Unit grid with a linked profile | Where does one case sit among ~100, and what drives the difference? | one square per unit; tone = class; the real case ringed; a profile panel | K `unit_grid` + details | detail on demand | `figures/kit-units.html` |
| Screen-flow map with preview | Which screen leads to which, and what does each look like? | wireframe thumbnails positioned on edges labelled by condition; a preview slot above | K + details (or H) | detail on demand | Product X deck |
| Chevron stepper with a drawer | What does each step involve and produce? | chevrons; the selected one opens a drawer: owner, detail, output, trap | K + details | detail on demand (click) | framework page |

## 9. The whole system

| Type | The reader asks | Encoding | Engine | Interaction | Example |
|---|---|---|---|---|---|
| Multi-dimension map | Phase by phase, which piece in each role, on which platform; what runs today, what is missing? | any two dimensions as axes; boxes by kind, status by border; nested boxes; numbered paths with three marks | M | pivot, filter, paths, focus with the run-time chain, compare, coverage, links, search, deep links | `examples/map-demo` |
| Interaction matrix | Who can talk to whom, and how? | rows act on columns; a glyph per relation type | M Links, or H `table.mx` | links into the map | atlas `interaction-matrix` |
| Map-reading schematic | How do I read the companion map? | a mini grid with one path, one later, one to-build | K | none | atlas `map-reading` |

## 10. Not drawn on purpose

Live simulations (a worker pool draining a queue, a DAG run with pruning and
checkpoint-resume) teach well in a product page but cost more than a deck can
carry. In a deck, use a stepped figure in build mode, or views for the two
states, and link to the live page if one exists.

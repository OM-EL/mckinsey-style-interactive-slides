# What the reference deck taught us

The reference is a 1.4 MB single HTML file: an interactive, step-by-step
hands-on guide for a software-delivery workshop ("the hands-on, step by step").
It looks like a deck of paper sheets on a dotted desk. Only one sheet shows at a
time; a map on the left and a bar on top keep the reader oriented; it prints as
an A4 workbook with a signature page. This file records what it is made of and,
more importantly, why each piece is there, so you can reuse the reasoning
rather than copy the surface.

## 1. Inventory

| Thing | Count | Role |
|---|---|---|
| Sheets ("screens") | 20 | 6 document sheets + 14 step sheets, shown one at a time |
| Parts | 2 | one story each (a feature request; a production incident) |
| Moves | 60 | 32 do, 20 look/read, 4 try-this experiments, 4 gates |
| Hints | 140 | 2 to 3 per move: nudge, exact text, answers |
| Copy-ready commands | 105 | with the reader's own values filled in |
| "Compare with our run" | 98 | real captured output, varying values marked |
| "If it goes differently" | 52 boxes, 106 cases | observed failure modes and what to do |
| Facilitator notes | 35 | hidden until "open all hints" or print |
| Wait clocks | 9 | at every wait of 2 minutes or more |
| Rhythm strips | 11 | your hands vs machine time, per step |
| Takeaway strips | 14 | "where the chain stands after this step" |
| Reader values | 6 | slug, two signatures, date, branch, folder |
| Checkpoints | 21 | 17 ticks + 4 signed gates |

It was saved from the browser in "open all hints" mode, so the file on disk
carries runtime residue (`data-all-open`, `data-was-hidden`, `data-was-closed`,
absolute `file://` hrefs). A clean source has hints `hidden`, moves closed, and
`#id` links. Our kit authors the clean form.

## 2. The macro structure

```
Cover: "The idea in one minute"      promise, numbers, the one sentence, the loop figure, the actors
How to use this guide                 the reading contract: what each control and label means
Part opener (inside the first step)  the part's story, its stages highlighted, its steps as a track
  Step 0 … Step 8                     one idea each, a ladder of moves
Reference interlude                  "Reading the screen": placed exactly where the reader first needs it
Part opener 2 … steps
Closing                               what you have seen / what is NOT guaranteed (with evidence) / what was left out / start over / what it was tested on
Glossary                              every term, one sentence each, grouped
Signature sheet (print only)          the decisions, with blank lines to sign by hand
```

Patterns worth keeping:

- **Bookends.** The cover's "keep one sentence in mind" is the last line of the
  closing. Each step opens with "Why this step" and closes with "Take this with
  you", which restates the same idea as a sentence the reader can repeat.
- **Trust before magic.** The first two steps involve no AI at all. They show
  that the controls are ordinary, tested code. Only then does the AI arrive.
  Generalised: show the solid ground before the impressive part.
- **Concept at the moment of need.** Terms are defined inline the first time
  they matter ("A hook is a small program that…"), and the reference interlude
  sits right after the step where the screen first gets confusing, not at the
  start.
- **Two stories, one loop.** Part 5 walks a request from idea to code, Part 6
  walks a signal from production back to a fix. Same loop, entered from two
  sides. A second pass through the same structure, from a different angle,
  consolidates it.
- **Honesty layer.** The closing has a table "what the kit does not guarantee,
  and what was seen", with step references. The deck's credibility comes from
  this table.

## 3. The sheet anatomy

A step sheet is a 4-column grid: gutter (the big number or a move letter) |
body | gap | margin. The margin column carries metadata (time to allow, how we
know, where you are in the loop, where you type, who you are). The body carries
the story. This separation lets a reader skim the margin for orientation and
read the body for meaning.

Step head, in order: big serif number; eyebrow (part · story · step); title
(a verb phrase, often with the command in code style); chips (the actors and
tools involved, coloured by actor); "Why this step" (3 to 6 sentences: where we
are, the problem, the concept, your role); the rhythm strip; the margin card.

Move, in order: letter disc; tab (Your move / Look / Try this / Gate n); title
(imperative, at most 7 words); where + who you are; the task (what to achieve
and why, never the keystrokes); the hint ladder; who does what; while you wait;
compare with our run; if it goes differently; facilitator note; footer button.

Step end: "Take this with you" (1 to 3 sentences), the chain strip (where the
whole process stands now), "Next: step n, title".

## 4. The interaction model

- **One sheet at a time** (`data-flow`): arrows and links move between sheets;
  the URL hash is the bookmark; the page title follows.
- **One move open at a time** within a sheet; "Done, next move" closes it and
  opens the next one; "Unfold all" (U key) releases the constraint.
- **Hint ladder**: hints are hidden; a pill button reveals the next one
  (H key). Try first, the answer is one click away. Print shows all hints.
- **Values**: the reader types a value once (in the map or at the point of
  need); every command that contains it is filled in, validated with a rule and
  a plain message; the copy button refuses until the value is valid and points
  to the field.
- **Gates**: a decision is recorded with a stamp button; it refuses until the
  values are there; the stamp lands with an ink-texture animation and shows the
  reader's signature; the rail, bar, figures and the signature ledger all
  update.
- **Waits**: a clock you can start beside "our" time, with a timeline of what
  happened at each minute in the reference run.
- **Persistence**: ticks, values, timers and done moves live in localStorage,
  synchronised across tabs. "Clear my ticks and values" resets.
- **Print**: an A4 workbook with all hints open, form lines to fill by hand,
  page footer and page numbers, a signature sheet.

## 5. The visual language (and what we changed for Company X)

The reference uses a warm paper-on-desk look, a clay accent for the AI actor,
a muted blue for the person who decides, and black for plain code; hand-drawn
SVG loops with a roughness filter; dark film bands for part openers.

What we kept as principles: one colour per actor, used identically in chips,
glyphs, figures and labels; colour only for meaning; serif for voice and
headlines, sans for UI and reading, mono for anything typed or printed by a
machine; small-caps labels as signposts; generous margins; a quiet paper ground.

What we dropped after testing it in the Company X palette: saturated full-bleed bands
(Electric Blue at full strength behind small text is hard to read and fights every
other colour); the roughness filter on diagrams (it blurs small text);
warm-orange accents next to Electric Blue (they vibrate); the one loop diagram used
on every sheet (it forced every subject into a cycle). In their place: pale
tint grounds, Cyan as the single analogous accent, a diagram engine with ten
types chosen per question, and a "where you are" line instead of a mini loop.

## 6. What was specific to that guide (do not copy blindly)

- The six-stage software loop and its six numbered gates.
- Terminals 1 to 3, "Claude Code", the slash commands, the git vocabulary.
- "Our run" as a single recorded run. Your evidence may be a pilot, a
  measurement or a document; name it accordingly.
- Wait clocks and rhythm strips: they exist because the AI took minutes per
  step. A deck without waits has no clocks.
- The gate stamp: it exists because a named person's decision is the point
  of the subject. Use it only when a real decision with a real owner exists.

## 7. The second reference: an experience report (Product X)

The Product X material (not shipped with the plugin) was a real experience report on an AI-assisted
migration: a story brief, a long-form deck and a report version, both in
French. What it added to the method, now in `25-story-brief.md` and in
`examples/migration-review.src.html`:

- **A brief before the deck**: form, goal type, audience and decision,
  governing thought, SCQA, arc, named threads, action titles, a self-critique
  grade and a list of what is still open. The story is approved before it
  is styled.
- **Rule and instance, kept apart**: the generic method in blue/ink, the
  concrete case in teal prefixed "Product X :". The method can be criticised
  without knowing the case; the case proves the method is real.
- **One recurring concrete instance** (the cash-deposit flow) that comes
  back across threads.
- **Evidence with its weakness attached**: preprint vs peer-reviewed, vendor
  content, second-hand figures withdrawn, "an estimate, not a measure".
- **Limits as a first-class section** ("cinq réserves"), each with a status,
  stated once and completely, and the decision sized to them (a pilot).
- **Interactive set-pieces** where they carry meaning: a before/after toggle
  between the failing and the working approach, a figure to click through, a
  screen map with previews, a grid of squares to click.
- **Action titles** in the report version: reading the titles alone gives the
  argument.

The original deck used a bright system palette (cyan, emerald, red) and
system fonts; the example re-tells it in the Company X identity and as 16:9 slides.

## 8. The third and fourth references: the atlas and the storyteller kit

The **architecture atlas** (a guide, a figure set and an interactive map built
with this method) added:
- a figure kit in Python (`scripts/figkit.py`, `32-figure-kit.md`) for
  architecture figures with numbered paths, verdict pills, limit chips and the
  three marks (blue runs today, grey dashed later, red dashed to build);
- about twenty figure types, catalogued in `31-figure-catalogue.md`;
- the group-discussion archetype (archetype I in `20-storyline.md`) and its
  pieces: agenda, question blocks, choice points with a column for the room,
  the composer, the decision ledger, the parking lot (`60-components.md` §10);
- the explorable map, generalised here into `scripts/build_map.py` with
  pivoting, coverage, links and every state in the URL (`34-maps.md`);
- Mermaid with Company X classes for figures in Markdown documents (`35-doc-figures.md`).

The **Product X deck, report and the storyteller kit's product pages** added the interactive
patterns the reference guide lacked: click to enlarge, a before / after that
keeps both sides in sight, detail on hover or selection (a screen-flow map, a
unit grid with a profile, a chevron stepper), flow dots and pulses with a
meaning; and the figure types gate chain with brackets, method spine with
decisions, convergence and divergence, milestones with lessons, waterfall,
2 × 2 with bubbles, threshold bars (`33-interactive-figures.md`). From the
storyteller kit came MECE support, compare and defer, owner-dated closes and
the list of wording and structure tells (`25-story-brief.md`, `40-voice.md`).

Where the storyteller's visual builder disagrees with this method (a figure on
every sheet, no serif, small in-figure text, drop shadows, desktop only), this
method wins: most sheets need no figure, Publico and Source Serif stay, the
type floor stays, no shadows, and every figure reads on a phone.


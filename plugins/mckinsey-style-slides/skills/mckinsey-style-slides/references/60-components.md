# Components: use when, and the markup

Every component is optional. Pick from the outline, never "because it exists".
Full working markup of the hands-on components is in
`examples/claims-demo.src.html`; document-sheet components are in
`examples/decision-demo.src.html`. Copy from there and change the words.

## 0. Page shell (always)

`templates/deck.src.html` has it: fonts, `<!-- @css -->`, the ink filter for
stamps, the top bar (`header.flowbar[data-flow-bar]`), the rail
(`aside.rail[data-flow-rail]`), `main#main`, the `hg-vars` JSON, `<!-- @js -->`.

- **Top bar chain** (`ol[data-flow-chain="<part>"]`): only when the subject
  has a chain of artifacts or stages worth tracking. One chain per part; the
  runtime shows the chain of the current sheet's `data-part`.
  `li[data-chain=artifact][data-map=<sheet id>]` and
  `li[data-chain=gate][data-map-gate=<n>]`.
- **Rail**: kicker, title, tally (`[data-progress-text]`, only if there are
  checkpoints), one `nav` per part with `ol.route > li[data-map=<id>]`.
  Steps get a number `.stn`, documents get `li.g` (a dot). `.tags` holds
  `.gdot[data-map-gate]` and `.mins` (`.long` when it includes a wait).
  `ol.railmoves[data-flow-moves=<step id>]` lists the moves of a step.
  "My values" and "Open all hints" only if the deck uses values and hints.

## 1. Sheets

| Sheet | Element | Use when |
|---|---|---|
| Cover | `section.sheet.cover[data-section]` | always |
| Document sheet | `section.sheet.gdoc[data-section]` | explainers, decisions, reports, how-to-use, closing, glossary |
| Part opener | `.partcard` as the first child of the part's first sheet, or `section.sheet.gdoc.partopen` | the deck has 2+ parts |
| Step sheet | `article.sheet.step[data-step]` | hands-on: the reader does things in moves |

Required on every sheet: `id`, `data-flow-name` (title shown in the bar),
`data-flow-label` (e.g. "Part 1 · step 2", empty for documents),
`data-part` (which chain to show). On steps add `style="--sn:'2'"` so print
prefixes move letters with the step number.

Rows inside a sheet: `div.row.gblk > div.gut + div.body` (body column), add
`.wide` to span into the margin, `aside.note` as a third child for a margin
note. Head row: `div.row.head`.

## 2. Document-sheet pieces

- `p.kick` (where in the deck, with the electric-blue slash) → `h2.title` (a claim) →
  `p.lede` → evidence → takeaway `p.take`.
- **Facts row** (cover, results): `div.facts > div > b + span`, exactly 3.
- **Motto** (cover): `aside.note.motto > span.nlab + p + p` (second line
  italic blue) + optional `svg.swash`, optional `svg.stamp.coverstamp`.
- **Actor cards**: `div.actors > div.actor.person|agent|code > h4 > i.gl.<kind>`.
  Use once, early, when the deck has 2 to 3 actor kinds.
- **Definition list**: `dl.deflist > div > dt + dd` (glossary, "what you have
  seen", how-to-use).
- **Limits table**: `table` with What / What was seen / Where. Closing sheet.
- **Compare table**: `table` with options as columns and criteria as rows; mark
  the recommended column with `class="rec"` on its `th`/`td`.
- **Ledger of decisions**: `table.ledger` rows `tr[data-map-gate]`, a `.gd`
  number, `.d` decision, `.sig > i + span.by > @<span data-value-show=…>`.
  Signed rows fill in automatically.
- **Figure**: `<!-- @include figures/<id>.html -->` (see 30-figures.md).

## 3. Step-sheet pieces (hands-on)

- **Head**: `header.row.head > .gut > span.bignum` + `.body > p.eyebrow >
  span*3`, `h2.title`, `div.chips > span.chip.agent|code|person`, `div.why >
  h3.lab + p`, optional `div.striprow` (rhythm) + `aside.note.fieldcard`
  (Allow, `details.basis` How we know, `div.here` Where you are).
- **Rhythm strip**: `div[data-flow-strip][style="--t:<total s>"] >
  i[data-who=you] > span` (fixed width) and `i[data-who=claude][style="--s:<s>"]`
  (proportional). Only when machine time is a real part of the experience.
- **Move list**: `div.row.chiprow` with `nav.movelist[data-flow-chips]` and
  the `.steptools` (Short path if optional moves exist; Unfold all).
- **Moves**: `div.moves > details.move.k-<kind>[data-move=<id>][id][data-kind]`;
  `summary.move-head` (letter, tab, title, state, chevron, meta with where/as);
  `div.move-body`. See section 4.
- **Takeaway**: `footer.row.finale-row > .gut(flag icon) + .body > div.finale
  > h3.lab + p.take + ol.progress-chain + p.nextlink`.

## 4. Inside a move

| Piece | Markup | Use when |
|---|---|---|
| Task | `div.sub.first > .subbody > div.task.<kind> > div.task-in > p.more` | always |
| Hint ladder | `div.flaps[data-hints] > div.flap[style=order:2k] > p.flap-head + div.flap-body[data-hint][data-hint-ask][hidden]`, then `button.flap-open[data-hint-next][hidden]` | the reader should try first |
| Copy block | `figure.paste.terminal|claude|browser > figcaption(span + button.copy[data-copy=<id>]) + pre > code[data-cmd=<id>]` | exact text to type or paste |
| Value in a command | `span.tk > span.v[data-v=<key>][data-ph="<key>"]` | the reader's own value goes in it |
| Keys | `p.keys > kbd + span + kbd` | keyboard sequence |
| Clicks | `ol.clickpath > li > code` | a path through a UI |
| Answers | `table.ans` (Asked / Picked) | the tool asks the reader questions |
| Who does what | `div.sub > .subbody > h4.lab + ol.stave(.l4) > li.stave-h + li > span.cols.c<lane> > b.gl.<kind>` + `span.tx > em.<kind>` | 2+ actors act in this move |
| While you wait | `aside.wait[data-flow-wait=<move id>][data-ref=<s>]` with h5, dial, `.wait-text`, optional timeline figure | a wait of 1 min or more |
| Compare | `details.fold.compare > summary + div.fold-body > figure.see > div.see-main > figcaption + div.screen.claude|code|terminal|refuse` (or `div.paper`, `div.browser`) + `p.note.subnote` | real captured output exists |
| Run values | `span.rv[data-v=<key>][data-run=<value seen>]` | a value differs on the reader's screen |
| Trouble | `div.sub.trapsub > h4.lab + div.trouble > details.tr > summary + div.tr-body` | an observed failure mode |
| Facilitator | `div.sub.leadsub.only-all > div.leadnote` | notes for whoever runs the session |
| Write-in | `div.writein > div.field[data-field]` | the reader must record a value here |
| Footer | `div.sub.footsub > .subbody > div.mfoot[data-flow-foot] > [label.tick.check] + div.footbtns > [button.skipbtn] + button.donebtn[data-flow-done]` | every non-gate move |
| Checkpoint | `label.tick.check > input[data-check=<id>] + svg.tickbox + span > small + text` | a state the reader must reach |

## 5. Gate (a person decides)

Only when a named role makes a real decision. Markup (see the demo, move c):
`div.sub.widesub.first > .subbody > div.gate > div.gate-in >`
`p.gate-kick` (Gate n of m · a person decides, and signs) ·
`div.stampslot > div.ghost + svg.stamp` (role on the top arc, "GATE n OF m"
on the bottom, `@<tspan data-value-show=<signature key>>`) ·
`dl` (Who signs, The question `dd.q`, Your move, Where, You are) ·
`div.signrow > div.field*` · `div.task > div.flaps` ·
`div.gate-foot[data-flow-foot] > label.stampbtn.check > input[data-check=<move id>][data-gate=<n>] + span`.
The stamp refuses while a copy button in the move still needs a value.

## 6. Values the reader types once

Declare each in the `hg-vars` JSON:
`{"claim":{"label":"the claim number","ph":"<claim>","rule":"^MC-\\d{6}$","why":"Write it as MC- and six digits.","strip":"^@","shell":false}}`
- `rule` validates, `why` is the message shown, `strip` removes a pattern
  before storing (e.g. a leading @), `shell` escapes it for a shell command.
- Fields: `div.field[data-field=<key>] > label > span.flab + span.inkline >
  input[data-value-input=<key>] + button.clear[data-value-clear]`, then
  `span.fmsg[data-value-msg][hidden]`, optional
  `button.suggest[data-value-suggest=<key>]` (fills today's UTC date),
  `p.how`. Add `.small` in the rail, `.sigfield` + `input.sig` for a signature.

## 7. Choosing components by archetype

| Archetype | Typical components |
|---|---|
| A. Hands-on | everything in sections 3 to 6, as the subject needs |
| B. Explainer | cover, document sheets, figures, actor cards, deflist, takeaways |
| C. Decision | cover with the recommendation, facts row, compare table or matrix, flow, limits table, ledger + one gate for the ask |
| D. Operating model | cycle or flow, lanes, stack, tree, deflist |
| E. Onboarding | map-heavy rail, a short hands-on part, trouble boxes as FAQ, glossary |
| F. Review | timeline, tree, stack, limits table |
| G. Results | facts row, bars, funnel, compare table, limits |

## 8. Slides (16:9), only on explicit request

Not part of the default output and not used by any example. Kept so that a
user who explicitly asks for 16:9 slides can get them. The pieces below
(evidence cards, columns, limits, tabs, click-throughs) also work inside guide
sheets, as `examples/migration-review.src.html` shows. A slide is a sheet like any other: it sits in the flow,
has an `id`, a `data-flow-name`, a place in the rail, and arrows move to it.

```html
<section class="sheet slide [s-title-slide|s-statement|s-section|s-split]" data-section id="s04"
         data-flow-label="" data-flow-name="Short name for the bar" data-part="" style="--fig-h:28cqw">
  <div class="s-in">
    <header class="s-head"><p class="s-kick">Thread name</p><h2 class="s-title">The action title, a full sentence</h2></header>
    <div class="s-body"> … one idea … </div>
    <footer class="s-foot"><span class="src">Where every number on this slide comes from.</span><span class="n"></span></footer>
    <aside class="notes">What the speaker says; never shown on the slide (N in present mode, printed under the slide).</aside>
  </div>
</section>
```

| Piece | Markup | Use when |
|---|---|---|
| Lede | `p.s-lede` | 1 to 3 sentences of context under the title |
| Take-away | `p.s-take` | the "so what", last line of the body |
| Bullets | `ul.s-list > li` | 3 to 5 parallel short points |
| Big numbers | `div.kpis > div > b + span` | 3 to 5 numbers with their one-line meaning |
| Evidence cards | `div.evs > div.ev(.good|.stop|.warn) > b(+small unit) + p + cite` | numbers whose source must sit under them |
| Count-up | `b[data-count="91.2"][data-dec="1"]` | a number worth watching arrive; the written text stays the final value |
| Columns | `div.s-cols[style="--cols:3"] > div(.person|.agent|.code) > h4 + p` | 2 to 4 parallel items |
| Rule and instance | `p.rule-pair > span.generic + span.inst[data-case="Product X"]` | the method, then the concrete case, visibly apart |
| Case tag | `span.case-tag` / `span.case-tag.generic` | label a slide as "case" or "generic method" |
| Limits | `dl.reserves > div > dt + dd > span.status.(pending|open|risk|estimate|done)` | what is not proven, each with a status |
| Decision | `div.ask > dl.ask-in > dt + dd(.q)` | the ask: who decides, the question, what a yes starts, what a no means |
| Chapter number | `span.ghost-num` in an `.s-section` slide | a new thread starts |
| Reveal order | `data-build="1"` … on any element | the order of arrival is the argument (present mode only) |
| Before / after | `div[data-tabs] > div[role=tablist] > button[role=tab][aria-controls]` + `div[role=tabpanel][id]` | two states of the same thing, one at a time |
| Click-through | `div[data-walk="intro text"] > figure + ol.walk-steps > li` (one per step; figure elements carry `data-at`) | a figure explained step by step |
| Expandable card | `details.card > summary + div` | optional detail the audience may ask for (prefer notes in slides) |

Reading view vs present view: on screen and in print a slide reads as an
editorial sheet (number in the gutter, source and notes in a margin card,
wide body); press P for the 16:9 frame. Write the source in `.s-foot .src`
and the notes in `aside.notes`: the runtime puts them in the margin for
reading. Do not prefix the source with "Source:" (the margin card adds the label).

Slides and document sheets mix freely in one deck: argue in slides, keep the
reference material (glossary, method detail) in document sheets after them.

## 9. Identity pieces (decks about a brand, a design system or a style decision)

Working markup: `examples/identity-tour.src.html`, slides 7, 9, 10 and 11.

| Piece | Markup | Use when |
|---|---|---|
| Swatches | `div.swatches[style="--cols:5"] > div.sw[style="--c:var(--blue)"] > i + b + code + span` (`i.ramp > u[style="--c:…"]*` for a scale; `.sw.rule` dashed for a restricted colour) | a colour and its role, not just its value |
| Type specimens | `div.specimens > div.specimen > p.spec-sample.serif|sans|mono + div.spec-meta > b + text` | a typeface shown at work, with its job |
| Page miniatures | `div.mocks > div.mock.loud|quiet > div.mock-band(small, strong, p) + div.mock-body(.mock-tags, .mock-row, .mock-line)` + `p.mock-cap` | two treatments of the same page, usually in tabs |
| 2 x 2 in HTML | `div.quad2` > empty span, two `span.hx`, then per row `span.hy` + two `div.q(.hi) > h5 + p` | a positioning inside a slide, where a matrix figure would shrink its text |

## 10. Workshop and decision pieces (a room decides; archetype I)

From the architecture atlas guide. Styles in `assets/studio-deck.css` (the workshop
section), behaviour in `assets/studio-workshop.js`. Full markup in
`examples/studio-tour.src.html` (sheets 07 and 08).

| Piece | Markup | Use when |
|---|---|---|
| Agenda | `<div class="agenda"><span><b>Present</b>3 min</span>…</div>` | every sheet of a timed discussion |
| Question block | `<div class="forgroup"><p class="q">question?</p><p class="d"><b>Our default:</b> …</p></div>` | the question the room settles on this sheet, with our default |
| Choice points | `<table class="compare tight choices" data-ledger="choices">`, last column `<td class="room"><input data-key="c1" placeholder="default"></td>` | several choices, each with a default, options, and what would change it |
| Decision ledger | `<table class="compare tight ledger" data-ledger="decisions">`, Taken / Owner / By when as `<input data-key="…">` | the closing sheet: who decided what, by when |
| Parking lot | `<div class="parking" data-ledger="parking"><p class="gtag">Parking lot</p><textarea data-key="parking"></textarea></div>` | what the room will not settle today |
| Ledger tools | `<p class="ledgertools"><button data-ledger-copy="decisions">Copy as Markdown</button><button data-ledger-print>Print this sheet</button><button data-ledger-clear="decisions">Clear</button></p>` | under every table the room types into |
| Composer | `<div class="compose" data-composer="flows">` with `<select data-field="start">`…, `<div class="verdictcard" data-composer-out="flows">`, rules in `<script type="application/json" data-composer-rules="flows">` | the room proposes a combination: does it exist, what does it need, what is closest |
| Verdict pills | `<span class="pill chosen|option|later|people|no|build|today|decide">` | the verdict on an option, same vocabulary as figures and the map |
| Marks and dots | `<span class="mk y|p|n">`, `<span class="dot ready|partial|missing">` | yes / partly / no in a table; the status of a phase |
| Map links | `<div class="links"><a class="maplink" href="map.html#path/code">…</a></div>` | every sheet that has a view on the map |
| Was / is | `<div class="wasis"><div class="was"><b>Was</b>…</div><div class="is"><b>Is</b>…</div></div>` | a decision that changed, said in two lines |
| Numbered questions | `<ol class="qs"><li>Question<small>why it matters</small></li></ol>` | the questions to ask before deciding |

**Composer rules.** `{"labels": {"ok", "later", "no"}, "rules": [{"when": {field:
value | [values] | "*"}, "verdict": "ok|later|no", "title": "{start} → {agent}",
"chain": [{"cap", "text", "mark": "gap|later"}], "needs": [...], "why": "…",
"link": {"href", "label"}}], "none": {"title", "why"}}`. The first rule that
matches gives the card; otherwise the `none` card, with the closest rules (one
field away) as buttons that apply them. `{field}` in a text is replaced by the
chosen option's label.

**Kept inputs.** Every `[data-key]` is kept in this browser under
`keep.<html[data-keep]>.<key>`: set `data-keep` on `<html>` so two decks never
share notes. Say on the sheet that notes stay in the browser, and copy the
ledger into the minutes before closing.

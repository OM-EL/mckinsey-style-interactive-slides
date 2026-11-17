# Phase 2: shape the storyline

Goal: turn the storymap into an outline, one line per sheet, before writing
any prose. Output: `outline.md` (template in `templates/outline.md`).

## 1. Pick the archetype from the spine and the promise

| Promise (phase 1) | Spine | Archetype | Typical length |
|---|---|---|---|
| the reader can **do** it | process | **A. Hands-on workshop** | cover, how-to-use, 1 sheet per step, closing, glossary |
| the reader can **explain** it | system or process | **B. Explainer** | 8 to 14 sheets |
| the reader can **decide** | argument or comparison | **C. Decision proposal** | 6 to 10 sheets |
| the reader can **run** it | process with roles | **D. Operating model** | 8 to 12 sheets |
| the reader can **find their way** | system, many parts | **E. Onboarding / reference** | map + short sheets + glossary |
| the reader **learns from an event** | story of an event | **F. Review / post-mortem** | 6 to 10 sheets |
| the reader **knows the result** | numbers over time | **G. Results / pilot report** | 5 to 9 sheets |
| the reader **learns from what we did, and decides** | story of a project | **H. Experience report** (retour d'expérience) | 12 to 18 slides |
| the **room decides together** | design space (ways in, ways out, choices) | **I. Group discussion** | 6 to 9 sheets, 60 to 90 minutes |

Decide the **form** too (`25-story-brief.md` section 1). The default is the
guide format of the reference deck for every archetype: document sheets for
what the reader reads, step sheets with moves for what the reader does. Do
not make 16:9 slides unless the user explicitly asks for them.

Mixed subjects are common: a decision deck with one hands-on demo sheet, a
workshop that opens with an explainer part. Pick the dominant archetype for
the order of sheets, and borrow sheet types from the others.

## 2. The archetypes, sheet by sheet

Each line is one sheet: *sheet type: what it must do*.

**A. Hands-on workshop** (the reference deck's own shape)
1. cover: promise, 3 numbers (steps, moves, decisions), the one sentence, the
   spine figure, the actors.
2. how to use: the reading contract (what each label and control means, who
   you play, how long it takes, where you act, what "our run" means).
3. part opener: the story of this part in one sentence, the steps as a track.
4. steps: one per stage of the spine. Inside, 3 to 7 moves.
5. reference interlude: only where the reader first needs it.
6. closing: what you have seen; what is not guaranteed (with evidence); what
   was left out; how to start over; what it was tested on; the one sentence.
7. glossary.

Rules: steps 0 and 1 are setup and solid ground (no magic yet). A step that
contains a real decision ends on its gate. Put an experiment ("Try this:
break it") after the first real use and before the decision, while there is
still something to break.

**B. Explainer**
1. cover: the question the deck answers, the one sentence.
2. the big picture: the spine figure, the actors.
3 to n-2. one sheet per part of the spine, each: claim title, 1 paragraph, 1
   figure or example, a "so what" takeaway.
n-1. what it is not / common misreadings.
n. recap: the one sentence, three takeaways, where to go next; glossary if
   more than 8 terms.

**C. Decision proposal** (answer first)
1. cover: the decision asked, in one sentence, and the recommendation.
2. the recommendation and why, in 3 bullets (the whole deck in one sheet).
3. situation: what is true today, with numbers.
4. complication: what changed, what it costs to do nothing.
5. options: 2 to 4, against the same criteria (matrix or compare table).
6. the recommended option in detail: how it works (flow), who does what.
7. risks and limits: what it does not solve, what we do not know yet.
8. plan and cost: timeline, owners.
9. the ask: the gate. Who decides, the question, what a yes starts, what a no
   means. This is the one place a gate stamp makes sense in a decision deck.

**D. Operating model**
cover; the loop or flow of work (spine figure); the actors and their rights
(lanes, a RACI-like table); one sheet per stage (input, work, output, who
decides, what is checked by rules); controls (stack figure: what holds what);
exceptions and escalation (tree); metrics; glossary.

**E. Onboarding / reference**
cover with a map of everything; "first hour" (a mini hands-on of 3 to 5
moves); one short sheet per area (what it is, when you need it, where it
lives, who owns it); FAQ as "if it goes differently" boxes; glossary.

**F. Review / post-mortem**
cover: what happened in one sentence, impact in numbers; timeline (real
time axis); why (tree of causes, stop at what you can act on); what held and
what did not (stack of controls); what we change (owners, dates); what we
still do not know; the one sentence.

**G. Results / pilot report**
cover: the headline result as a number and a sentence; what we measured and
how (method, sample, period); results (bars, funnel, before/after); what it
means for the reader; limits of the evidence; next steps and the decision
needed, if any.

**H. Experience report** (from the Product X review, `examples/migration-review.src.html`)
1. title: the governing thought as lede; what the deck covers (process, proof, open questions).
2. the numbers at a glance, including the count of limits, at the same rank.
3. situation and complication (statement slide); the question as take-away.
4. what was tried first and why it failed: mechanism (rule) + what was seen (instance) + a figure of the failure.
5. external evidence that the failure is a known pattern, each source once, inline.
6. chapter: the method.
7. the one idea that changes everything, as a before/after toggle.
8. the method step by step (click-through figure), rule and instance on each step.
9 to 10. the concrete detail that a reader would otherwise doubt (the recurring instance; the constraints that carry over).
11. chapter: proof and limits.
12. what runs today, and the cost it avoids.
13. what is not proven yet, each with a status, said once and completely.
14. callback: what already exists that makes the next step cheaper.
15. the decision, sized to the evidence (a pilot, not a rollout), with owner and date to set.

**I. Group discussion (the room decides; from the architecture atlas guide)**
Use it when the answer is not yours to give: the room weighs the options and leaves with decisions.
1. cover: the question in the room's words, the time box, what the room leaves with (the ledger).
2. how we will run it: an agenda per sheet (`.agenda`: Present / Discuss / Decide with minutes), the rule
   that notes stay in this browser, the five-minute read for latecomers.
3. the design space, part 1, every way in: a catalogue figure or table of the routes in, each with its verdict.
4. the design space, part 2, every way out: the exits, lightest to heaviest, gates marked (a ladder).
5. who can talk to whom: an interaction matrix or the map's Links view (`34-maps.md`).
6. the choice points: one row per choice with our default, the options, what would change it and a
   column for the room (`.choices` with `td.room` inputs).
7. try a flow: the composer (pick a start, an agent, an exit: does the flow exist, what does it need).
8. four flows end to end: one figure each, in tabs (time-down lanes), each with its gap.
9. the decision ledger and the parking lot: Taken / Owner / By when, copied as Markdown at the end.
Each sheet carries a question block (`.forgroup`: the question in serif blue, then "Our default").
Map links on each sheet open the same subject on the explorable map. Do not restate the answer in
this part: show the space, put the defaults on the table, and let the room decide.

## 3. Sequencing rules (apply to every archetype)

1. **One idea per sheet.** Write the sheet's idea as one sentence in the
   outline. If you cannot, split the sheet.
2. **Answer first when the reader decides, build up when the reader does.**
   Decision decks lead with the recommendation; hands-on decks lead with the
   promise and then earn each step.
3. **Solid ground before the impressive part.** Show what is simple, certain
   and verifiable before what is new, uncertain or automated.
4. **Define at the moment of need.** A term appears in a sentence the first
   time it matters, then in the glossary. No glossary dump at the start.
5. **Same spine, every time.** Return to the spine figure at each part opener
   and mark where the reader is. Orientation is cheap and it is what keeps a
   long deck readable.
6. **Two passes beat one long pass.** If the subject is a loop, walk it twice
   with two stories entering from different sides.
7. **Bookend.** Open with the one sentence, close with it. Open each step with
   "why", close with the takeaway that answers it.
8. **Put the hard truth near the end, never hide it.** The limits table goes
   in the closing, with references back to where each limit was seen.
9. **Density budget.** A sheet the reader *reads* holds 1 paragraph + 1
   figure or table + 1 takeaway. A sheet the reader *does* holds 3 to 7
   moves. Overflow becomes a new sheet or goes into a fold.

## 4. Beats inside a sheet

**Document sheet (explainer, decision, report)**
`kick` (where in the deck) → `title` (a claim, as a full sentence, or a
question) → `lede` (2 to 4 sentences of context) → evidence (figure, table,
example, numbers with their basis) → `takeaway` (the "so what", one sentence).
Optional: a margin note (definition, source, caveat), a fold "more detail".

**Step sheet (hands-on)**
number + eyebrow + title (verb phrase) → chips (actors and tools involved) →
why this step (where we are on the spine, the problem, the concept, your
role) → rhythm (only if machine time is significant) → margin card (time to
allow and how we know; where you are on the spine) → moves → take this with
you → where the process stands now → next.

**Move (hands-on)**
kind and tab (Your move / Look / Try this / Gate) → title (imperative, 7 words
max) → where you act, who you are (only when it changes) → task (what to
achieve and why, not keystrokes) → hint ladder (nudge, exact text, what to
answer) → who does what (only if more than one actor acts) → while you wait
(only if a wait is 1 minute or more) → compare with our run (real output)
→ if it goes differently (observed failure modes) → facilitator note →
footer (done / checkpoint / skip if optional).

**Slide (16:9)**
`s-kick` (thread or chapter, with the accent mark) → `s-title` (the action title, a
full-sentence claim) → `s-body` (one of: a figure; 3 to 5 big numbers; 3 to 5
evidence cards; 2 to 4 columns; a rule-and-instance pair plus one figure; a
limits list) → `s-take` (optional, the "so what") → `s-foot` (the source of
every number on the slide, and the slide number). Speaker notes in
`aside.notes`. Reveal order with `data-build` only when the order of
arrival is the argument (numbers arriving in groups, a cause before its
consequence). A slide that does not fit 16:9 has two ideas: split it, or move
detail into the notes, the footer or a fold. The runtime outlines an
overflowing slide in red.

Slide layouts and when each fits:

| Layout | Class | Use when |
|---|---|---|
| Title | `.s-title-slide` | the opening, the governing thought as lede |
| Statement | `.s-statement` | one sentence must land alone (situation, the question) |
| Chapter | `.s-section` + `.ghost-num` | a new thread starts; a big faint number orients |
| Figure | default slide + one figure | the figure is the argument |
| Split | `.s-split` | text and a *compact* figure (tree, matrix, stack) side by side; never a wide flow |
| Numbers | default + `.kpis` | 3 to 5 numbers, each with a one-line meaning |
| Evidence | default + `.evs` | 2 to 4 numbers with their source under each |
| Columns | default + `.s-cols` | 2 to 4 parallel items (kit parts, options) |
| Limits | default + `.reserves` | what is not proven, each with a status |
| Decision | default + `.ask` | who decides, the question, what a yes starts, what a no means |

## 5. Move kinds, and when each is right

| Kind | Tab | Use when | Footer |
|---|---|---|---|
| do | Your move | the reader acts and something changes | Done, next move |
| read | Look | the reader must notice something before going on | Done, next move |
| experiment | Try this | the reader tries to break a rule, to see the control hold | Skip / Done |
| gate | Gate n | a named role decides whether work continues | the stamp |
| checkpoint | (any) | a state the reader must have reached; ticked by hand | Yes, next move |

Mark a move optional when the story still holds without it; offer "Short
path" when a step has optional moves.

## 6. Hint ladder design

Order: **nudge** (where the answer lives, never the answer) → **exact text**
(the command, text, keys or clicks, copy-ready) → **what to answer** (for
forms or questions: the rule to choose by, then what our run picked). Two
hints are the norm, three when the reader must answer questions. The task
itself never contains the exact text: that is what makes "try first" real.

## 7. Output: the outline

```
# <deck title>  ·  archetype: <A-G>  ·  one sentence: "<…>"
## Part 1: <story in one sentence>
- [cover] idea: … | figure: flow (spine) | takeaway: …
- [step 1.0] idea: … | moves: a do "…", b read "…" | figure: none | takeaway: …
- [step 1.1] idea: … | moves: … gate 1 | figure: lanes | wait 1:32 | takeaway: …
## Closing
- [closing] seen / not guaranteed (3 rows) / left out / tested on
- [glossary] 12 terms
```

Review it against the sequencing rules before phase 3. Moving a sheet in the
outline costs a minute; moving it after writing costs an hour.

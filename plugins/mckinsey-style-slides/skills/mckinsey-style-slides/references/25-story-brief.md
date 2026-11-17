# The story brief (between phase 1 and phase 2)

The storymap says *what* the subject is. The story brief says *how it will be
told*, and lets someone approve the story before a single slide is built. It
comes from a real deck (the Product X migration review, kept in
`examples/migration-review.src.html`, brief summarised below), and it is the most
reusable thing that deck taught. Write it from `templates/story-brief.md`
for any deck longer than 6 sheets, and show it to the user before phase 3.

## 1. Form: pick the format from the shape of the argument

**Default: the guide** (the reference format: sheets one at a time, map,
progress, margin column, document sheets and step sheets). It serves a talk,
a reading afterwards and paper, so it is the best support for a presentation.
Inside the guide, choose the sheet types by what the reader does:

| The brief is… | Sheets inside the guide |
|---|---|
| an argument for a decision | document sheets: claim title, evidence, take-away; the ask at the end |
| a long explanation with several threads | document sheets grouped in parts, with part openers |
| a skill the reader performs | step sheets with moves, hints, checkpoints, gates if a person decides |
| a mix (most real decks) | an argument in document sheets, then a hands-on part in step sheets |

**16:9 slides are not made unless the user explicitly asks for them.**

Correct the format when the brief changes; "show me" does not mean slides.
A long explanation compressed into slides loses its threads; a short argument
stretched into a document loses its punch. One deck can mix: document sheets
for the reference part, slides for the argument.

## 2. Goal type

One of: **Inform** (no decision), **Demonstrate** (prove an approach works,
with evidence, close on a recommendation sized to the evidence),
**Persuade** (win a decision between options), **Compare and defer** (lay out
the options fairly and hand the pick to a named person), **Enable** (the
reader can do it). The goal type sets the close: inform ends on the finding,
demonstrate on a bounded recommendation, persuade on the ask, compare and
defer on a named decision-maker and a date, enable on "what you can now do".

Ask for the goal type when it is genuinely ambiguous; it is the single
question that changes the most: "Is this to convince someone, to show an
approach works, to give someone the choice, or to report with no decision?"

**Compare and defer is the one exception to answer first.** When the reader
asked for the choice ("give my manager the options"), lead with the decision
criteria, compare each option against them (MECE criteria, same order for
every option), and close on who decides and when. A recommendation dressed
up as a neutral comparison breaks the brief. Arc: situation → criteria →
option by option → decision-maker and date. Figure: a comparison table with
verdict marks, a 2 × 2, or the map's compare view (`34-maps.md`).

## 3. Audience and decision

Name the people, not "stakeholders", and the decision they make after the
deck ("whether to engage in similar migrations across ~100 tools"). If there
is no decision, the goal type is Inform; say so.

## 4. Governing thought

The whole deck in one sentence, true and specific, with its number. It is
the title slide's lede and the test for every slide: does this slide support
or bound the governing thought? If not, it goes.

> A structured, AI-assisted migration reproduced Product X end-to-end in about 10
> working days, starting from almost no documentation, and it left behind a
> method, a rulebook and a starter kit.

## 5. SCQA

- **Situation**: what everyone agrees is true today.
- **Complication**: what changed, or what went wrong.
- **Question**: the question the complication raises, in the reader's words.
- **Answer**: the governing thought, with its limits.

In slides, S and C are one or two slides; Q is often the take-away line of
the complication slide; A is the title slide's lede and the closing ask.

## 5b. The skeleton under the answer (Pyramid)

- **Answer first** (except compare and defer, above): the governing thought
  opens; the deck proves it.
- **MECE support**: the 3 to 5 reasons or threads under the answer are
  mutually exclusive and collectively exhaustive. Two that make the same point
  merge; if the audience could ask "but what about X?", X gets a bucket. The
  count comes from the content: do not pad to three.
- **Signal to noise**: one message per sheet; anything that does not prove it
  goes to the margin, an appendix sheet, or the bin.
- **Close on owner-dated next steps**, never on a recap: action, owner, date
  (or decision-maker and date). A deck that ends on "in summary" has not
  decided what it wants.

## 6. Storyline arc

Pick one and name it in the brief:

| Arc | Shape | Fits |
|---|---|---|
| Problem-solving | problem → what was tried and failed → what worked → evidence → limits → decision | demonstrate, experience reports |
| Pyramid | answer → 3 supporting reasons → evidence for each → ask | persuade, busy executives |
| Before / after | how it was → what changed → how it is → what it costs | change, migration, process redesign |
| Journey | a person through stages, with the moments that matter | onboarding, customer experience |
| Build-up | foundations → mechanism → application → limits | explain, train |
| Options comparison | situation → criteria (MECE) → option by option → decision-maker and date | compare and defer |
| Roadmap | objective → phases → timeline and owners → success criteria | inform, demonstrate |
| Design space | the question → every way in → every way out → the choice points → the room decides → ledger | workshops that decide together (archetype I) |

For a long piece, pick one arc per thread and do not blend more than two in a
thread. Name the arc's figure pairing in the brief (before/after → a view
switch or a waterfall; options comparison → a compare table or a 2 × 2;
journey → a numbered path; design space → the composer and the ledger) so the
build does not re-derive it.

## 7. Continuity plan (decks of 10+ sheets)

- **Named threads**, in order, 4 to 7 of them. Each thread is a part of the
  rail and has one job ("The stakes", "Two paths, one failure", "The method,
  concretely", "Proof it works", "What's not proven yet", "The decision").
- **Zoom cadence**: the order of zoom levels, said once: *why → what was
  tried → how it works → does it hold → what it doesn't prove → who decides*.
- **One recurring concrete instance**: one example that comes back in several
  threads (the "versement" flow), so the reader always has something real to
  hold. Introduce it once, then refer back to it.
- **Rule and instance, visibly separated**: the generic method in ink/blue,
  the concrete case in the instance colour with its tag ("Product X : …"). The
  method can then be judged without knowing the case. Component: `.rule-pair`.
- **Callbacks, not repeats**: when the close refers to something earlier
  ("the kit built alongside Product X"), it names it and points back; it does not
  introduce new material at the close.

## 8. Evidence discipline

- Each external source appears **exactly once, inline**, at the moment it
  supports a claim already being made for the deck's own reasons. No
  "studies" section, no source dump.
- Own material (your project's techniques, rulebooks) is introduced inside
  the thread where it is a step of the method, not as a bolted-on "toolkit"
  slide, and called back once where it changes the decision.
- Every number keeps its provenance next to it (the slide footer `.src`),
  including its weakness: preprint, vendor content, one run, second-hand.
- Retract what you cannot source, and say so ("an earlier version cited
  72 → 34 %; withdrawn: a 2024 figure quoted second-hand").
- Size the close to the evidence: one case supports a pilot, not a rollout.

## 9. Action titles

One per slide: a full sentence that states the slide's claim, so that reading
only the titles tells the whole story. Test: list the titles alone; if they
do not read as a coherent argument, fix the titles before the slides.
Chapter/section slides may use a short label; every other slide gets a claim.

> Thread 2: "A fully-automated, black-box migration was tried first and
> struggled to reproduce the app's real behaviour."

## 10. Self-critique (Green / Amber / Red)

Before handing the brief over, grade it:
- **Green**: every slide supports or bounds the governing thought; threads
  are mutually exclusive and together complete; the close is sized to the
  limits; callbacks are real.
- **Amber**: one of those fails in a way you can name and fix.
- **Red**: the governing thought is not supported by the evidence you have,
  or the decision is not one the audience can take. Go back to phase 1.

Write the grade and the reason in the brief, then list what is **still
open** (small, non-blocking questions for the user: an owner, a date, how far
a claim can go).

## 10b. Read it, do not only check it

Read every action title and SCQA sentence aloud, then run two tests.
- **Read-through**: the titles alone, in order, tell the argument; the
  take-away lines alone do not just reword their titles (cut half if they do).
- **Swap**: could this sentence sit in a brief about another subject without
  a word changed? Then it is too generic: put in the real number, name, date
  or system it stands for ("Bedrock, eu-central-1", "9 teams, 61 users").

## 11. From brief to outline

Each line of section 9 becomes one sheet in `outline.md`, in thread order,
with its figure decision (phase 3) and its sheet type (slide layout, document
sheet or step). The brief stays next to the deck as its rationale.

# Phase 5: write the copy

The reference deck reads easily because every sentence does one job. These
rules come from its text (about 6,000 lines) and apply to every archetype.

## 1. Sentence rules

- **Plain English for international readers.** Average 12 to 15 words. One
  idea per sentence. Present tense, active voice, "you".
- **Say what and why, not how to type.** The task names the goal; the exact
  text sits one click away in a hint.
- **Digits for numbers**: "3 tools", "4 of the 6 gates", "150 orders".
  Durations as `m:ss` for measured times ("1:32"), "about 8 min" for
  estimates, ranges as "1 to 3 min".
- **Define a term the first time it matters**, in the sentence itself:
  "A hook is a small program that Claude Code runs at fixed moments. It can
  refuse the action." Then use exactly that word everywhere (no synonyms),
  and give it a glossary line.
- **No hype, no filler.** Banned: simply, just, easy, seamless, powerful,
  revolutionary, leverage, exclamation marks. A claim without a number or a
  source is softened or removed.
- **Name roles, not people, in instructions**: "the product owner decides".
  Use named personas only inside the story ("Marie, the support lead").

## 2. Evidence phrasing

Every claim about behaviour, time or results carries its basis:

| Strength | Phrase |
|---|---|
| seen every time | "In 3 runs of 3, …" |
| seen once | "In our run, …" / "One run." |
| varied | "In 2 runs of 4 …; in the others …" |
| known, not observed | "Known from the code: no run tried it." |
| not tried | "Not tried, on any system." |
| measured | "Measured on 3 test claims in the training tenant." |
| estimate | "about 8 min, reading included" + a "How we know" fold |

Mark what will differ on the reader's screen: "same on your screen, but for
the dotted words", "yours may differ".

## 3. Titles

- **Deck title**: the subject + the promise, two lines, the second in italic
  ("Claims triage, / *step by step*").
- **Step titles**: verb phrases, sequence visible ("Capture an idea with
  /intent", "Build it, then call it done", "Collect the evidence, then decide").
- **Document-sheet titles**: a claim as a full sentence ("Most claims never
  need a human estimate") or a real question ("Where does the time go?").
  Never a topic label ("Overview", "Architecture").
- **Move titles**: imperative, 7 words max ("Pick a ticket", "Answer as Marie").
- **Trouble titles**: the symptom as the reader sees it ("Grey text is already
  in the input line"), not the cause.
- **Wait headline**: the measured time and its meaning ("1:32 in our run.
  Nobody needed you.").

## 4. The label vocabulary (small caps signposts)

Use these exact labels so readers learn them once:

`Why this step` · `The rhythm of this step, in our run` · `Allow` ·
`How we know` · `Where you are` · `Your move` · `Look` · `Try this` ·
`Gate n` · `Where` · `You are` · `Who does what` · `While you wait` ·
`Compare with our run` · `If it goes differently` · `For whoever leads the
session` · `Checkpoint` · `Take this with you` · `Keep one sentence in mind`.

Hint pills: "Show a nudge", "Show the exact text", "Show what to answer",
"Show the keys", "Show the clicks".
Buttons: "Done, next move", "Done, end of the step", "Yes, next move" (at a
checkpoint), "Skip" (optional moves), "Gate n: I accepted the …" (a stamp).

Translate the labels when the deck is not in English, but keep one fixed
translation per label for the whole deck.

## 5. Slot templates

**Why this step** (3 to 6 sentences): where we are on the spine → what problem
this stage solves → the one concept, defined → who you are in it.
> The intent is accepted, so the next stage can start. The spec says what the
> system must do, and how anyone can tell. Each requirement has a criterion: a
> testable statement that proves it is met. You are the product owner in this
> whole step.

**Task** (1 to 3 sentences): the goal, the constraint, the why.
> Answer the form. Use its free-text option once, on the question closest to
> the problem: say who loses time, when, and on what. Give no solution.

**Nudge**: where the answer lives, never the answer.
> The backlog is one Markdown file at the root of the sandbox. Its name is in
> capitals.

**Sayline after exact text**: what the parts of the command mean, or what to
watch for.
> The gate script, your decision, the slug, your signature.

**Take this with you** (1 to 3 sentences, can echo the one sentence):
> This is a gate. Claude drafts and plain code checks. Then the work waits.
> A person decides, and signs.

**Takeaway on a document sheet**: the "so what", starting with the consequence.
> So the handler's time moves from collecting documents to deciding.

**Limit row** (closing table): what / what was seen / where.
> A signature is a name that you type | Any plain name passes. The control is
> outside the session: a code owner approves under their own login. | 5.4, 6.3

**Glossary line**: one sentence, in the deck's own sense, then "Also called:"
if readers know another word.

## 6. Two voices, kept apart

- **The guide's voice**: calm, exact, second person.
- **Captured output**: verbatim in a screen frame, never paraphrased, with
  "lines left out" marks (· · ·) where you cut.
- **Facilitator notes**: third person, practical, hidden by default ("The
  master guide prints this experiment after the gate…").

## 7. Tells to cut (they make a deck read as machine-written)

Wording. Cut on sight: *testament to, pivotal, robust, landscape* (as an
abstract noun), *synergy, leverage* (as a verb), *seamless, cutting-edge,
game-changer, unlock, elevate, delve, underscore, showcase, foster,
ecosystem* (unless it names a real system boundary), *vibrant, tapestry,
journey* (as a metaphor for a process). No "it's not just X, it's Y"; no
negation tacked on the end ("…with no more guessing"); no signposting
("let's dive into", "it's important to note"); no stacked hedges ("could
potentially"): one plain modal is enough. Prefer *is* to *serves as*. In
prose, use a period, comma or colon rather than a dash.

Shape. A deck can pass every wording rule and still read as generated if its
shape repeats.
1. A take-away adds something the title did not say (a number, a
   consequence, an action) or it is deleted. Not every sheet earns one.
2. Vary which optional elements a sheet has; if the last three sheets each
   had a callout, a "what changes" box and a take-away in the same order,
   change the next one.
3. Name real things: the figure, the team count, the region, the product.
   Never invent a metric; if the source has the real one, use it.
4. Say severity plainly: "this failed", "this held", "this is the one real
   gap", not atmosphere.
5. No epilogue that restates the deck. The close is the decision or the
   owner-dated next steps.
6. Leave the one honest open edge visible ("only if the attribution gap
   closes"); it reads as more credible than a clean resolution.


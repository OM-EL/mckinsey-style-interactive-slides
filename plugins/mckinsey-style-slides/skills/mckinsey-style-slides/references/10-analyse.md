# Phase 1: analyse the subject

Goal: understand the subject well enough to decide the deck's shape before
writing a single slide. Output: `storymap.md` (template in
`templates/storymap.md`). Time-box it; a good storymap fits on one screen.

## 1. Work from the material first

Read everything the user gave (docs, code, notes, an old deck, a transcript).
While reading, collect four lists in scratch: nouns that recur (candidate
terms), verbs that recur (candidate steps), people and systems that act
(candidate actors), and numbers (candidate evidence). Most of the storymap
falls out of these lists.

Ask the user only what changes the structure, at most three questions, for
example: who is the reader; will they do it or decide on it; what must they
be able to do or decide afterwards. Everything else, decide and state your
assumption in the storymap.

## 2. The ten questions

Answer each in one or two lines.

1. **Reader.** Who exactly, and what do they already know? (A claims handler
   who has never used the assistant; a steering committee who knows the
   budget but not the process.)
2. **Situation.** When will they read it: alone at a desk, in a workshop, in a
   meeting, on a phone, on paper afterwards?
3. **Promise.** After the deck the reader can ___ (do / decide / explain).
   One verb. If you have two verbs, you have two decks or two parts.
4. **The one sentence.** The idea they must keep if they forget everything
   else. Short, symmetric if possible ("What starts a stage can be automated.
   Who approves is always a person."). It opens and closes the deck.
5. **Spine.** What is the subject's skeleton? Pick one:
   - a *process* (stages in order, possibly a loop),
   - an *argument* (situation, complication, resolution),
   - a *system* (parts and how they depend on each other),
   - a *journey* (a person through time),
   - a *comparison* (options against criteria),
   - a *story of an event* (what happened, why, what changes).
   The spine decides the archetype in phase 2 and the main figure in phase 3.
6. **Actors.** Who or what acts? Group them into at most three kinds, plus
   "things". The reference used *a person decides / the AI works / plain code
   checks*. For a claims deck: *handler / assistant / rules engine*. For an
   architecture deck: *user / service / platform*. Assign each kind one colour
   and one glyph for the whole deck (person = Electric Blue circle, agent = Cyan
   diamond, code = Slate square, things = outlined shapes).
7. **Decisions.** Where does a named person decide whether the work goes on?
   Who, what question do they answer, what record is left? These become gates
   only if they are real. No real decision, no gate.
8. **Stories.** One or two concrete scenarios that walk the spine, with a named
   persona, a realistic setting and real-sized numbers ("Ms Keller's car,
   a Geneva car park, CHF 3,400 of damage"). A second story should enter the
   spine from another side, not repeat the first.
9. **Evidence.** What do you know and how? Runs you did, measurements, pilot
   numbers, documents. For each claim the deck makes, note its basis and its
   strength ("3 runs of 3", "one run", "known from the code, not tried",
   "vendor claim"). Missing evidence is a finding, not a gap to paper over.
10. **Traps and limits.** Where do people go wrong? What looks like an
    instruction but is not? What does the subject not guarantee? What is out
    of scope on purpose?

## 3. Choose the depth

From the answers, set the density:

| Situation | Sheets | Words per sheet | Interactivity |
|---|---|---|---|
| Live presentation, a speaker talks | 8 to 15 | 15 to 60 | none beyond navigation |
| Read alone, decide (memo-deck) | 6 to 12 | 80 to 200 | folds for detail |
| Workshop, the reader does it | 1 sheet per step, 3 to 7 moves each | task 1 to 3 sentences, hints carry the detail | hints, copy, checkpoints, gates if real |
| Reference to come back to | as many as the subject has | dense, scannable | map, glossary, search by heading |

## 4. Smells to catch now

- The promise has no verb the reader performs → it is a status report; decide
  whether the user wants an explainer or a decision deck.
- More than three actor kinds → merge, or the colours stop meaning anything.
- No concrete story → the deck will be abstract; invent a realistic one and
  say it is fictional.
- Every claim is unsourced → plan a "how we know" line per claim, or soften
  the claims.
- The spine is a list of topics → there is no spine yet. Ask what changes
  between the start and the end for the reader.

## 5. Output

Fill `templates/storymap.md`. Keep each field short. The storymap is the
contract for phase 2; if the user is around, show it to them before going on,
in five lines: reader, promise, one sentence, spine, archetype you intend.

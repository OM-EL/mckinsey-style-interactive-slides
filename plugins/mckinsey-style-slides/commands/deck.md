---
description: Build the best Company X support for a subject end to end - analyse, brief, storyline, figures (static, interactive or a map), copy, build, check
argument-hint: <subject, or a path to the source material>
---
Use the mckinsey-style-slides skill to build the support for: $ARGUMENTS

Run all seven phases in order. Write storymap.md, story-brief.md and outline.md next to the deck,
and show the brief (governing thought, form, archetype, the action titles alone) before building.
Use the guide format (examples/identity-tour.src.html, examples/studio-tour.src.html). Do not make
16:9 slides unless the user explicitly asks. Choose components, figures and interactions per sheet
from the reader's question (references/31-figure-catalogue.md); add an explorable map only when
the subject has more dimensions than a figure can carry. Finish with check.py passing, a clean
report from scripts/shoot.py <deck>.html --all --pdf (no script error, no page that pans sideways
on a phone) and a look at the cover, one sheet of each type, every interactive figure and the
print version, at 1440px and 390px.

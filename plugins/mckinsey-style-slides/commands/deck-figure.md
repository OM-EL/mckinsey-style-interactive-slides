---
description: Make one Company X figure, static or interactive, for a sheet, a document or a page of its own
argument-hint: <what the figure must show, and where it goes>
---
Use the mckinsey-style-slides skill, phase 4 (references/30-figures.md, 31-figure-catalogue.md), for: $ARGUMENTS

Start from the reader's question and say which type you chose and why, or why a table or a
sentence is better. Then pick the engine: built-in (scripts/diagram.py), the figure kit
(scripts/figkit.py, references/32-figure-kit.md), diagram-design in the brand profile, or Mermaid for
a Markdown document (references/35-doc-figures.md). Add interaction only if it answers a second
question (references/33-interactive-figures.md). Fix every WARN line, then render it with
scripts/shoot.py at its real size and at 390px, clear what it reports and look at it before
reporting.

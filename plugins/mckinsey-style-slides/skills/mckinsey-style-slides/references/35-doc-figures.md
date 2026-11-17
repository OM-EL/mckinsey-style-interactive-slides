# Figures inside Markdown documents

A design note, a README or an analysis read on GitHub cannot run the deck's
runtime. Use Mermaid, which GitHub renders, with the Company X classes below, or a
plain ASCII sketch in a code block when the whole system must fit on one
screen in text. Taken from the atlas's FACTORY-ARCHITECTURE.md.

## 1. The classes

```
classDef agent fill:#eef7f8,stroke:#027180,color:#161a33
classDef code  fill:#f2f3f7,stroke:#3b4058,color:#161a33
classDef gate  fill:#f1f2fb,stroke:#00008f,color:#161a33
classDef stop  fill:#fbeaed,stroke:#a3132b,color:#161a33
classDef ext   fill:#ffffff,stroke:#5a5f75,color:#161a33
classDef no    fill:#fbeaed,stroke:#a3132b,color:#161a33,stroke-dasharray:5 4
```

Then `class A,B agent`. Same meaning as everywhere: teal the agent, blue a
person or a gate, slate plain code, red what fails or is forbidden. No
`%%{init}%%` theme and no `linkStyle`: they render differently across viewers.

## 2. Which Mermaid type for which question

| The reader asks | Mermaid |
|---|---|
| What happens in one step, how is the next move decided? | `flowchart LR` with one subgraph for the program and a `{decide}` diamond |
| Where does each kind of thing live, what is excluded? | `flowchart TB`, one subgraph per home, a dashed `no` node with a dotted edge |
| How is a fixed budget divided? | `block-beta` with `columns 12` and proportional spans |
| Which answer, by test? | a diamond with labelled branches into one subgraph per outcome |
| Which loop is bounded by whom? | `flowchart TB`, one subgraph per level, stacked with `---` |
| Cheapest checks first, where do failures return? | `flowchart LR`, solid forward, dotted labelled returns |
| What passes between stations, in what shape? | `sequenceDiagram` with `autonumber` and `alt / else` |
| Through what mechanism does each edge pass? | a hub `flowchart`, every edge labelled with its protocol, `x--x` for a forbidden edge |
| Every state, wait, counter and exit | `stateDiagram-v2`, `direction LR`, notes on the states |

Each diagram gets an italic one-line take-away under it, as in a deck.

## 3. When to leave Markdown

If the figure needs numbered steps, verdict pills, limits or interaction,
draw it with the figure kit, save it as a standalone page next to the
document, and put a static export (`scripts/shoot.py`) in the Markdown with a
link to the page.

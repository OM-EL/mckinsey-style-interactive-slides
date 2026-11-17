"""Every figkit type on one sheet, each with the interactive layer it suits.
Run from the skill folder:  python3 examples/figures-src/kit_gallery.py
Writes examples/figures/kit-gallery.html (one page) and one deck fragment per figure in examples/figures/.
All numbers are illustrative."""
import pathlib, sys
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "scripts"))
from figkit import Fig, sheet, spread  # noqa: E402

OUT = HERE.parent / "figures"
figs = []

# 1. Architecture with a numbered path: steps, views (today / target), a controls layer, detail levels, focus,
#    and a narrow drawing for phones
f = Fig("kit-architecture", "One ticket, end to end", "Jira starts a run; one bounded agent step writes; a person merges.", w=960, h=400)
f.zone(20, 36, 920, 268, "Company X network")
jira = f.node(48, 96, 160, 80, "Jira", sub="status change", id="jira", step=1, note="Statuses are the flow state.")
gw = f.node(262, 96, 170, 80, "Flow gateway", sub="webhook → start", kind="gap", verdict="to build", id="gw", view="target", at=2)
loop = f.node(262, 96, 170, 80, "Actions workflow", sub="one per phase", kind="code", id="actions", view="today", at=2, limit="no human wait")
agent = f.node(490, 96, 190, 80, "Coding agent", sub="headless, one step", kind="agent", id="agent", step=3, focal=True, note="Fresh pod, fresh context, max turns.")
rev = f.node(740, 96, 170, 80, "Code owner", sub="merges the PR", kind="person", id="rev", step=4)
proxy = f.node(490, 214, 190, 56, "Egress proxy", sub="allow-list", kind="gap", id="proxy", layer="controls", detail=2)
model = f.node(262, 214, 170, 56, "Model route", sub="Bedrock eu.*", kind="ext", id="model", detail=2)
f.connect(jira, gw, kind="accent", label="WEBHOOK", view="target", at=2)
f.connect(jira, loop, kind="accent", label="TRIGGERS", view="today", at=2)
f.connect(gw, agent, kind="accent", label="STARTS", view="target", at=3, flow=True)
f.connect(loop, agent, kind="accent", label="STARTS", view="today", at=3)
f.connect(agent, rev, kind="agent", label="DRAFT PR", at=4, flow=True)
f.connect(agent, proxy, kind="stop", layer="controls", detail=2)
f.connect(agent, model, kind="agent", label="CALLS", detail=2, via="v")
f.legend(352, [("agent", "agent"), ("person", "person decides"), ("code", "plain code"), ("gap", "to build"), ("step", "runs today")])
n = Fig("kit-architecture-n", "One ticket, end to end", "The same path, drawn for a phone.", w=360, h=470)
a1 = n.node(80, 24, 200, 64, "Jira", sub="status change", id="jira", step=1)
a2 = n.node(80, 140, 200, 64, "Coding agent", sub="one step", kind="agent", id="agent", step=3)
a3 = n.node(80, 256, 200, 64, "Code owner", sub="merges", kind="person", id="rev", step=4)
n.connect(a1, a2, kind="accent", at=3); n.connect(a2, a3, kind="agent", at=4)
n.legend(420, [("agent", "agent"), ("person", "person")])
arch_kw = dict(caption="Illustrative. Switch the view to see what changes; select a box to see what it touches.",
               steps=["Jira holds the ticket; a status change starts the run.", "Today an Actions workflow starts it; the target is a small gateway.",
                      "One bounded agent step writes a branch.", "A person reviews and merges."],
               views=[("today", "Today", "What runs now: a workflow per phase."), ("target", "Target", "What we build: a gateway in front of a durable flow.")],
               layers=[("controls", "Controls", True)], detail=[(1, "Overview"), (2, "Detail")], narrow=n, below=640)
figs.append((f, arch_kw, "Architecture with a numbered path · views, steps, layers, detail, focus"))

# 2. Gate chain with brackets (what is measured and what nobody measures)
g = Fig("kit-gates", "The checks it passes, and the one nobody runs", "Every automated check passes; the behaviour check does not exist.", w=960, h=250)
xs = spread(5, 30, 930, 160)
names = [("Compiles", "good"), ("Unit tests", "good"), ("Lint", "good"), ("Same behaviour?", "gap"), ("Silent regression", "gap")]
boxes = []
for i, (nm, k) in enumerate(names):
    boxes.append(g.node(xs[i], 50, 160, 64, nm, sub="✓ passed" if k == "good" else ("✕ not run" if i == 3 else "the consequence"), kind=k, id=f"g{i}", at=i + 1))
for a, b in zip(boxes, boxes[1:]):
    g.connect(a, b, kind="muted")
g.bracket(xs[0], xs[2] + 160, 136, "MEASURED BY THE TOOLING", kind="good")
g.bracket(xs[3], xs[3] + 160, 136, "MEASURED BY NOBODY", kind="stop")
g.chip(480, 196, "Case: the payment screen kept its fields but lost a rule", kind="agent", anchor="middle")
figs.append((g, dict(caption="Brackets group the steps; the teal line is the concrete case.",
                     steps=["It compiles.", "Its unit tests pass.", "Lint passes.", "Nobody checks it behaves the same.", "So a regression goes unnoticed."]),
             "Gate chain with brackets · click-through"))

# 3. Method spine: phases with a decision diamond and a loop back
m = Fig("kit-method", "The method, with the person who decides", "Extract, check with a person, then generate; a no sends you back.", w=960, h=300)
p1 = m.node(40, 110, 180, 70, "1 · Extract", sub="read the legacy source", kind="agent", id="m1", at=1)
d = m.diamond(330, 145, 150, 100, ["Spec", "complete?"], id="m2", at=2)
p3 = m.node(460, 110, 180, 70, "3 · Generate", sub="from the spec only", kind="agent", id="m3", at=3)
p4 = m.node(740, 110, 180, 70, "4 · Validate", sub="side by side", kind="good", id="m4", at=4, pulse=True)
m.connect(p1, d, kind="accent", at=2)
m.arrow([(d.right, 145), (p3.x, 145)], kind="good", label="YES", at=3)
m.arrow([(330, d.bottom), (330, 250), (130, 250), (130, p1.bottom)], kind="later", label="NO · BACK TO EXTRACT", lx=230, ly=246, at=2)
m.connect(p3, p4, kind="accent", at=4, flow=True)
m.chip(40, 64, "Discarded: one opaque pass", kind="stop")
figs.append((m, dict(caption="A diamond is a decision a person takes; the dashed path is the loop back.",
                     steps=["Extract a readable spec.", "A person checks it; a no goes back.", "Generate from the spec only.", "Validate against the legacy, side by side."], build=True),
             "Method spine with a decision and a loop back · build mode"))

# 4. Time-down lanes
L = Fig("kit-lanes", "Who does what, in order", "Time runs down; a number means it runs today.", w=960, h=430)
L.lanes(20, 20, [("jira", "Jira", "platform"), ("flow", "Flow engine", "code"), ("agent", "Agent", "agent"), ("people", "People", "person")], [
    {"lane": "jira", "text": "Status → In progress"},
    {"lane": "flow", "text": "Start the ticket flow", "status": "build"},
    {"lane": "agent", "text": "Write the branch", "loop": "≤ 2 CI rounds"},
    {"lane": "flow", "text": "Wait for review", "wait": "sleeps · no pod", "status": "later"},
    {"lane": "people", "text": "Review and merge", "gate": True},
    {"lane": "jira", "text": "Status → Done"},
], lane_w=230, row_h=60)
figs.append((L, dict(caption="Lanes are actors; arrows take the colour of the next step's status.", focus=False), "Time-down lane sequence"))

# 5. Scoring matrix with the recommended row framed
X = Fig("kit-matrix", "Which candidate meets every criterion", "Rows are candidates; ✓ meets, ~ partly, ✕ does not.", w=960, h=250)
X.matrix(24, 14, [("Durable engine", "waits, retries, keeps state"), ("CI workflow", "a job per phase"), ("Graph runtime", "needs a licence for resume")],
         ["waits", "retries", "many steps", "on our stack", "audit"],
         [["y", "y", "y", "p", "y"], ["n", "p", "y", "y", "p"], ["p", "p", "y", "p", "n"]], best=0, row_w=300, cw=110, rh=46,
         groups=[("jobs", 0, 2), ("conditions", 3, 4)])
figs.append((X, dict(caption="Checked against vendor documentation; illustrative here."), "Criteria scoring matrix"))

# 6. Coverage heatmap
C = Fig("kit-coverage", "Where the holes line up", "Phases down, parts across: runs, to set up, to build, not needed.", w=960, h=300)
C.matrix(24, 10, ["Intake", "Code", "Review", "Test", "Release", "Operate"], ["trigger", "loop", "agent", "runner", "model", "writer"],
         [["G:runs", "A:setup", "N", "N", "N", "R:build"], ["G:runs", "A:setup", "G:runs", "G:runs", "G:runs", "R:build"],
          ["G:runs", "A:setup", "G:runs", "G:runs", "G:runs", "R:build"], ["G:runs", "G:runs", "G:runs", "G:runs", "G:runs", "N"],
          ["G:runs", "G:runs", "N", "G:runs", "N", "G:runs"], ["R:build", "R:build", "A:setup", "A:setup", "A:setup", "N"]],
         row_w=180, cw=118, rh=38)
figs.append((C, dict(caption="The writer column and the operate row are the holes."), "Coverage heatmap"))

# 7. Log-scale ruler
R = Fig("kit-ruler", "Limits, compared only within a kind", "One axis from 10 seconds to 60 days; dashed = a default you can change.", w=960, h=262)
R.ruler(24, 10, 920, [("Step", [("CI job (self-hosted)", 6 * 3600, "6 h"), ("Agent step timeout", 30 * 60, "30 min", True)]),
                      ("Run", [("CI workflow run", 35 * 86400, "35 days"), ("Durable workflow", None, "no limit →")]),
                      ("Session", [("Model call", 600, "10 min")])])
figs.append((R, dict(caption="Never compare a step limit with a run limit."), "Log-scale ruler"))

# 8. Milestones with lessons
S = Fig("kit-milestones", "What each stage taught", "Order only, no time scale; the open item pulses.", w=960, h=200)
S.milestones(30, 80, 900, [{"label": "Black box", "state": "abandoned", "lesson": ["restart", "from zero"]},
                           {"label": "Spec first", "state": "done", "lesson": ["readable", "in between"]},
                           {"label": "Side by side", "state": "done", "lesson": ["prove", "parity"]},
                           {"label": "Pilot two apps", "state": "now", "lesson": ["the decision", "today"]},
                           {"label": "Portfolio", "state": "open", "lesson": ["only if", "it holds"]}], lessons=True)
figs.append((S, dict(caption="Equal spacing on purpose: this is not a time axis."), "Milestones with a lesson per stop"))

# 9. Waterfall
W = Fig("kit-waterfall", "What moved the lead time", "From 20 days to 9: drivers in causal order.", w=960, h=300)
W.waterfall(40, 20, 880, 260, ("Before", 20), [("Spec first", -6), ("Agent step", -4), ("Review wait", +2, False), ("Fewer rounds", -3)], ("After", 9), better="down")
figs.append((W, dict(caption="Illustrative numbers. Green shortens, red lengthens."), "Waterfall bridge"))

# 10. 2 × 2 with bubbles
B = Fig("kit-bubbles", "Which apps first", "Effort across, impact up; bubble = users.", w=960, h=420)
B.bubbles(90, 30, 780, 330, [("Claims portal", .3, .8, 30, "B", "12k"), ("Broker desk", .65, .75, 22, "T", "4k"),
                             ("Batch letters", .25, .3, 14, "N", "300"), ("Pricing UI", .8, .35, 18, "A", "2k")],
          "effort", "impact", quadrants={"tl": "quick wins", "tr": "big bets", "bl": "fill-ins", "br": "avoid"}, hot=("tl",))
figs.append((B, dict(caption="At most six bubbles; above that, use a table."), "2 × 2 with bubbles"))

# 11. Unit grid with a linked profile (hover or select a square)
U = Fig("kit-units", "Where one case sits among a hundred", "One square per app; only the ringed one is a real case.", w=960, h=200)
items, details = [], {}
for i in range(60):
    tone = "G" if (i * 13 + 7) % 100 < 20 else "B" if (i * 13 + 7) % 100 < 70 else "A"
    it = {"tone": tone, "pick": f"u{i}"}
    if i == 23:
        it.update(ring=True, label="V", note="The real case.")
    items.append(it)
    details[f"u{i}"] = (f"<h4>{'Product X · real case' if i == 23 else 'App ' + str(i + 1) + ' · illustrative'}</h4>"
                        f"<p>{ {'G': 'fast', 'B': 'moderate', 'A': 'slow'}[tone] } migration class.</p>")
U.unit_grid(24, 20, 20, items, size=26, gap=6)
U.text(24, 150, "Green fast · blue moderate · amber slow. Illustrative, except the ringed square.", cls="sub")
figs.append((U, dict(caption="Hover or select a square; the panel follows.", details=details, pick_default="u23", panel="Select a square."), "Unit grid with a linked detail panel"))

# 12. Threshold bars with a target
T = Fig("kit-bars", "How far each team is from the bar", "Red under 50, amber under 80, green above; the target in navy.", w=960, h=160)
T.bars(24, 20, 900, [("Claims", 86), ("Broker", 64), ("Pricing", 41), ("Back office", 78)], target=80)
figs.append((T, dict(caption="Illustrative scores."), "Threshold bars with a target"))

sheet(OUT / "kit-gallery.html", "Every figure type in the kit", "Each figure answers one question; the controls appear only where they help.", figs)
for fig, kw, _ in figs:
    fig.save_embed(OUT / f"{fig.slug}.html", **kw)

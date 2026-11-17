"""One figure with the kit. Copy next to the deck as figures-src/fig_<slug>.py, then run it.
The figure kit is in the skill's scripts/ folder: set SKILL to where the skill is installed."""
import pathlib, sys
SKILL = pathlib.Path("<path to skills/mckinsey-style-slides>")
sys.path.insert(0, str(SKILL / "scripts"))
from figkit import Fig  # noqa: E402

OUT = pathlib.Path(__file__).resolve().parent.parent / "figures"

f = Fig("slug", "The title states the claim", "One sentence a screen reader can say.", w=960, h=320)
a = f.node(40, 100, 180, 70, "Who starts it", sub="the trigger", id="a", step=1)
b = f.node(300, 100, 200, 70, "The agent step", sub="one bounded step", kind="agent", id="b", step=2, focal=True)
c = f.node(580, 100, 180, 70, "Who decides", sub="merges", kind="person", id="c", step=3)
f.connect(a, b, kind="accent", label="STARTS", at=2)
f.connect(b, c, kind="agent", label="PROPOSES", at=3)
f.legend(270, [("agent", "agent"), ("person", "person decides"), ("step", "runs today")])

f.save_embed(OUT / "slug.html", caption="How to read it, or what to keep.",
             steps=["What starts it.", "The one step the agent takes.", "Who decides."])

"""Draw the 'How Snowflake Decision fits' flow figure and append it to the Decision figure deck.

Separate from build_decision_blog.py so the Word document is not regenerated.
Example values are ticket 3 from DEMO_DB.DECISION_TEST (billing 0.93, urgent 0.80).
"""
import math
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Ellipse, FancyBboxPatch, Polygon, Rectangle, Wedge, Arc

from pptx import Presentation
from pptx.dml.color import RGBColor as PRGB
from pptx.enum.text import PP_ALIGN
from pptx.util import Inches as PIn, Pt as PPt

WS = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSETS = os.path.join(WS, "figures")
OUT_PNG = os.path.join(ASSETS, "fig8_decision_flow.png")
DECK = os.path.join(WS, "Snowflake_Decision_Blog_Figures.pptx")

NAVY, BLUE, SKY, PALE_BLUE, PALE_TEAL = "#11294D", "#29B5E8", "#8FD8F5", "#EAF6FD", "#E8F5F1"
TEAL, ORANGE, GREY, LINE, WHITE = "#007A87", "#F28C28", "#5B5B5B", "#C9D3DE", "white"

plt.rcParams.update({"font.family": "Arial"})
fig, ax = plt.subplots(figsize=(10, 13.2))
ax.set_xlim(0, 100); ax.set_ylim(0, 132); ax.axis("off")


# ---------------------------------------------------------------------------
# Primitives
# ---------------------------------------------------------------------------
def card(x, y, w, h, fc, ec=LINE, lw=1.4, r=2.2):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle=f"round,pad=0,rounding_size={r}", fc=fc, ec=ec, lw=lw))


def down_arrow(x, y1, y2, color="#9EA7B3"):
    ax.annotate("", xy=(x, y2), xytext=(x, y1), arrowprops=dict(arrowstyle="-|>", color=color, lw=2.2,
                                                                  mutation_scale=18))


def line_arrow(x1, y1, x2, y2, color="#9EA7B3"):
    ax.annotate("", xy=(x2, y2), xytext=(x1, y1), arrowprops=dict(arrowstyle="-|>", color=color, lw=2.0,
                                                                  mutation_scale=16))


def badge(cx, cy, r, fc):
    ax.add_patch(Circle((cx, cy), r, fc=fc, ec="none", zorder=3))


def snowflake(cx, cy, r, color=WHITE, lw=2.4):
    for k in range(6):
        a = math.radians(90 + k * 60)
        ex, ey = cx + r * math.cos(a), cy + r * math.sin(a)
        ax.plot([cx, ex], [cy, ey], color=color, lw=lw, solid_capstyle="round", zorder=5)
        for frac in (0.55,):
            bx, by = cx + r * frac * math.cos(a), cy + r * frac * math.sin(a)
            for side in (-1, 1):
                b = a + side * math.radians(40)
                ax.plot([bx, bx + 0.38 * r * math.cos(b)], [by, by + 0.38 * r * math.sin(b)],
                        color=color, lw=lw * 0.8, solid_capstyle="round", zorder=5)
    ax.add_patch(Polygon([(cx + 0.16 * r * math.cos(math.radians(30 + 60 * k)),
                           cy + 0.16 * r * math.sin(math.radians(30 + 60 * k))) for k in range(6)],
                         closed=True, fc=color, ec="none", zorder=5))


def icon_table(cx, cy, s, c=WHITE):
    x0, y0, w, h = cx - s, cy - 0.75 * s, 2 * s, 1.5 * s
    ax.add_patch(Rectangle((x0, y0), w, h, fc="none", ec=c, lw=2, zorder=5))
    ax.add_patch(Rectangle((x0, y0 + h * 0.72), w, h * 0.28, fc=c, ec="none", zorder=5))
    for f in (0.36,):
        ax.plot([x0, x0 + w], [y0 + h * f, y0 + h * f], color=c, lw=1.4, zorder=5)
    for f in (0.33, 0.66):
        ax.plot([x0 + w * f, x0 + w * f], [y0, y0 + h], color=c, lw=1.4, zorder=5)


def icon_doc(cx, cy, s, c=WHITE):
    x0, y0, w, h = cx - 0.75 * s, cy - s, 1.5 * s, 2 * s
    fold = 0.45 * s
    ax.add_patch(Polygon([(x0, y0), (x0 + w, y0), (x0 + w, y0 + h - fold), (x0 + w - fold, y0 + h), (x0, y0 + h)],
                         closed=True, fc="none", ec=c, lw=2, zorder=5))
    ax.plot([x0 + w - fold, x0 + w - fold, x0 + w], [y0 + h, y0 + h - fold, y0 + h - fold], color=c, lw=1.6, zorder=5)
    for k, f in enumerate((0.62, 0.44, 0.26)):
        ax.plot([x0 + 0.22 * s, x0 + w - 0.22 * s - (0.3 * s if k == 2 else 0)], [y0 + h * f] * 2, color=c, lw=1.4,
                zorder=5)


def icon_chat(cx, cy, s, c=WHITE):
    ax.add_patch(FancyBboxPatch((cx - s, cy - 0.45 * s), 2 * s, 1.3 * s, boxstyle=f"round,pad=0,rounding_size={0.4 * s}",
                                fc="none", ec=c, lw=2, zorder=5))
    ax.add_patch(Polygon([(cx - 0.55 * s, cy - 0.45 * s), (cx - 0.75 * s, cy - 1.0 * s), (cx - 0.15 * s, cy - 0.45 * s)],
                         closed=True, fc=c, ec=c, lw=1, zorder=5))
    for dx in (-0.5, 0, 0.5):
        ax.add_patch(Circle((cx + dx * s, cy + 0.2 * s), 0.13 * s, fc=c, ec="none", zorder=6))


def icon_card(cx, cy, s, c=WHITE):
    ax.add_patch(FancyBboxPatch((cx - s, cy - 0.65 * s), 2 * s, 1.3 * s, boxstyle=f"round,pad=0,rounding_size={0.2 * s}",
                                fc="none", ec=c, lw=2, zorder=5))
    ax.add_patch(Rectangle((cx - s, cy + 0.15 * s), 2 * s, 0.28 * s, fc=c, ec="none", zorder=5))
    ax.plot([cx - 0.7 * s, cx - 0.1 * s], [cy - 0.32 * s] * 2, color=c, lw=1.8, zorder=5)


def icon_choice(cx, cy, s, c=WHITE):
    for k, yy in enumerate((0.7, 0, -0.7)):
        filled = k == 0
        ax.add_patch(Circle((cx - 0.75 * s, cy + yy * s), 0.22 * s, fc=c if filled else "none", ec=c, lw=1.6, zorder=5))
        ax.plot([cx - 0.35 * s, cx + (0.95 if filled else 0.6) * s], [cy + yy * s] * 2, color=c,
                lw=2.6 if filled else 1.6, solid_capstyle="round", zorder=5)


def icon_gauge(cx, cy, s, c=WHITE):
    ax.add_patch(Wedge((cx, cy - 0.35 * s), 1.05 * s, 0, 180, width=0.32 * s, fc="none", ec=c, lw=1.8, zorder=5))
    ax.add_patch(Wedge((cx, cy - 0.35 * s), 1.05 * s, 0, 60, width=0.32 * s, fc=c, ec="none", zorder=5))
    a = math.radians(40)
    ax.plot([cx, cx + 0.8 * s * math.cos(a)], [cy - 0.35 * s, cy - 0.35 * s + 0.8 * s * math.sin(a)], color=c,
            lw=2.6, solid_capstyle="round", zorder=6)
    ax.add_patch(Circle((cx, cy - 0.35 * s), 0.15 * s, fc=c, ec="none", zorder=6))


def icon_truefalse(cx, cy, s, c=WHITE):
    ax.plot([cx - 0.95 * s, cx - 0.6 * s, cx - 0.05 * s], [cy + 0.05 * s, cy - 0.35 * s, cy + 0.45 * s], color=c, lw=2.8,
            solid_capstyle="round", zorder=5)
    for d in (1, -1):
        ax.plot([cx + 0.35 * s, cx + 0.95 * s], [cy + d * 0.3 * s, cy - d * 0.3 * s], color=c, lw=2.2,
                solid_capstyle="round", zorder=5)
    ax.add_patch(Rectangle((cx - 0.95 * s, cy - 0.85 * s), 1.9 * s, 0.22 * s, fc="none", ec=c, lw=1.2, zorder=5))
    ax.add_patch(Rectangle((cx - 0.95 * s, cy - 0.85 * s), 1.9 * s * 0.8, 0.22 * s, fc=c, ec="none", zorder=5))


def icon_gear(cx, cy, s, c=WHITE):
    pts = []
    for k in range(32):
        a = 2 * math.pi * k / 32
        rr = s if (k // 2) % 2 == 0 else 0.75 * s
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    ax.add_patch(Polygon(pts, closed=True, fc=c, ec="none", zorder=5))
    ax.add_patch(Circle((cx, cy), 0.32 * s, fc=TEAL, ec="none", zorder=6))


def icon_alert(cx, cy, s, c=WHITE):
    ax.add_patch(Polygon([(cx, cy + s), (cx - 1.05 * s, cy - 0.8 * s), (cx + 1.05 * s, cy - 0.8 * s)], closed=True,
                         fc="none", ec=c, lw=2.2, joinstyle="round", zorder=5))
    ax.plot([cx, cx], [cy + 0.35 * s, cy - 0.25 * s], color=c, lw=2.8, solid_capstyle="round", zorder=5)
    ax.add_patch(Circle((cx, cy - 0.52 * s), 0.11 * s, fc=c, ec="none", zorder=5))


def icon_person(cx, cy, s, c=WHITE):
    ax.add_patch(Circle((cx, cy + 0.45 * s), 0.38 * s, fc=c, ec="none", zorder=5))
    ax.add_patch(Wedge((cx, cy - 0.85 * s), 0.85 * s, 0, 180, fc=c, ec="none", zorder=5))


def icon_spark(cx, cy, s, c=WHITE):
    def star(x, y, r):
        pts = []
        for k in range(8):
            a = math.pi / 2 + k * math.pi / 4
            rr = r if k % 2 == 0 else 0.28 * r
            pts.append((x + rr * math.cos(a), y + rr * math.sin(a)))
        ax.add_patch(Polygon(pts, closed=True, fc=c, ec="none", zorder=5))
    star(cx - 0.2 * s, cy - 0.1 * s, 0.95 * s)
    star(cx + 0.7 * s, cy + 0.65 * s, 0.4 * s)


def txt(x, y, s, size=12, color=NAVY, bold=False, ha="center", va="center", mono=False, style="normal"):
    ax.text(x, y, s, fontsize=size, color=color, fontweight="bold" if bold else "normal", ha=ha, va=va,
            family="Menlo" if mono else "Arial", style=style, zorder=7)


# ---------------------------------------------------------------------------
# Header
# ---------------------------------------------------------------------------
badge(6.5, 126.5, 3.6, BLUE); snowflake(6.5, 126.5, 2.5)
txt(12, 127.6, "How Snowflake Decision fits into an AI workflow", 19, bold=True, ha="left")
txt(12, 123.9, "From enterprise data to a decision your SQL, application or agent can act on", 11.5, GREY, ha="left")

# ---------------------------------------------------------------------------
# Tier 1: Enterprise data
# ---------------------------------------------------------------------------
card(4, 97, 92, 22, PALE_BLUE)
txt(50, 115.2, "Enterprise Data", 17, bold=True)
txt(50, 111.6, "The content you want to evaluate becomes the 'state' for each row", 10.5, GREY)
sources = [("Structured tables", icon_table), ("Documents", icon_doc),
           ("Customer conversations", icon_chat), ("Transactions", icon_card)]
for i, (label, fn) in enumerate(sources):
    cx = 17 + i * 22
    badge(cx, 104.6, 3.9, NAVY); fn(cx, 104.6, 1.9)
    txt(cx, 99.2, label, 10.5, NAVY, bold=True)
down_arrow(50, 96.6, 92.6)

# ---------------------------------------------------------------------------
# Tier 2: Snowflake Cortex AI
# ---------------------------------------------------------------------------
card(4, 72, 92, 20, NAVY, ec=NAVY)
badge(14, 82, 6.2, BLUE); snowflake(14, 82, 4.3, lw=2.8)
txt(24, 87.2, "Snowflake Cortex AI", 18, WHITE, bold=True, ha="left")
txt(24, 83.4, "AI_COMPLETE(model => 'snowflake-decision')", 11, SKY, ha="left", mono=True)
card(24, 74.2, 68, 5.6, "#1D3A63", ec="#2E5585", r=1.2)
txt(26, 77.0, "state  +  typed questions   ->   answers with probabilities and confidence", 10.4, WHITE,
    ha="left")
for x in (19, 50, 81):
    line_arrow(50, 71.6, x, 66.6)

# ---------------------------------------------------------------------------
# Tier 3: Question types
# ---------------------------------------------------------------------------
qtypes = [
    ("Classify", "choice", "Pick one option\nfrom a fixed set", "topic: billing  0.93", icon_choice, BLUE),
    ("Score", "score", "Place on an ordered\nrisk or priority scale", "Can wait | Soon | Immediate", icon_gauge, TEAL),
    ("Assess", "true or false", "Probability that a\nstatement is true", "urgent: 0.80", icon_truefalse, ORANGE),
]
for i, (name, qtype, desc, example, fn, col) in enumerate(qtypes):
    x = 4 + i * 31
    card(x, 38, 30, 28, PALE_TEAL)
    badge(x + 15, 59.6, 4.1, col); fn(x + 15, 59.6, 2.0)
    txt(x + 15, 52.6, name, 16, bold=True)
    card(x + 6.5, 47.8, 17, 2.9, WHITE, ec=col, lw=1.2, r=1.2)
    txt(x + 15, 49.25, qtype, 9.5, col, bold=True, mono=True)
    txt(x + 15, 43.6, desc, 10.3, GREY)
    txt(x + 15, 39.7, example, 9.2, NAVY, mono=True)
for x in (19, 50, 81):
    line_arrow(x, 37.6, 50, 33.2)

# ---------------------------------------------------------------------------
# Tier 4: Action
# ---------------------------------------------------------------------------
card(4, 7, 92, 26, PALE_TEAL)
txt(50, 29.4, "SQL  /  Application  /  Agent Workflow", 17, bold=True)
txt(50, 25.8, "Your rules use the answers to decide what happens next", 10.5, GREY)
actions = [("Automated action", "High confidence:\nroute automatically", icon_gear, TEAL),
           ("Escalation", "Urgent:\nescalate now", icon_alert, ORANGE),
           ("Human review", "Low confidence:\nsend to a person", icon_person, NAVY),
           ("Further AI processing", "AI_EXTRACT, AI_AGG or a\ngeneral-purpose model", icon_spark, BLUE)]
for i, (label, sub, fn, col) in enumerate(actions):
    cx = 17 + i * 22
    badge(cx, 19.0, 3.9, col); fn(cx, 19.0, 1.9)
    txt(cx, 13.2, label, 10.5, NAVY, bold=True)
    txt(cx, 9.6, sub, 9, GREY)

txt(50, 3.2, "Classify and Assess values are from ticket 3 in the test; the Score scale is an illustration and was not "
    "part of the test.", 8.8, GREY, style="italic")

fig.savefig(OUT_PNG, dpi=220, bbox_inches="tight", facecolor="white")
plt.close(fig)

# ---------------------------------------------------------------------------
# Append to the figure deck (portrait image, centred)
# ---------------------------------------------------------------------------
prs = Presentation(DECK)
caption = "Figure 8: How Snowflake Decision fits into an AI workflow"
for s in list(prs.slides):
    if any(sh.has_text_frame and sh.text_frame.text.startswith("Figure 8:") for sh in s.shapes):
        rid = [r for r, part in prs.part.rels.items() if part.target_part is s.part][0]
        sldIdLst = prs.slides._sldIdLst
        sldIdLst.remove([e for e in sldIdLst if e.rId == rid][0])
        prs.part.drop_rel(rid)
s = prs.slides.add_slide(prs.slide_layouts[6])
bar = s.shapes.add_shape(1, 0, 0, prs.slide_width, PIn(0.12))
bar.fill.solid(); bar.fill.fore_color.rgb = PRGB(0x29, 0xB5, 0xE8); bar.line.fill.background()
pic = s.shapes.add_picture(OUT_PNG, 0, PIn(0.3), height=PIn(6.5))
pic.left = int((prs.slide_width - pic.width) / 2)
tb = s.shapes.add_textbox(PIn(0.5), PIn(6.9), PIn(12.3), PIn(0.4))
p = tb.text_frame.paragraphs[0]; p.alignment = PP_ALIGN.LEFT
r = p.add_run(); r.text = f"{caption}   |   Example values measured in DEMO_DB.DECISION_TEST, December 2026"
r.font.size = PPt(11); r.font.italic = True; r.font.color.rgb = PRGB(0x5B, 0x5B, 0x5B); r.font.name = "Calibri"
prs.save(DECK)
print("Saved:", OUT_PNG)
print("Appended slide to:", DECK)

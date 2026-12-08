"""Build the Snowflake Decision blog: PNG figures, a figure deck and the Word document.

All numbers are measured values from DEMO_DB.DECISION_TEST (run on 2026-12-06, account AWS_US_WEST_2):
  - 60 hand-labelled support tickets (15 per topic, 9 urgent)
  - Same criteria sent to snowflake-decision, llama3.1-8b and claude-sonnet-4-6 through AI_COMPLETE
  - Tokens from AI_COMPLETE show_details; credits from ACCOUNT_USAGE.CORTEX_AI_FUNCTIONS_USAGE_HISTORY (run 1)
  - Accuracy repeated in run 2
"""
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Pt, RGBColor, Inches

from pptx import Presentation
from pptx.dml.color import RGBColor as PRGB
from pptx.enum.text import PP_ALIGN
from pptx.util import Inches as PIn, Pt as PPt

WS = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSETS = os.path.join(WS, "figures")
os.makedirs(ASSETS, exist_ok=True)

# ---------------------------------------------------------------------------
# Measured data
# ---------------------------------------------------------------------------
MODELS = ["Snowflake Decision", "Llama 3.1 8B", "Claude Sonnet 4.6"]
TOPIC_ACC = {"run1": [98.3, 96.7, 100.0], "run2": [98.3, 98.3, 100.0]}
URGENT_ACC_05 = {"run1": [91.7, 91.7, 96.7], "run2": [91.7, 91.7, 95.0]}
URGENT_ACC_07_DECISION = {"run1": 95.0, "run2": 96.7}
IN_TOK = [16080, 9140, 9302]
OUT_TOK = [120, 1195, 840]
CREDITS_60 = [0.00033768, 0.00136422, 0.02430360]
CREDITS_1M_ROWS = [5.6, 22.7, 405.1]
CREDITS_PER_M_TOK = [0.0208, 0.1320, 2.3963]

THRESH = [0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.85, 0.9]
CAUGHT = [9, 8, 8, 8, 8, 5, 4, 3]
FALSE_ALARMS = [10, 7, 4, 4, 2, 1, 0, 0]

CONF_T = [0.4, 0.5, 0.6, 0.65, 0.7]
REVIEW_PCT = [3.3, 11.7, 21.7, 26.7, 33.3]
AUTO_ACC = [98.3, 98.1, 97.9, 100.0, 100.0]

NAVY, BLUE, TEAL, GREY, ORANGE, PALE = "#11294D", "#29B5E8", "#007A87", "#5B5B5B", "#F28C28", "#F4F6F8"
MODEL_COLORS = [BLUE, "#9EA7B3", NAVY]

plt.rcParams.update({"font.family": "Arial", "font.size": 12, "axes.edgecolor": "#C9CED6",
                     "axes.spines.top": False, "axes.spines.right": False})


def save(fig, name):
    path = os.path.join(ASSETS, name)
    fig.savefig(path, dpi=200, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    return path


def title(ax, t, sub=None):
    ax.set_title(t, loc="left", fontsize=16, fontweight="bold", color=NAVY, pad=28 if sub else 12)
    if sub:
        ax.text(0, 1.02, sub, transform=ax.transAxes, fontsize=11, color=GREY)


# ---------------------------------------------------------------------------
# Figures
# ---------------------------------------------------------------------------
def rbox(ax, x, y, w, h, fc, txt, tc="white", fs=12, bold=True, ec=None):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.08",
                                fc=fc, ec=ec or fc, lw=1.5))
    ax.text(x + w / 2, y + h / 2, txt, ha="center", va="center", color=tc, fontsize=fs,
            fontweight="bold" if bold else "normal", wrap=True)


def arr(ax, x1, y1, x2, y2):
    ax.annotate("", xy=(x2, y2), xytext=(x1, y1), arrowprops=dict(arrowstyle="-|>", color="#9EA7B3", lw=2))


def fig_hero():
    fig, ax = plt.subplots(figsize=(14, 6.2))
    ax.set_xlim(0, 14); ax.set_ylim(0, 6.2); ax.axis("off")
    ax.text(0.2, 5.75, "Right model, right job", fontsize=24, fontweight="bold", color=NAVY)
    ax.text(0.2, 5.3, "One SQL statement turns every incoming ticket into a decision your pipeline can act on",
            fontsize=13, color=GREY)
    rbox(ax, 0.3, 1.9, 2.6, 2.2, PALE, "Ticket 3\n\n\"Your payment page\nkeeps rejecting our\ncard and our service\nwill be suspended\ntomorrow.\"", tc=NAVY, fs=11, ec="#C9CED6")
    arr(ax, 3.0, 3.0, 3.9, 3.0)
    rbox(ax, 4.0, 1.7, 3.6, 2.6, BLUE, "Snowflake Decision\n\nTopic: billing  (0.93)\nUrgent: 0.80\nConfidence: 0.76", fs=13)
    arr(ax, 7.7, 3.0, 8.5, 4.3); arr(ax, 7.7, 3.0, 8.5, 3.0); arr(ax, 7.7, 3.0, 8.5, 1.7)
    rbox(ax, 8.6, 3.85, 5.0, 0.9, TEAL, "High confidence  ->  route automatically", fs=12)
    rbox(ax, 8.6, 2.55, 5.0, 0.9, ORANGE, "Urgent  ->  escalate now", fs=12)
    rbox(ax, 8.6, 1.25, 5.0, 0.9, NAVY, "Low confidence  ->  human review", fs=12)
    ax.text(0.2, 0.35, "Actual answer from the test. Structured answers with probabilities, not free text  |  AI_COMPLETE(model => 'snowflake-decision')",
            fontsize=11, color=GREY)
    return save(fig, "fig1_hero.png")


def fig_accuracy():
    fig, axes = plt.subplots(1, 2, figsize=(13, 5.2), sharey=True)
    for ax, data, name in [(axes[0], TOPIC_ACC, "Topic (4 options)"), (axes[1], URGENT_ACC_05, "Urgency (yes / no)")]:
        bars = ax.bar(MODELS, data["run1"], color=MODEL_COLORS, width=0.6)
        for b, v1, v2 in zip(bars, data["run1"], data["run2"]):
            ax.text(b.get_x() + b.get_width() / 2, v1 + 0.4, f"{v1:.1f}%", ha="center", fontsize=12,
                    fontweight="bold", color=NAVY)
            ax.text(b.get_x() + b.get_width() / 2, 81.2, f"run 2: {v2:.1f}%", ha="center", fontsize=9.5, color="white")
        ax.set_ylim(80, 102); ax.set_title(name, fontsize=13, color=NAVY, fontweight="bold")
        ax.tick_params(axis="x", labelsize=10.5)
    axes[0].set_ylabel("Correct answers (%)")
    axes[1].text(0, 94.2, "With a 0.7 cut-off:\n95.0% / 96.7%", ha="center", fontsize=10, color=TEAL,
                 fontweight="bold")
    fig.suptitle("All three models classified the 60 tickets accurately", x=0.02, y=0.99, ha="left", fontsize=16,
                 fontweight="bold", color=NAVY)
    fig.text(0.02, 0.925, "Run 1 shown as bars; run 2 shown inside each bar. Urgency uses a 0.5 cut-off for Decision's probability.",
             fontsize=10.5, color=GREY)
    fig.tight_layout(rect=(0, 0, 1, 0.92))
    return save(fig, "fig2_accuracy.png")


def fig_credits():
    fig, ax = plt.subplots(figsize=(13, 4.8))
    y = range(len(MODELS))[::-1]
    bars = ax.barh(list(y), CREDITS_1M_ROWS, color=MODEL_COLORS, height=0.55)
    for b, v, c in zip(bars, CREDITS_1M_ROWS, CREDITS_60):
        ax.text(v + 6, b.get_y() + b.get_height() / 2, f"{v:,.1f} credits", va="center", fontsize=13,
                fontweight="bold", color=NAVY)
    ax.set_yticks(list(y)); ax.set_yticklabels(MODELS, fontsize=12)
    ax.set_xlim(0, 470); ax.set_xlabel("Credits per 1 million tickets (projected from measured credits for 60 tickets)")
    title(ax, "The same two decisions, very different cost per row",
          "Measured: 0.00034, 0.0014 and 0.024 credits for 60 tickets  ->  scaled linearly to 1 million tickets")
    return save(fig, "fig3_credits.png")


def fig_tokens():
    fig, ax = plt.subplots(figsize=(13, 4.8))
    per_in = [i / 60 for i in IN_TOK]; per_out = [o / 60 for o in OUT_TOK]
    x = range(len(MODELS))
    ax.bar(x, per_in, color=[c for c in MODEL_COLORS], width=0.55, label="Input tokens")
    ax.bar(x, per_out, bottom=per_in, color=ORANGE, width=0.55, label="Output tokens")
    for i in x:
        ax.text(i, per_in[i] + per_out[i] + 5, f"{per_in[i]:.0f} in + {per_out[i]:.0f} out", ha="center",
                fontsize=12, fontweight="bold", color=NAVY)
        ax.text(i, 20, f"{CREDITS_PER_M_TOK[i]:.4f}\ncredits / 1M tokens", ha="center", fontsize=10, color="white")
    ax.set_xticks(list(x)); ax.set_xticklabels(MODELS); ax.set_ylim(0, 320); ax.set_ylabel("Tokens per ticket")
    ax.legend(frameon=False, loc="upper right")
    title(ax, "Decision reads more and writes almost nothing",
          "Its structured questions add input tokens, but it returns 2 tokens per ticket at a much lower rate per token")
    return save(fig, "fig4_tokens.png")


def fig_threshold():
    fig, ax = plt.subplots(figsize=(13, 5))
    ax.plot(THRESH, CAUGHT, marker="o", lw=3, color=TEAL, label="Urgent tickets caught (of 9)")
    ax.plot(THRESH, FALSE_ALARMS, marker="o", lw=3, color=ORANGE, label="False alarms (of 51 non-urgent)")
    ax.axvline(0.7, color=NAVY, ls="--", lw=1.5)
    ax.text(0.705, 9.3, "0.7: 8 caught, 2 false alarms\n95% accuracy", color=NAVY, fontsize=11, fontweight="bold")
    ax.set_xlabel("Cut-off applied to Decision's 'urgent' probability"); ax.set_ylabel("Tickets")
    ax.set_ylim(0, 11); ax.legend(frameon=False, loc="lower left")
    title(ax, "A probability lets you choose the trade-off",
          "Lower cut-offs catch every urgent ticket; higher ones raise fewer false alarms. Your workflow decides.")
    return save(fig, "fig5_threshold.png")


def fig_confidence():
    fig, ax1 = plt.subplots(figsize=(13, 5))
    bars = ax1.bar([str(t) for t in CONF_T], REVIEW_PCT, color=BLUE, width=0.55)
    for b, v in zip(bars, REVIEW_PCT):
        inside = v > 8
        ax1.text(b.get_x() + b.get_width() / 2, 1.2 if inside else v + 0.6, f"{v:.1f}%\nreviewed", ha="center",
                 fontsize=11, color="white" if inside else NAVY, fontweight="bold")
    ax1.set_ylim(0, 42); ax1.set_ylabel("Tickets sent to human review (%)")
    ax1.set_xlabel("Minimum topic confidence for automatic routing")
    ax2 = ax1.twinx()
    ax2.plot(range(len(CONF_T)), AUTO_ACC, marker="o", lw=3, color=NAVY)
    for i, v in enumerate(AUTO_ACC):
        ax2.text(i, v + 0.3, f"{v:.1f}% correct", ha="center", fontsize=11, fontweight="bold", color=NAVY)
    ax2.set_ylim(90, 101.8); ax2.set_ylabel("Accuracy of automatically routed tickets (%)")
    ax2.spines["right"].set_visible(True)
    title(ax1, "Confidence turns accuracy into a routing rule",
          "At 0.65, the one misrouted ticket goes to review and every automatically routed ticket is correct")
    return save(fig, "fig6_confidence.png")


def fig_pipeline():
    fig, ax = plt.subplots(figsize=(14, 5.6))
    ax.set_xlim(0, 14); ax.set_ylim(0, 5.6); ax.axis("off")
    ax.text(0.2, 5.15, "Where Snowflake Decision fits in a pipeline", fontsize=20, fontweight="bold", color=NAVY)
    cols = [("Prepare", PALE, NAVY, "AI_PARSE_DOCUMENT\nAI_TRANSCRIBE\nAI_TRANSLATE"),
            ("Decide", BLUE, "white", "Snowflake Decision\nchoice  |  score  |  true-or-false\n+ probabilities"),
            ("Act", PALE, NAVY, "AI_EXTRACT  |  AI_AGG\nGeneral-purpose model\nfor reasoning and writing")]
    for i, (h, fc, tc, body) in enumerate(cols):
        x = 0.4 + i * 4.6
        ax.text(x + 1.8, 4.35, h, ha="center", fontsize=15, fontweight="bold", color=NAVY)
        rbox(ax, x, 1.6, 3.6, 2.4, fc, body, tc=tc, fs=12.5, ec="#C9CED6")
        if i < 2:
            arr(ax, x + 3.7, 2.8, x + 4.5, 2.8)
    ax.text(0.4, 0.75, "Use Decision for the many small, structured choices on every row. Hand the rows that need "
            "extraction, summaries or written answers to the functions and models built for them.", fontsize=11.5,
            color=GREY, wrap=True)
    return save(fig, "fig7_pipeline.png")


FIGS = [
    ("Figure 1", "Right model, right job: a decision on every row", fig_hero()),
    ("Figure 2", "Accuracy on 60 labelled tickets, two runs", fig_accuracy()),
    ("Figure 3", "Credits per 1 million tickets, projected from measured usage", fig_credits()),
    ("Figure 4", "Tokens per ticket and rate per token", fig_tokens()),
    ("Figure 5", "Choosing the urgency cut-off", fig_threshold()),
    ("Figure 6", "Routing by confidence: review rate vs automatic accuracy", fig_confidence()),
    ("Figure 7", "Prepare, decide, act", fig_pipeline()),
]

# ---------------------------------------------------------------------------
# Figure deck: one figure per slide
# ---------------------------------------------------------------------------
prs = Presentation()
prs.slide_width, prs.slide_height = PIn(13.333), PIn(7.5)
for fig_id, cap, path in FIGS:
    s = prs.slides.add_slide(prs.slide_layouts[6])
    bar = s.shapes.add_shape(1, 0, 0, prs.slide_width, PIn(0.12))
    bar.fill.solid(); bar.fill.fore_color.rgb = PRGB(0x29, 0xB5, 0xE8); bar.line.fill.background()
    pic = s.shapes.add_picture(path, PIn(0.5), PIn(0.45), width=PIn(12.3))
    if pic.height > PIn(6.3):
        ratio = PIn(6.3) / pic.height
        pic.height = PIn(6.3); pic.width = int(pic.width * ratio)
        pic.left = int((prs.slide_width - pic.width) / 2)
    tb = s.shapes.add_textbox(PIn(0.5), PIn(6.9), PIn(12.3), PIn(0.4))
    p = tb.text_frame.paragraphs[0]; p.alignment = PP_ALIGN.LEFT
    r = p.add_run(); r.text = f"{fig_id}: {cap}   |   Source: measured in DEMO_DB.DECISION_TEST, December 2026"
    r.font.size = PPt(11); r.font.italic = True; r.font.color.rgb = PRGB(0x5B, 0x5B, 0x5B); r.font.name = "Calibri"
deck_out = os.path.join(WS, "Snowflake_Decision_Blog_Figures.pptx")
prs.save(deck_out)

# ---------------------------------------------------------------------------
# Word document
# ---------------------------------------------------------------------------
SNOW_BLUE = RGBColor(0x29, 0xB5, 0xE8)
DNAVY = RGBColor(0x11, 0x29, 0x4D)
DGREY = RGBColor(0x5B, 0x5B, 0x5B)

doc = Document()
for sec in doc.sections:
    sec.left_margin = sec.right_margin = Inches(1)
    sec.top_margin = sec.bottom_margin = Inches(0.9)
base = doc.styles["Normal"]
base.font.name = "Georgia"; base.font.size = Pt(11.5)
base.paragraph_format.space_after = Pt(8); base.paragraph_format.line_spacing = 1.25


def shade(element, fill):
    pr = element.get_or_add_pPr() if hasattr(element, "get_or_add_pPr") else element.get_or_add_tcPr()
    shd = OxmlElement("w:shd"); shd.set(qn("w:val"), "clear"); shd.set(qn("w:color"), "auto"); shd.set(qn("w:fill"), fill)
    pr.append(shd)


def border(paragraph, color="29B5E8", sides=("left",), size=24):
    pPr = paragraph._p.get_or_add_pPr(); bdr = OxmlElement("w:pBdr")
    for side in sides:
        el = OxmlElement(f"w:{side}")
        el.set(qn("w:val"), "single"); el.set(qn("w:sz"), str(size)); el.set(qn("w:space"), "8"); el.set(qn("w:color"), color)
        bdr.append(el)
    pPr.append(bdr)


def heading(text, level=1):
    h = doc.add_heading(text, level=level)
    for r in h.runs:
        r.font.name = "Helvetica"; r.font.color.rgb = DNAVY if level > 0 else SNOW_BLUE
    return h


def para(text, italic=False, color=None, size=None, align=None):
    """Paragraph supporting **bold** and `code` inline markers."""
    p = doc.add_paragraph()
    tokens, buf, mode, i = [], "", None, 0
    while i < len(text):
        if text.startswith("**", i):
            tokens.append((buf, mode)); buf = ""; mode = None if mode == "b" else "b"; i += 2; continue
        if text[i] == "`":
            tokens.append((buf, mode)); buf = ""; mode = None if mode == "c" else "c"; i += 1; continue
        buf += text[i]; i += 1
    tokens.append((buf, mode))
    for t, m in tokens:
        if not t:
            continue
        r = p.add_run(t); r.italic = italic
        if m == "b":
            r.bold = True
        if m == "c":
            r.font.name = "Consolas"; r.font.size = Pt(10); r.font.color.rgb = RGBColor(0xC7, 0x25, 0x4E)
        if color:
            r.font.color.rgb = color
        if size:
            r.font.size = Pt(size)
    if align:
        p.alignment = align
    return p


def bullets(items, style="List Bullet"):
    for it in items:
        para(it).style = doc.styles[style]


def code(text):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(4); p.paragraph_format.space_after = Pt(10); p.paragraph_format.line_spacing = 1.0
    shade(p._p, "F4F6F8"); border(p, color="D0D7DE", sides=("top", "left", "bottom", "right"), size=6)
    lines = text.strip("\n").split("\n")
    for n, line in enumerate(lines):
        r = p.add_run(line); r.font.name = "Consolas"; r.font.size = Pt(9)
        if n < len(lines) - 1:
            r.add_break()


def callout(label, text, fill="E8F7FD", bar="29B5E8"):
    p = doc.add_paragraph(); shade(p._p, fill); border(p, color=bar, sides=("left",))
    p.paragraph_format.left_indent = Inches(0.15)
    r = p.add_run(f"{label}  "); r.bold = True; r.font.color.rgb = DNAVY
    p.add_run(text)


def figure(i):
    fig_id, cap, path = FIGS[i]
    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.add_run().add_picture(path, width=Inches(6.5))
    c = para(f"{fig_id}: {cap}", italic=True, color=DGREY, size=9.5, align=WD_ALIGN_PARAGRAPH.CENTER)
    c.paragraph_format.space_after = Pt(12)


def table(rows, widths=None, bold_last_col=False):
    t = doc.add_table(rows=len(rows), cols=len(rows[0])); t.style = "Table Grid"; t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, row in enumerate(rows):
        for j, val in enumerate(row):
            cell = t.cell(i, j); cell.text = ""
            run = cell.paragraphs[0].add_run(val); run.font.size = Pt(9.5); run.font.name = "Helvetica"
            if i == 0:
                run.bold = True; run.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF); shade(cell._tc, "11294D")
            else:
                if i % 2 == 0:
                    shade(cell._tc, "F4F6F8")
                if bold_last_col and j == len(row) - 1:
                    run.bold = True; run.font.color.rgb = DNAVY
            if widths:
                cell.width = Inches(widths[j])
    doc.add_paragraph()


# --- Title ------------------------------------------------------------------
para("A companion to the Tokenomics in Snowflake Cortex Code series", italic=True, color=DGREY, size=10)
heading("Right Model, Right Job: Putting AI on Every Row with Snowflake Decision", 0)
para("AI is moving from occasional questions into the pipelines that run every day. I tested Snowflake's new "
     "purpose-built decision model on 60 support tickets to see what that looks like in accuracy, tokens and credits.",
     italic=True, color=DGREY, size=13)
figure(0)

# --- Why --------------------------------------------------------------------
heading("From building pipelines to running AI inside them", 1)
para("In my Tokenomics series, I measured the tokens an AI assistant uses while it **helps build** a data pipeline. "
     "This post looks at the other side: AI that **runs inside** the pipeline, on every row, every time it runs.")
para("Inside a pipeline, the question changes. A single call costs very little either way. What matters is the "
     "**cost per row**, because a pipeline may make the same small decision millions of times: which team owns this "
     "ticket, what kind of document this is, whether this record needs a person to look at it.")
para("Snowflake Decision is built for exactly that kind of work.")

# --- What it is -------------------------------------------------------------
heading("What Snowflake Decision is", 1)
para("Snowflake Decision is a model available through `AI_COMPLETE` (public preview since 20 November 2026). Instead "
     "of free-form text, it returns **structured answers with probabilities**. You give it the content to evaluate "
     "(the `state`) and a set of typed questions:")
table([
    ["Question type", "What it answers", "What it returns"],
    ["choice", "Which of these options applies?", "The selected option, a probability for each option, and a confidence value"],
    ["score", "Where does this sit on an ordered scale?", "A probability-weighted level, a probability per level, and confidence"],
    ["noul (true or false)", "Is this statement true?", "The probability that the statement is true"],
], widths=[1.5, 2.3, 2.7])
para("One call can ask several questions about the same content, and one SQL statement can process a whole table. "
     "Your SQL or application then decides what happens next.")

# --- The test ---------------------------------------------------------------
heading("Same tickets, same questions, three models", 1)
para("I wrote 60 support tickets and labelled each one myself: 15 each for **billing**, **technical**, **sales** and "
     "**account**, with 9 marked as urgent. A few were deliberately borderline, such as a payment API error "
     "(technical, not billing) or a lost administrator (account, and urgent).")
para("Each model received the same topic descriptions and the same definition of urgent. I asked two questions per "
     "ticket in one call:")
bullets(["**Topic:** which team should handle the ticket?",
         "**Urgent:** does it need immediate action because service is down, access is about to be lost, or there is "
         "a security risk?"])
table([
    ["Model", "Type", "How it answered"],
    ["Snowflake Decision", "Purpose-built decision model", "Structured answers with probabilities"],
    ["Llama 3.1 8B", "Small general-purpose model", "JSON text, parsed in SQL"],
    ["Claude Sonnet 4.6", "Large general-purpose model", "JSON text, parsed in SQL"],
], widths=[1.8, 2.3, 2.4])
para("This is the Snowflake Decision call:")
code("""SELECT ticket_id,
  AI_COMPLETE(model => 'snowflake-decision', prompt => TO_JSON({
    'state': ticket_text,
    'questions': {
      'topic':  {'type': 'choice', 'instructions': 'Which team should handle this support ticket?',
                 'criteria': {'billing':   'Charges, invoices, payments, refunds, billing details',
                              'technical': 'Bugs, errors, outages, integrations, performance, security incidents',
                              'sales':     'Pricing, quotes, plans, upgrades, demos, new purchases',
                              'account':   'Users, logins, admin rights, ownership, profile and workspace settings'}},
      'urgent': {'type': 'noul', 'instructions': 'The ticket needs immediate action because service is down,
                 access is about to be lost, or there is a security risk'}}}),
    show_details => TRUE) AS resp
FROM tickets;""")
para("Following the lesson from Part 3, I ran every model twice. Tokens come from `show_details`, and credits come "
     "from `SNOWFLAKE.ACCOUNT_USAGE.CORTEX_AI_FUNCTIONS_USAGE_HISTORY`. The token counts in both sources matched exactly.")

# --- Accuracy ---------------------------------------------------------------
heading("Accuracy: all three models did well", 1)
para("Every model returned a usable answer for all 60 tickets in both runs, and all three classified the topic "
     "correctly at least 96.7% of the time.")
figure(1)
table([
    ["Model", "Topic, run 1", "Topic, run 2", "Urgent, run 1", "Urgent, run 2"],
    ["Snowflake Decision", "98.3%", "98.3%", "91.7%  (95.0% at 0.7)", "91.7%  (96.7% at 0.7)"],
    ["Llama 3.1 8B", "96.7%", "98.3%", "91.7%", "91.7%"],
    ["Claude Sonnet 4.6", "100.0%", "100.0%", "96.7%", "95.0%"],
], widths=[1.6, 1.1, 1.1, 1.4, 1.4])
para("With 60 tickets, one ticket is worth 1.7 percentage points, so the models are within one to three tickets of "
     "each other. Claude Sonnet 4.6 was the most accurate overall. Snowflake Decision missed one topic: it routed "
     "\"I cannot receive the SMS code after enabling two-factor authentication\" to account rather than technical, a "
     "ticket that reasonable people could route either way.")
callout("Note:", "Snowflake Decision returns a probability for urgent, not a yes or no, so the cut-off is yours to "
        "choose. At 0.5 it matched Llama 3.1 8B; at 0.7 it reached 95.0% and 96.7% in the two runs. I chose the "
        "cut-off on this same sample, so treat it as an illustration and pick yours on your own data.")

# --- Credits ----------------------------------------------------------------
heading("Credits: where the difference shows", 1)
para("For the 60 tickets, the three models used **0.00034**, **0.0014** and **0.024** credits. Those are tiny "
     "numbers on their own. They become meaningful when the same decision runs on every row of a growing table.")
figure(2)
table([
    ["Model", "Credits for 60 tickets", "Credits per 1,000 tickets", "Credits per 1 million tickets"],
    ["Snowflake Decision", "0.00034", "0.0056", "5.6"],
    ["Llama 3.1 8B", "0.0014", "0.023", "22.7"],
    ["Claude Sonnet 4.6", "0.024", "0.41", "405.1"],
], widths=[1.6, 1.6, 1.6, 1.7], bold_last_col=True)
para("The projection assumes tickets of a similar length and scales the measured credits in a straight line. On "
     "that basis, the same two decisions on a million tickets would use about 4 times fewer credits than the small "
     "general-purpose model, and about 70 times fewer than the large one.")

heading("Why it costs less, even though it reads more", 2)
para("Snowflake Decision actually used **more** tokens per ticket: about 268 input tokens, because the question "
     "definitions travel with every row, compared with 152 to 155 for the other two. The difference is on the other "
     "side of the call:")
bullets(["It **writes almost nothing**: 2 output tokens per ticket, compared with 14 to 20 for the general-purpose "
         "models writing JSON.",
         "Its **rate per token is lower**: about 0.021 credits per million tokens in this test, against 0.13 and 2.4 "
         "for the other two (blended input and output rates, derived from my own usage)."])
figure(3)
para("This echoes the lesson from the Tokenomics series: **the type of token matters as much as the count**. A model "
     "that answers with a probability instead of a sentence avoids most output tokens altogether.")

# --- Probabilities ----------------------------------------------------------
heading("Probabilities you can act on", 1)
para("The most useful part of the test was not the cost. It was what the probabilities let a pipeline do.")
heading("Choose your own urgency trade-off", 2)
para("Because urgent comes back as a probability, one setting moves the balance between catching every urgent "
     "ticket and raising false alarms:")
figure(4)
bullets(["At **0.3**, all 9 urgent tickets were caught, with 10 false alarms.",
         "At **0.7**, 8 of 9 were caught, with 2 false alarms.",
         "At **0.85**, there were no false alarms, but only 4 of 9 urgent tickets were caught."])
para("A support desk that cannot miss an outage would choose a low cut-off. A team that pages an engineer for every "
     "alert would choose a higher one. The model stays the same; the business rule changes.")

heading("Send uncertain tickets to a person", 2)
para("The topic answer comes with a confidence value. Routing low-confidence tickets to human review turns accuracy "
     "into a rule you control:")
figure(5)
para("With a minimum confidence of **0.65**, about a quarter of the tickets went to review, the one misrouted ticket "
     "was among them, and every ticket routed automatically was correct. A lower setting sends fewer tickets to "
     "review in exchange for a small number of routing errors.")

# --- Where it fits ----------------------------------------------------------
heading("Where it fits", 1)
para("Snowflake Decision does not replace general-purpose models. It handles the many small, structured choices, "
     "and leaves the work that needs reasoning or writing to the models built for it:")
figure(6)
table([
    ["Use Snowflake Decision for", "Use a general-purpose model for"],
    ["Routing tickets, documents and requests", "Drafting replies and summaries"],
    ["Scoring against a rubric (priority, risk, quality)", "Extracting detailed fields (or AI_EXTRACT)"],
    ["True-or-false checks across a whole table", "Multi-step reasoning and explanations"],
    ["Choosing a tool or agent for a request", "Open-ended questions"],
], widths=[3.25, 3.25])
para("In this test, both kinds of model could have done the classification. The difference was in how the answer "
     "came back and what it cost per row, which matters most when the decision runs on every record.")

heading("A note on speed", 2)
para("Snowflake publishes a processing time of about 1.58 milliseconds per row. My 60-row runs finished in a few "
     "seconds for every model, and the timings varied between runs, so a sample this small cannot confirm or "
     "challenge that figure. I would test speed on a much larger table.")

# --- Lessons ----------------------------------------------------------------
heading("Lessons learned", 1)
lessons = [
    ("Match the model to the job.", "For structured decisions on every row, a purpose-built model gave accuracy "
     "close to a large general-purpose model at a small fraction of the credits."),
    ("Think in cost per row.", "Measure a small sample, then multiply by the rows your pipeline will really process."),
    ("Count output, not just input.", "Decision read more tokens but wrote almost none, and that is where the saving came from."),
    ("Use the probabilities.", "Cut-offs and confidence values let you tune each workflow without changing the model."),
    ("Keep people in the loop.", "Send low-confidence answers to review; it costs little and protects accuracy."),
    ("Run the test twice.", "Accuracy held across runs; timing did not, so I left speed claims out."),
]
for i, (h, b) in enumerate(lessons, 1):
    para(f"**{i}. {h}** {b}")

# --- Try it -----------------------------------------------------------------
heading("Try it yourself", 1)
para("Your account needs `CORTEX_ENABLED_CROSS_REGION` set to `AWS_US`, `AWS_GLOBAL` or `ANY_REGION`. After a run, "
     "this query shows the tokens and credits for each model:")
code("""SELECT model_name, query_id, credits, metrics
FROM SNOWFLAKE.ACCOUNT_USAGE.CORTEX_AI_FUNCTIONS_USAGE_HISTORY
WHERE start_time >= DATEADD('day', -1, CURRENT_TIMESTAMP())
  AND function_name = 'AI_COMPLETE'
ORDER BY start_time DESC;""")

# --- Closing ----------------------------------------------------------------
heading("Closing thought", 1)
para("The Tokenomics series showed that what you send to a model matters as much as what you ask. This test adds a "
     "companion idea: **which model you send it to matters too.**")
para("Snowflake Decision makes it practical to put a decision on every row, with answers your pipeline can act on "
     "and a cost that stays small as the data grows. Use it for the many small choices, and save the larger models "
     "for the work that needs them.")
para("**Right model, right job.**")

# --- Method -----------------------------------------------------------------
heading("About this test", 2)
para("60 synthetic, hand-labelled tickets; one account in AWS US West 2; each model run twice on 6 December 2026. "
     "Credits are from run 1 in CORTEX_AI_FUNCTIONS_USAGE_HISTORY; per-million projections are linear. Rates are "
     "derived from my own usage, not published prices; check the Snowflake Service Consumption Table for pricing. "
     "Snowflake Decision is in public preview, so behaviour and pricing may change.", italic=True, color=DGREY, size=10)

heading("References", 2)
refs = [
    "Snowflake documentation: Cortex AI Functions: Snowflake Decision — https://docs.snowflake.com/en/user-guide/snowflake-cortex/snowflake-decision",
    "Snowflake release note: AI_COMPLETE adds support for Snowflake Decision (Preview), 20 November 2026 — https://docs.snowflake.com/en/release-notes/2026/other/2026-11-20-ai-complete-snowflake-decision-public-preview",
    "Snowflake blog: Integrate AI into Every Pipeline with Snowflake Decision — https://www.snowflake.com/en/blog/integrate-ai-every-pipeline-snowflake-decision/",
    "Snowflake documentation: AI_COMPLETE — https://docs.snowflake.com/en/sql-reference/functions/ai_complete",
    "Snowflake Service Consumption Table — https://www.snowflake.com/legal-files/CreditConsumptionTable.pdf",
    "Tokenomics in Snowflake Cortex Code, Parts 1–3 — [insert links]",
]
for r in refs:
    para(r, size=10)

doc_out = os.path.join(WS, "Snowflake_Decision_Right_Model_Right_Job_Blog.docx")
doc.save(doc_out)
print("Saved:", doc_out)
print("Saved:", deck_out)
print("Figures:", ASSETS)

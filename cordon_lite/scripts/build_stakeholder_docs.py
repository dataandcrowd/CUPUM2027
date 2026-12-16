"""Build figures, .docx and .pptx for the stakeholder note from docs/stakeholder/*.csv."""
from pathlib import Path
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from pptx import Presentation
from pptx.util import Inches, Pt as PPt
from pptx.dml.color import RGBColor as PRGB

D = Path(__file__).resolve().parents[1] / "docs" / "stakeholder"
q2 = pd.read_csv(D / "q2_summary.csv")
q5 = pd.read_csv(D / "q5a_summary.csv")
COL = {"Rule": "#2a78d6", "LLM": "#eb6834"}
INK, MUTED, GRID = "#1f1f1e", "#6b6a64", "#e4e3de"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10, "axes.edgecolor": GRID,
                     "axes.labelcolor": INK, "xtick.color": MUTED, "ytick.color": MUTED})

def style(ax):
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    ax.yaxis.grid(True, color=GRID, lw=0.8); ax.set_axisbelow(True)
    ax.tick_params(length=0)

# Figure 1: car->PT cars/day
fig, ax = plt.subplots(figsize=(7, 3.6), dpi=200)
sc = ["NZ$6", "NZ$18"]; w = 0.36
for i, arm in enumerate(["Rule", "LLM"]):
    g = q2[q2.arm == arm].set_index("scenario").loc[sc]
    xs = [k + (i - 0.5) * (w + 0.02) for k in range(2)]
    ax.bar(xs, g.car_to_pt_cars, w, color=COL[arm], label=f"{arm} decider")
    ax.errorbar(xs, g.car_to_pt_cars, yerr=[g.car_to_pt_cars - g.car_to_pt_cars_min,
                g.car_to_pt_cars_max - g.car_to_pt_cars], fmt="none", ecolor=INK, lw=1, capsize=3)
    for x, v in zip(xs, g.car_to_pt_cars):
        ax.text(x, v + 300, f"{round(v, -1):,.0f}", ha="center", va="bottom", color=INK, fontsize=9)
ax.set_xticks(range(2)); ax.set_xticklabels([f"{s} peak charge" for s in sc])
ax.set_ylabel("Cars a day moving to PT"); ax.set_ylim(0, 14000)
ax.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: f"{v:,.0f}"))
style(ax); ax.legend(frameon=False, loc="upper left")
ax.set_title("Drivers who switch from car to public transport", loc="left", color=INK, fontsize=11)
fig.tight_layout(); fig.savefig(D / "fig_q2_car_to_pt.png"); plt.close(fig)

# Figure 2: by quintile, two panels
fig, axes = plt.subplots(1, 2, figsize=(9, 3.8), dpi=200, sharey=True)
for ax, s in zip(axes, sc):
    for i, arm in enumerate(["Rule", "LLM"]):
        g = q5[(q5.scenario == s) & (q5.arm == arm)].sort_values("vot_quintile")
        xs = g.vot_quintile + (i - 0.5) * (w + 0.02)
        ax.bar(xs, g.car_to_pt_share * 100, w, color=COL[arm], label=f"{arm} decider")
        ax.errorbar(xs, g.car_to_pt_share * 100, yerr=[(g.car_to_pt_share - g.ci_low) * 100,
                    (g.ci_high - g.car_to_pt_share) * 100], fmt="none", ecolor=INK, lw=0.8, capsize=2)
    ax.set_xticks(range(1, 6)); ax.set_xticklabels(["Q1\nlowest", "Q2", "Q3", "Q4", "Q5\nhighest"])
    ax.set_title(f"{s} peak charge", loc="left", color=INK, fontsize=11); ax.set_ylim(0, 80)
    ax.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: f"{v:.0f}%"))
    style(ax)
axes[0].set_ylabel("Share of drivers switching to PT"); axes[0].legend(frameon=False, loc="upper right")
fig.supxlabel("Value-of-time fifth (income proxy)", color=INK, fontsize=10)
fig.tight_layout(); fig.savefig(D / "fig_q5a_quintile.png"); plt.close(fig)

# ---------- tables used by both documents ----------
order = [("NZ$6", "Rule"), ("NZ$6", "LLM"), ("NZ$18", "Rule"), ("NZ$18", "LLM")]
pct = lambda v: f"{v*100:.1f}%"
share_rows = [[s, a, pct(r.car_share_base), pct(r.car_share_charge), pct(r.pt_share_base),
               pct(r.pt_share_charge), pct(r.wfh_share_charge)]
              for s, a in order for r in [q2[(q2.scenario == s) & (q2.arm == a)].iloc[0]]]
share_hdr = ["Charge", "Decider", "Car before", "Car with charge", "PT before", "PT with charge", "WFH with charge"]
r10 = lambda v: f"{round(v, -1):,.0f}"
shift_rows = [[s, a, r10(r.car_to_pt_cars), f"{r10(r.car_to_pt_cars_min)} to {r10(r.car_to_pt_cars_max)}",
               f"{r.car_to_pt_share_of_drivers*100:.0f}%", r10(r.car_to_wfh_cars)]
              for s, a in order for r in [q2[(q2.scenario == s) & (q2.arm == a)].iloc[0]]]
shift_hdr = ["Charge", "Decider", "Car to PT, cars/day", "Range over seeds", "Share of drivers", "Car to WFH, cars/day"]
qrows = []
for q in range(1, 6):
    g = q5[q5.vot_quintile == q]
    lab = {1: "Q1 (lowest)", 5: "Q5 (highest)"}.get(q, f"Q{q}")
    row = [lab, f"{g.vot_median_nzd_h.iloc[0]:.1f}"]
    for s, a in order:
        row.append(f"{g[(g.scenario == s) & (g.arm == a)].car_to_pt_share.iloc[0]*100:.0f}%")
    qrows.append(row)
abs_hdr = ["VoT fifth", "Cars driving in before the charge", "Cars a day moving to PT", "Share"]
_g = q5[(q5.scenario == "NZ$6") & (q5.arm == "Rule")].sort_values("vot_quintile")
abs_rows = [[{1: "Q1 (lowest)", 5: "Q5 (highest)"}.get(int(r.vot_quintile), f"Q{int(r.vot_quintile)}"),
             r10(r.car_base_cars), r10(r.car_to_pt_cars), f"{r.car_to_pt_share*100:.0f}%"] for r in _g.itertuples()]
abs_rows.append(["Total", r10(_g.car_base_cars.sum()), r10(_g.car_to_pt_cars.sum()),
                 f"{_g.car_to_pt_cars.sum() / _g.car_base_cars.sum() * 100:.0f}%"])
q_hdr = ["VoT fifth", "Median VoT (NZ$/h)", "NZ$6 Rule", "NZ$6 LLM", "NZ$18 Rule", "NZ$18 LLM"]

TITLE = "Auckland city-centre cordon charge: mode shift and who shifts"
SUB = "Cordon-Lite agent-based model. Results note for questions 2 and 5a. 30 November 2026."
KEY = [
    ("Car to public transport (Q2). ", "At a NZ$6 morning peak charge about 4,160 of the 19,000 cars that drive in move to public transport, about 1 in 5 (22%). At NZ$18 it is about 9,050 cars a day, nearly half (48%)."),
    ("LLM decider gives a larger response. ", "With a large language model choosing instead of the calibrated rule: about 5,780 cars a day at NZ$6 and 12,330 at NZ$18. Rule = central estimate, LLM = upper sensitivity."),
    ("Who shifts (Q5a). ", "Strongly graded by value of time (income proxy). At NZ$6, 34% of drivers in the lowest fifth switch to PT against 12% in the highest. Higher value-of-time commuters mostly keep driving and pay."),
    ("Not covered. ", "Ethnicity (no attribute in the model). Value-of-time groups are synthetic, not linked to real incomes or home areas."),
]
CAVEATS = [
    "Population is car commuters into the city centre in the AM peak; people who already walk, cycle or take PT are mostly outside it.",
    "Value of time is a proxy, not income. It is drawn independently of home location, so it is not linked to NZDep or real household incomes. The LLM is not told an income.",
    "Ten days is a short-run response; moving house or job and car ownership are not modelled.",
    "Fixed routes: the model cannot show diversion from motorways to local streets (Q3).",
    "The rule decider is calibrated, the LLM is not; its larger response is a sensitivity, not a forecast.",
    "No emissions module (Q4) and no ethnicity attribute (Q5b). Both could be approximated in post-processing.",
]
METHOD = [
    "950 commuters driving into the Auckland city centre (SA3) in the AM peak: a 5% sample (proxy). The drivers before the charge (about 85%) are scaled to the observed 19,000 cars, about 23.4 cars per driving agent.",
    "Home locations from 2023 Census journey-to-work by SA2; congested roads calibrated to NZTA counts and the TomTom index; queues at cordon gates.",
    "Each morning a commuter drives (choosing a time), takes PT or works from home. Walking and cycling are not options.",
    "10 weekdays: no charge on days 1-5, time-of-use charge from day 6. Compare days 2-5 with days 6-10. Mean of three seeds.",
    "Two deciders: a calibrated rule (random-utility choice over generalised cost) and an LLM (Claude Sonnet) that reads the commuter's situation and gives a reason.",
]

# ---------- DOCX ----------
doc = Document()
st = doc.styles["Normal"]; st.font.name = "Calibri"; st.font.size = Pt(10.5)
doc.add_heading(TITLE, 0)
p = doc.add_paragraph(SUB); p.runs[0].italic = True
doc.add_heading("Summary", 1)
for b, t in KEY:
    p = doc.add_paragraph(style="List Bullet"); p.add_run(b).bold = True; p.add_run(t)

def table(hdr, rows, bold_col=None):
    t = doc.add_table(rows=1, cols=len(hdr)); t.style = "Light Grid Accent 1"
    for c, h in zip(t.rows[0].cells, hdr):
        c.text = h; c.paragraphs[0].runs[0].bold = True
    for r in rows:
        cells = t.add_row().cells
        for c, v in zip(cells, r):
            c.text = str(v)
    for row in t.rows:
        for c in row.cells:
            for pp in c.paragraphs:
                for rr in pp.runs:
                    rr.font.size = Pt(9)
    doc.add_paragraph()

doc.add_heading("1. What the model is", 1)
for m in METHOD:
    doc.add_paragraph(m, style="List Bullet")
doc.add_heading("2. Car to public transport (Q2)", 1)
doc.add_paragraph("Mode shares, mean of three seeds.")
table(share_hdr, share_rows)
doc.add_paragraph("A commuter shifts when their usual mode (the mode on most days) was car before the charge and PT with it. Counts are scaled so that drivers before the charge equal the observed 19,000 cars. No commuter moved from PT to car.")
table(shift_hdr, shift_rows)
doc.add_picture(str(D / "fig_q2_car_to_pt.png"), width=Cm(15))
doc.add_paragraph("Error bars: lowest and highest of the three seeds.").runs[0].italic = True
doc.add_heading("3. Who shifts, by value of time (Q5a)", 1)
doc.add_paragraph("The model has no income variable. Each commuter has a value of time (NZ$/h, lognormal as in the Auckland pricing model the study builds on). Value of time rises with income in transport appraisal, so its fifths serve as a socio-economic proxy.")
doc.add_paragraph("Share of drivers who switch to public transport (three seeds pooled; 95% intervals about +/- 4 points).")
table(q_hdr, qrows)
doc.add_picture(str(D / "fig_q5a_quintile.png"), width=Cm(16))
doc.add_paragraph("Cars a day, NZ$6 charge, rule decider.")
table(abs_hdr, abs_rows)
for t in ["Lower value-of-time commuters change behaviour; higher value-of-time commuters pay. At NZ$6 the lowest fifth is almost three times as likely to leave the car as the highest, under both deciders.",
          "At NZ$18 the highest fifth turns to working from home rather than PT under the rule (26% of Q5 drivers, against 5% of Q1).",
          "12% (Q5) to 17% (Q1) of commuters have no realistic alternative to the car. Excluding them, the NZ$6 rule shift is 42% in Q1 and 14% in Q5.",
          "Equity reading: the charge reduces traffic mainly by moving lower value-of-time commuters to PT. Whether that is a burden or a benefit depends on PT quality on their corridor; the model reports the trade, not the welfare outcome."]:
    doc.add_paragraph(t, style="List Bullet")
doc.add_heading("4. Caveats", 1)
for c in CAVEATS:
    doc.add_paragraph(c, style="List Number")
doc.save(D / "cordon_charge_mode_shift.docx")

# ---------- PPTX ----------
prs = Presentation(); prs.slide_width, prs.slide_height = Inches(13.333), Inches(7.5)
BLANK = prs.slide_layouts[6]
def tb(sl, x, y, w, h, text, size=18, bold=False, color=INK):
    box = sl.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h)); tf = box.text_frame; tf.word_wrap = True
    r = tf.paragraphs[0].add_run(); r.text = text; r.font.size = PPt(size); r.font.bold = bold
    r.font.color.rgb = PRGB.from_string(color.lstrip("#")); return tf
def bullets(sl, x, y, w, h, items, size=16):
    tf = sl.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h)).text_frame; tf.word_wrap = True
    for i, it in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph(); p.space_after = PPt(8)
        if isinstance(it, tuple):
            r = p.add_run(); r.text = "• " + it[0]; r.font.bold = True; r.font.size = PPt(size)
            r = p.add_run(); r.text = it[1]; r.font.size = PPt(size)
        else:
            r = p.add_run(); r.text = "• " + it; r.font.size = PPt(size)
def slide(title):
    sl = prs.slides.add_slide(BLANK); tb(sl, 0.6, 0.35, 12, 0.9, title, 28, True); return sl
def ptable(sl, hdr, rows, x, y, w, size=13):
    t = sl.shapes.add_table(len(rows) + 1, len(hdr), Inches(x), Inches(y), Inches(w), Inches(0.4 * (len(rows) + 1))).table
    for j, h in enumerate(hdr):
        t.cell(0, j).text = h
    for i, r in enumerate(rows, 1):
        for j, v in enumerate(r):
            t.cell(i, j).text = str(v)
    for row in t.rows:
        for c in row.cells:
            for p in c.text_frame.paragraphs:
                for r in p.runs:
                    r.font.size = PPt(size)

sl = prs.slides.add_slide(BLANK)
tb(sl, 0.8, 2.4, 11.5, 1.6, TITLE, 36, True)
tb(sl, 0.8, 4.1, 11.5, 0.8, "Mode shift to public transport and who shifts, by value of time", 20, color=MUTED)
tb(sl, 0.8, 4.8, 11.5, 0.8, "Cordon-Lite agent-based model · 30 November 2026", 16, color=MUTED)
sl = slide("Key findings"); bullets(sl, 0.7, 1.4, 12, 5.5, KEY, 18)
sl = slide("The model in one slide"); bullets(sl, 0.7, 1.4, 12, 5.5, METHOD, 18)
sl = slide("Q2. How many switch from car to public transport")
sl.shapes.add_picture(str(D / "fig_q2_car_to_pt.png"), Inches(0.5), Inches(1.4), width=Inches(7.2))
bullets(sl, 7.9, 1.6, 5.0, 5, ["NZ$6: about 4,160 of 19,000 cars a day (rule), 22%.",
        "NZ$18: about 9,050 cars a day (rule), 48%.",
        "LLM decider: 5,780 and 12,330, an upper sensitivity.",
        "Nobody moved from PT back to car.",
        "Drivers before the charge = 19,000 cars; error bars = range over 3 seeds."], 16)
sl = slide("Q2. Mode shares before and with the charge")
ptable(sl, share_hdr, share_rows, 0.6, 1.5, 12.1, 14)
ptable(sl, shift_hdr, shift_rows, 0.6, 4.2, 12.1, 14)
sl = slide("Q5a. Who switches: graded by value of time (income proxy)")
sl.shapes.add_picture(str(D / "fig_q5a_quintile.png"), Inches(0.4), Inches(1.3), width=Inches(8.4))
bullets(sl, 9.0, 1.5, 4.0, 5.5, ["At NZ$6: 34% of Q1 drivers switch vs 12% of Q5.",
        "Lower VoT changes behaviour; higher VoT pays and drives.",
        "At NZ$18, Q5 turns to working from home (rule).",
        "12-17% have no realistic car alternative (trades)."], 15)
sl = slide("Q5a. Share of drivers switching to PT by value-of-time fifth")
ptable(sl, q_hdr, qrows, 0.6, 1.3, 12.1, 14)
sl2 = slide("Q5a. Cars a day by value-of-time fifth (NZ$6, rule)")
ptable(sl2, abs_hdr, abs_rows, 0.6, 1.4, 12.1, 16)
tb(sl, 0.6, 4.4, 12, 1.5, "Three seeds pooled; 95% intervals about ±4 points. Value of time is synthetic (lognormal), not linked to real household income, NZDep or home area.", 14, color=MUTED)
sl = slide("Caveats and what the model cannot answer"); bullets(sl, 0.7, 1.4, 12, 5.8, CAVEATS, 16)
prs.save(D / "cordon_charge_mode_shift.pptx")
print("done")

# ---------- Figure 3: one simple chart to sit beside the Q5 paragraph (rule decider only) ----------
fig, ax = plt.subplots(figsize=(7, 3.8), dpi=250)
g = q5[(q5.scenario == "NZ$6") & (q5.arm == "Rule")].sort_values("vot_quintile")
ax.bar(g.vot_quintile, g.car_to_pt_share * 100, 0.6, color="#2a78d6")
for x, v in zip(g.vot_quintile, g.car_to_pt_share * 100):
    ax.text(x, v + 0.8, f"{v:.0f}%", ha="center", va="bottom", color=INK, fontsize=10)
ax.set_xticks(range(1, 6))
ax.set_xticklabels(["Lowest\n20%", "", "Middle\n20%", "", "Highest\n20%"])
ax.set_xlabel("Commuters grouped by value of travel time (income proxy)", color=INK)
ax.set_ylabel("Share of drivers")
ax.set_ylim(0, 40); ax.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: f"{v:.0f}%"))
style(ax)
ax.set_title("Drivers switching to public transport at a NZ$6 peak charge", loc="left", color=INK, fontsize=11)
fig.text(0.01, 0.01, "Cordon-Lite agent-based model. Based on a sample of 950 simulated commuters (a 5% proxy of the 19,000 cars entering the city centre\nin the AM peak). Income groups are synthetic, not real household incomes.",
         color=MUTED, fontsize=7)
fig.tight_layout(rect=(0, 0.06, 1, 1)); fig.savefig(D / "fig_q5_paragraph.png"); plt.close(fig)

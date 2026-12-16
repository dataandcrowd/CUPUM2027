"""Q5 chart for the stakeholder reply, in plotnine (Arial): rule decider, NZ$6, three seeds pooled.

Reads docs/stakeholder/q5a_summary.csv (scripts/stakeholder_shift_report.py); writes
docs/stakeholder/fig_q5_paragraph_plotnine.png. Run from cordon_lite/.
"""
from pathlib import Path

import pandas as pd
from plotnine import (aes, element_blank, element_line, element_rect, element_text, geom_col, geom_text,
                      ggplot, labs, scale_y_continuous, theme, theme_minimal)

D = Path(__file__).resolve().parents[1] / "docs" / "stakeholder"
BLUE, INK, INK2, GRID, BG = "#2a78d6", "#1c1b1a", "#52514e", "#e4e3df", "#ffffff"

q = pd.read_csv(D / "q5a_summary.csv")
d = q[(q.scenario == "NZ$6") & (q.arm == "Rule")].sort_values("vot_quintile").copy()
labels = ["Lowest 20%", "2nd", "Middle 20%", "4th", "Highest 20%"]
d["group"] = pd.Categorical(labels, categories=labels, ordered=True)
d["pct"] = d.car_to_pt_cars          # cars a day, base drivers scaled to 19,000, mean of three seeds
d["base_cars"] = d.car_base_cars
d["txt"] = d.pct.map(lambda v: f"{round(v, -1):,.0f}")
d["sub"] = [f"{100*sh:.0f}% of {round(b, -1):,.0f}" for sh, b in zip(d.car_to_pt_share, d.base_cars)]

p = (ggplot(d, aes("group", "pct"))
     + geom_col(width=0.62, fill=BLUE)
     + geom_text(aes(y="pct + 20", label="sub"), va="bottom", size=10.5, color=INK2, family="Arial")
     + geom_text(aes(y="pct + 110", label="txt"), va="bottom", size=13, fontweight="bold", color=INK,
                 family="Arial")
     + scale_y_continuous(limits=(0, 1550), breaks=[0, 250, 500, 750, 1000, 1250, 1500], labels=lambda b: [f"{v:,.0f}" for v in b],
                          expand=(0, 0))
     + labs(title="Cars a day moving to public transport at a NZ$6 peak charge",
            x="Commuters grouped by value of travel time (income proxy)", y="Cars a day",
            caption="Cordon-Lite agent-based model. Based on a sample of 950 simulated commuters, a 5% proxy.\n"
                    "Commuters who drive before the charge are scaled to the 19,000 cars entering the city centre in the AM peak.\n"
                    "Labels: cars moving to PT, and their share of the band's cars that drove in before the charge.\n"
                    "Total about 4,160 of 19,000 cars a day (22%).\n"
                    "Income groups are synthetic, not real household incomes.")
     + theme_minimal(base_size=13, base_family="Arial")
     + theme(plot_background=element_rect(fill=BG, color=BG),
             panel_background=element_rect(fill=BG, color=BG),
             panel_grid_major_x=element_blank(), panel_grid_minor=element_blank(),
             panel_grid_major_y=element_line(color=GRID, size=0.6),
             axis_line_x=element_line(color=INK2, size=0.8),
             axis_text=element_text(color=INK2, size=12), axis_title=element_text(color=INK2, size=12),
             plot_title=element_text(color=INK, size=15, ha="left"),
             plot_caption=element_text(color=INK2, size=9, ha="left", linespacing=1.4)))
p.save(D / "fig_q5_paragraph_plotnine.png", width=8, height=4.6, dpi=300, verbose=False)
print("saved")

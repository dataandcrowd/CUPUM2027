"""Stakeholder questions 2 (car -> PT shift) and 5a (by socio-economic group, VoT quintile proxy).

Reads runs/full_{R,H}-clock_s{1,2,3}[_peak18]; writes docs/stakeholder/*.csv.
Base = days 2-5, charge = days 6-10. Scaling (author decision 2026-11-30): the commuters who drive before
the charge (modal mode CAR over days 2-5) stand for the 19,000 cars that cross the cordon in the charged
morning hours, so each run has its own factor 19,000 / base drivers (about 23.4 cars per driver). The
model's own scaling (one agent = 20 cars, 950 x 20 = 19,000) counts the base PT riders too and gives
about 16,200 base cars. Shares do not depend on the scaling.
"""
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs" / "stakeholder"
CARS = 19000
BASE, CHG = (2, 5), (6, 10)
ARMS = {"R-clock": "Rule", "H-clock": "LLM"}
SCEN = {"": "NZ$6", "_peak18": "NZ$18"}


def wilson(k, n, z=1.96):
    if n == 0:
        return np.nan, np.nan
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return c - h, c + h


def modal(o, d0, d1):
    w = o[(o.day >= d0) & (o.day <= d1)]
    cnt = w.groupby(["agent_id", "mode"]).size().unstack(fill_value=0)
    for m in ("CAR", "PT", "WFH"):
        if m not in cnt:
            cnt[m] = 0
    return cnt[["CAR", "PT", "WFH"]].idxmax(axis=1)  # ties -> CAR first (conservative)


daily, trans, quint = [], [], []
for arm, arm_lbl in ARMS.items():
    for suf, sc in SCEN.items():
        for s in (1, 2, 3):
            run = ROOT / "runs" / f"full_{arm}_s{s}{suf}"
            if not run.exists():
                continue
            o = pd.read_csv(run / "outcomes.csv")
            p = pd.read_csv(run / "personas.csv").set_index("agent_id")
            a0, a1 = modal(o, *BASE), modal(o, *CHG)
            scale = CARS / int((a0 == "CAR").sum())
            key = dict(scenario=sc, arm=arm_lbl, seed=s, scale=scale)
            # day-level: mean daily trips by mode
            per_day = o.groupby(["day", "mode"]).size().unstack(fill_value=0).reindex(columns=["CAR", "PT", "WFH"], fill_value=0)
            b = per_day.loc[BASE[0]:BASE[1]].mean()
            c = per_day.loc[CHG[0]:CHG[1]].mean()
            daily.append({**key, **{f"{m}_base": b[m] for m in b.index}, **{f"{m}_charge": c[m] for m in c.index}})
            # agent-level transitions of modal mode
            t = pd.crosstab(a0, a1).reindex(index=["CAR", "PT", "WFH"], columns=["CAR", "PT", "WFH"], fill_value=0)
            trans.append({**key, **{f"{i}->{j}": int(t.loc[i, j]) for i in t.index for j in t.columns}})
            # by VoT quintile
            df = p[["vot_quintile", "must_drive", "vot"]].copy()
            df["base"], df["chg"] = a0.reindex(df.index), a1.reindex(df.index)
            for q, g in df.groupby("vot_quintile"):
                cars = g[g.base == "CAR"]
                quint.append({**key, "vot_quintile": int(q), "n_agents": len(g),
                              "vot_median": g.vot.median(), "must_drive_share": g.must_drive.mean(),
                              "car_base": len(cars), "car_base_cars": len(cars) * scale,
                              "car_to_pt": int((cars.chg == "PT").sum()),
                              "car_to_pt_cars": int((cars.chg == "PT").sum()) * scale,
                              "car_to_wfh": int((cars.chg == "WFH").sum()),
                              "car_base_flexible": int((~cars.must_drive).sum()),
                              "car_to_pt_flexible": int(((cars.chg == "PT") & ~cars.must_drive).sum())})

daily = pd.DataFrame(daily); trans = pd.DataFrame(trans); quint = pd.DataFrame(quint)
daily.to_csv(OUT / "q2_daily_by_seed.csv", index=False)
trans.to_csv(OUT / "q2_transitions_by_seed.csv", index=False)
quint.to_csv(OUT / "q5a_quintile_by_seed.csv", index=False)

# ---- summaries (mean over seeds, with min-max) ----
rows = []
for (sc, arm), g in daily.merge(trans, on=["scenario", "arm", "seed", "scale"]).groupby(["scenario", "arm"], sort=False):
    r = {"scenario": sc, "arm": arm, "seeds": len(g), "cars_per_driver": g.scale.mean()}
    S = g.scale
    for m in ("CAR", "PT", "WFH"):
        r[f"{m.lower()}_share_base"] = (g[f"{m}_base"] / 950).mean()
        r[f"{m.lower()}_share_charge"] = (g[f"{m}_charge"] / 950).mean()
    dcar = g.CAR_charge - g.CAR_base; dpt = g.PT_charge - g.PT_base
    r["daily_car_change_agents"] = dcar.mean()
    r["daily_pt_change_agents"] = dpt.mean()
    r["daily_pt_change_cars"] = (dpt * S).mean()
    r["daily_pt_change_cars_min"] = (dpt * S).min()
    r["daily_pt_change_cars_max"] = (dpt * S).max()
    r["car_drivers_base"] = (g["CAR->CAR"] + g["CAR->PT"] + g["CAR->WFH"]).mean()
    r["car_to_pt_agents"] = g["CAR->PT"].mean()
    r["car_to_pt_cars"] = (g["CAR->PT"] * S).mean()
    r["car_to_pt_cars_min"] = (g["CAR->PT"] * S).min()
    r["car_to_pt_cars_max"] = (g["CAR->PT"] * S).max()
    r["car_to_wfh_cars"] = (g["CAR->WFH"] * S).mean()
    r["pt_to_car_cars"] = (g["PT->CAR"] * S).mean()
    r["car_to_pt_share_of_drivers"] = (g["CAR->PT"] / (g["CAR->CAR"] + g["CAR->PT"] + g["CAR->WFH"])).mean()
    rows.append(r)
q2 = pd.DataFrame(rows).round(3)
q2.to_csv(OUT / "q2_summary.csv", index=False)

rows = []
for (sc, arm, q), g in quint.groupby(["scenario", "arm", "vot_quintile"], sort=False):
    k, n = g.car_to_pt.sum(), g.car_base.sum()
    kf, nf = g.car_to_pt_flexible.sum(), g.car_base_flexible.sum()
    lo, hi = wilson(k, n)
    rows.append({"scenario": sc, "arm": arm, "vot_quintile": q,
                 "vot_median_nzd_h": g.vot_median.mean(),
                 "must_drive_share": g.must_drive_share.mean(),
                 "car_base_agents_per_seed": n / len(g),
                 "car_to_pt_share": k / n, "ci_low": lo, "ci_high": hi,
                 "car_to_wfh_share": g.car_to_wfh.sum() / n,
                 "car_to_pt_share_excl_must_drive": kf / nf if nf else np.nan,
                 "car_to_pt_cars": g.car_to_pt_cars.mean(),
                 "car_base_cars": g.car_base_cars.mean()})
q5 = pd.DataFrame(rows).round(3)
q5.to_csv(OUT / "q5a_summary.csv", index=False)
pd.set_option("display.width", 250); pd.set_option("display.max_columns", 40)
print(q2.T); print(q5)

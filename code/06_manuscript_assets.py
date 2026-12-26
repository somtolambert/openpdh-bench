#!/usr/bin/env python3
"""06_manuscript_assets.py: every number, table and figure in the preprint.

Plain-language note: the preprint must say exactly what the released data say.
This script reads the release table and writes, into paper/manuscript/:
  manuscript_numbers.json   every number quoted in the text
  fig1..fig6 *.png          the six figures (300 dpi)
  OpenPDH-Bench_figures_and_tables.xlsx
                            the data behind every figure and table, with
                            Excel charts you can restyle and edit
Change the data, re-run this script, and the numbers, figures and workbook
follow. The Word manuscript is then rebuilt with tools/build_manuscript.py.

Usage: python code/06_manuscript_assets.py
"""
import json
import os
import sys

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pdh_equilibrium as t  # noqa: E402

ROOT = t.ROOT
OUT = os.path.join(ROOT, "paper", "manuscript")
os.makedirs(OUT, exist_ok=True)
D = pd.read_csv(os.path.join(ROOT, "data", "processed", "openpdh_measurements.csv"))
Q = pd.read_csv(os.path.join(ROOT, "data", "processed", "quoted_equilibrium_check.csv"))
SRC = pd.read_csv(os.path.join(ROOT, "data", "extraction", "sources.csv"))

BLUE, ORANGE, GREEN, INK, INK2, GRID = "#2a78d6", "#eb6834", "#1baf7a", "#0b0b0b", "#52514e", "#e4e3df"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 8.5, "axes.edgecolor": INK2,
                     "axes.labelcolor": INK, "xtick.color": INK2, "ytick.color": INK2})
FAMILY_ORDER = list(D["family"].value_counts().index)


def group(fam):
    if fam == "Pt-Sn":
        return "Pt–Sn"
    return "Other Pt-based" if fam.startswith("Pt") else "Pt-free"


D["group"] = D["family"].map(group)
D["electrified"] = D["heating_mode"] != "conventional"
INIT = D[D["time_on_stream_h"] <= 0.5].copy()
ATM_NO_COFEED = D[(D["y_H2_in"] == 0) & (D["y_C3H6_in"].fillna(0) == 0) & (D["pressure_bar"] < 1.05)]


def save(fig, name):
    p = os.path.join(OUT, name)
    fig.savefig(p, dpi=300, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    return p


def style(ax):
    ax.grid(color=GRID, lw=0.6)
    ax.set_axisbelow(True)
    ax.tick_params(direction="in", top=True, right=True)


# ---------------------------------------------------------------- numbers
def numbers():
    eta = D["approach_to_eq"]
    runs = D[D["kd_std_h-1"].notna()].groupby(["catalyst_id", "run_label"])
    tb = D["temperature_basis"].value_counts()
    w = D["whsv_h-1"].fillna(D["whsv_calc_h-1"])
    conv = Q[Q["quantity"] == "conversion"]
    off = conv[conv["difference_pp"].abs() > 2]
    yld = Q[Q["quantity"] == "propylene_yield"]
    above = D[D["above_eq_flag"] == True]  # noqa: E712
    yield_above = (D["yield_C3H6_calc_pct"] - D["X_eq_pct"] > 2).sum()
    n = {
        "n_points": len(D), "n_catalysts": D["catalyst_id"].nunique(), "n_papers": D["source_id"].nunique(),
        "n_verified": int(SRC["verified_by"].notna().sum()),
        "year_min": int(D["year"].min()), "year_max": int(D["year"].max()),
        "eta_median": round(eta.median(), 2), "eta_q1": round(eta.quantile(.25), 2), "eta_q3": round(eta.quantile(.75), 2),
        "eta_lt_025": int((eta < .25).sum()), "eta_gt_08": int((eta > .8).sum()), "eta_gt_09": int((eta > .9).sum()),
        "n_initial": len(INIT), "n_initial_papers": INIT["source_id"].nunique(),
        "initial_eta_median": round(INIT["approach_to_eq"].median(), 2), "initial_eta_gt_08": int((INIT["approach_to_eq"] > .8).sum()),
        "initial_by_group": INIT["group"].value_counts().to_dict(),
        "tb_bed": int(tb.get("bed_thermocouple", 0)), "tb_pyrometer": int(tb.get("pyrometer", 0)),
        "tb_setpoint": int(tb.get("setpoint", 0)), "tb_unreported": int(tb.get("unreported", 0)),
        "tb_unreported_pct": round(100 * tb.get("unreported", 0) / len(D)),
        "n_pressure_assumed": int(D["pressure_assumed"].sum()),
        "n_pressure_stated": int((~D["pressure_assumed"]).sum()),
        "n_table": int((D["value_origin"] == "table").sum()), "n_text": int((D["value_origin"] == "text").sum()),
        "n_h2_cofeed": int((D["y_H2_in"] > 0).sum()), "n_c3h6_cofeed": int((D["y_C3H6_in"].fillna(0) > 0).sum()),
        "n_1barg": int((D["pressure_bar"].round(3) == 2.013).sum()),
        "n_selectivity": int(D["selectivity_C3H6_pct"].notna().sum()),
        "T_min": D["temperature_C"].min(), "T_max": D["temperature_C"].max(),
        "y_min": D["y_C3H8_in"].min(), "y_max": D["y_C3H8_in"].max(),
        "by_heating": D["heating_mode"].value_counts().to_dict(),
        "whsv_reported": int((D["whsv_source"] == "reported").sum()), "whsv_computed": int((D["whsv_source"] == "computed").sum()),
        "whsv_eq12_extra": int((D["whsv_h-1"].isna() & D["whsv_calc_h-1"].notna()).sum()),
        "whsv_min": round(w.min(), 2), "whsv_max": round(w.max(), 1),
        "n_kd_runs": runs.ngroups,
        "n_fig2_points": len(ATM_NO_COFEED),
        "n_above": len(above), "above_conv_min": above["conversion_pct"].min(), "above_conv_max": above["conversion_pct"].max(),
        "above_eta_max": round(above["approach_to_eq"].max(), 2), "above_Xeq": above["X_eq_pct"].iloc[0] if len(above) else None,
        "above_yield_min": round(above["yield_C3H6_calc_pct"].min(), 1), "above_yield_max": round(above["yield_C3H6_calc_pct"].max(), 1),
        "above_yield_excess_max": round((above["yield_C3H6_calc_pct"] - above["X_eq_pct"]).max(), 1),
        "n_yield_above": int(yield_above),
        "n_quoted": len(Q), "n_quoted_conv": len(conv), "n_quoted_yield": len(yld),
        "n_quoted_conv_agree": int((conv["difference_pp"].abs() <= 2).sum()), "n_quoted_conv_off": len(off),
        "quoted_conv_off_min": round(off["difference_pp"].abs().min(), 1), "quoted_conv_off_max": round(off["difference_pp"].abs().max(), 1),
        "quoted_yield_diff": round(float(yld["difference_pp"].iloc[0]), 1) if len(yld) else None,
        "n_warnings": int(json.load(open(os.path.join(ROOT, "paper", "stats.json")))["dataset"]["n_warnings"]),
    }
    s10 = D[D["source_id"] == "S0010"]
    n["S0010_Xeq"] = s10["X_eq_pct"].iloc[0]
    n["S0010_Xeq_atm"] = round(t.eq_conversion(550, 1.01325, y_C3H8=0.4) * 100, 2)
    return n


# ---------------------------------------------------------------- tables
def table_family():
    rows = []
    for f in FAMILY_ORDER:
        g = D[D["family"] == f]
        rows.append([f, g["source_id"].nunique(), g["catalyst_id"].nunique(), len(g),
                     round(g["approach_to_eq"].median(), 3), round(g["approach_to_eq"].max(), 3)])
    rows.append(["All", D["source_id"].nunique(), D["catalyst_id"].nunique(), len(D),
                 round(D["approach_to_eq"].median(), 3), round(D["approach_to_eq"].max(), 3)])
    return pd.DataFrame(rows, columns=["Family", "N_src", "N_cat", "N_pts", "median_eta", "max_eta"])


def table_kd():
    rows = []
    for (cid, run), g in D[D["kd_std_h-1"].notna() & D["kd_reported_h-1"].notna()].groupby(["catalyst_id", "run_label"]):
        g = g.sort_values("time_on_stream_h")
        a, b = g.iloc[0], g.iloc[-1]
        rows.append([cid, a["source_id"], a["label_in_paper"], a["temperature_C"], a["conversion_pct"], b["conversion_pct"],
                     round(b["time_on_stream_h"] - a["time_on_stream_h"], 2), a["kd_reported_h-1"], a["kd_std_h-1"]])
    return pd.DataFrame(rows, columns=["catalyst_id", "source_id", "label", "T_C", "X0_pct", "Xf_pct", "dt_h", "kd_rep", "kd_std"])


def table_rf():
    g = D[D["source_id"] == "S0017"].copy()
    rows = []
    for mode, lab in (("radio_frequency", "RF"), ("conventional", "CH")):
        for c in sorted(g["regeneration_cycle"].dropna().unique()):
            r = g[(g["heating_mode"] == mode) & (g["regeneration_cycle"] == c)].sort_values("time_on_stream_h")
            a, b = r.iloc[0], r.iloc[-1]
            rows.append([lab, int(c), a["conversion_pct"], b["conversion_pct"], a["selectivity_C3H6_pct"], a["X_eq_pct"], a["kd_std_h-1"]])
    return pd.DataFrame(rows, columns=["Mode", "Cycle", "X0_pct", "Xf_pct", "S0_pct", "Xeq_pct", "kd_std"])


# ---------------------------------------------------------------- figures
TEMPS = list(range(400, 751, 5))
FIG1 = [("10% C3H8, 1 bar", dict(P_bar=1.0, y_C3H8=0.1), BLUE, "-", 2.0),
        ("Pure C3H8, 1 bar", dict(P_bar=1.0, y_C3H8=1.0), ORANGE, "-", 2.0),
        ("C3H8:H2 = 1:1, 1 bar", dict(P_bar=1.0, y_C3H8=0.5, y_H2=0.5), GREEN, "-", 2.0),
        ("Pure C3H8, 0.2 bar", dict(P_bar=0.2, y_C3H8=1.0), ORANGE, ":", 1.0),
        ("Pure C3H8, 3 bar", dict(P_bar=3.0, y_C3H8=1.0), ORANGE, "--", 1.0)]


def fig1():
    data = {"T_C": TEMPS}
    fig, ax = plt.subplots(figsize=(3.4, 2.7))
    for lab, kw, c, ls, lw in FIG1:
        y = [round(t.eq_conversion(T, **kw) * 100, 3) for T in TEMPS]
        data[lab] = y
        ax.plot(TEMPS, y, color=c, ls=ls, lw=lw, label=lab.replace("C3H8", "C$_3$H$_8$").replace("H2", "H$_2$"))
    ax.set(xlim=(400, 750), ylim=(0, 100), xlabel="Temperature (°C)", ylabel="$X_{eq}$ (%)")
    ax.legend(frameon=False, fontsize=6.5, loc="upper center", bbox_to_anchor=(0.5, -0.2), ncol=2)
    style(ax)
    save(fig, "fig1_equilibrium_curves.png")
    return pd.DataFrame(data)


def fig2():
    Ts = np.arange(400, 751, 10)
    ys = np.round(np.logspace(-2, 0, 41), 5)
    Z = np.array([[t.eq_conversion(T, 1.0, y_C3H8=y) * 100 for T in Ts] for y in ys])
    fig, ax = plt.subplots(figsize=(3.4, 2.7))
    cf = ax.contourf(Ts, ys, Z, levels=np.linspace(0, 100, 21), cmap="viridis")
    cs = ax.contour(Ts, ys, Z, levels=[25, 50, 75, 90], colors="white", linewidths=0.8)
    ax.clabel(cs, fmt="%d%%", fontsize=6)
    p = ATM_NO_COFEED
    ax.scatter(p["temperature_C"], p["y_C3H8_in"], s=14, facecolor="none", edgecolor="white", linewidth=0.9, zorder=4)
    ax.set_yscale("log")
    ax.set(xlabel="Temperature (°C)", ylabel="Inlet propane mole fraction")
    fig.colorbar(cf, ax=ax, label="$X_{eq}$ at 1 bar (%)", ticks=[0, 20, 40, 60, 80, 100])
    save(fig, "fig2_ceiling_map.png")
    grid = pd.DataFrame(np.round(Z, 2), index=ys, columns=Ts)
    pts = p[["measurement_id", "temperature_C", "y_C3H8_in", "pressure_bar", "X_eq_pct"]]
    return grid, pts


def fig3():
    fig, ax = plt.subplots(figsize=(3.4, 3.2))
    ax.plot([0, 100], [0, 100], "--", color=INK2, lw=1)
    for e in (0.5, 0.8):
        ax.plot([0, 100], [0, 100 * e], color="#bbbbbb", lw=0.8)
        ax.text(95, 95 * e + 2, f"η = {e}", fontsize=6.5, color=INK2, ha="right")
    for g, c in (("Pt–Sn", BLUE), ("Other Pt-based", ORANGE), ("Pt-free", GREEN)):
        s = INIT[INIT["group"] == g]
        ax.scatter(s[~s.electrified]["X_eq_pct"], s[~s.electrified]["conversion_pct"], s=8, color=c, label=f"{g} ({len(s)})")
        ax.scatter(s[s.electrified]["X_eq_pct"], s[s.electrified]["conversion_pct"], s=40, marker="D", facecolor="none", edgecolor=c, lw=1.3)
    ax.scatter([], [], s=40, marker="D", facecolor="none", edgecolor=INK2, label="Electrified heating")
    ax.set(xlim=(0, 100), ylim=(0, 100), xlabel="$X_{eq}$ at reported conditions (%)", ylabel="Reported initial conversion $X$ (%)")
    ax.set_aspect("equal")
    ax.legend(frameon=True, fontsize=6.5, loc="upper left")
    style(ax)
    save(fig, "fig3_initial_vs_ceiling.png")
    return INIT[["measurement_id", "family", "group", "heating_mode", "X_eq_pct", "conversion_pct", "approach_to_eq"]].sort_values(["group", "measurement_id"])


def fig4():
    rng = np.random.default_rng(7)
    rows = []
    fig, ax = plt.subplots(figsize=(3.4, 2.7))
    for i, f in enumerate(FAMILY_ORDER, start=1):
        g = D[D["family"] == f]
        x = i + rng.uniform(-0.18, 0.18, len(g))
        c = {"Pt–Sn": BLUE, "Other Pt-based": ORANGE, "Pt-free": GREEN}[group(f)]
        ax.scatter(x, g["approach_to_eq"], s=5, color=c)
        ax.plot([i - 0.3, i + 0.3], [g["approach_to_eq"].median()] * 2, color="black", lw=1.5)
        rows += [[f, i, round(xx, 3), mid, e] for xx, mid, e in zip(x, g["measurement_id"], g["approach_to_eq"])]
    ax.axhline(1, ls="--", color=INK2, lw=0.8)
    ax.set_xticks(range(1, len(FAMILY_ORDER) + 1), FAMILY_ORDER, rotation=45, ha="right", fontsize=6.5)
    ax.set(ylim=(0, 1.3), ylabel="Approach to equilibrium η = $X/X_{eq}$")
    style(ax)
    ax.tick_params(axis="x", top=False)
    save(fig, "fig4_eta_by_family.png")
    return pd.DataFrame(rows, columns=["family", "family_index", "x_jittered", "measurement_id", "eta"])


def fig5():
    fig, ax = plt.subplots(figsize=(3.4, 3.2))
    lo, hi = 20, 90
    ax.fill_between([lo, hi], [lo - 2, hi - 2], [lo + 2, hi + 2], color=GRID, label="±2 percentage points")
    ax.plot([lo, hi], [lo, hi], color=INK2, lw=0.8)
    agree = Q["difference_pp"].abs() <= 2
    conv = Q["quantity"] == "conversion"
    ax.scatter(Q[agree & conv]["this_calc_same_quantity_pct"], Q[agree & conv]["quoted_value_pct"], s=18, color=BLUE, label="Conversion, agrees")
    ax.scatter(Q[~agree & conv]["this_calc_same_quantity_pct"], Q[~agree & conv]["quoted_value_pct"], s=18, color=ORANGE, label="Conversion, differs by >2 points")
    ax.scatter(Q[~conv]["this_calc_same_quantity_pct"], Q[~conv]["quoted_value_pct"], s=28, marker="^", facecolor="none",
               edgecolor=ORANGE, lw=1.2, label="Propylene yield (S0008)")
    for _, r in Q[~agree].iterrows():
        ax.annotate(r["quote_id"], (r["this_calc_same_quantity_pct"], r["quoted_value_pct"]), xytext=(4, -9 if r["difference_pp"] < 0 else 3),
                    textcoords="offset points", fontsize=5.5, color=INK2)
    ax.set(xlim=(lo, hi), ylim=(lo, hi), xlabel="Single-reaction equilibrium, this work (%)", ylabel="Equilibrium value quoted in source (%)")
    ax.set_aspect("equal")
    ax.legend(frameon=True, fontsize=5.8, loc="upper left")
    style(ax)
    save(fig, "fig5_quoted_equilibria.png")
    return Q


def fig6(rf):
    fig, axs = plt.subplots(1, 2, figsize=(6.8, 2.4))
    for lab, c, m in (("RF", ORANGE, "o"), ("CH", BLUE, "s")):
        s = rf[rf["Mode"] == lab]
        axs[0].plot(s["Cycle"], s["X0_pct"] / s["Xeq_pct"], marker=m, color=c, label=lab)
        axs[1].plot(s["Cycle"], s["kd_std"], marker=m, color=c, label=lab)
    axs[0].set(xlabel="Cycle", ylabel="η$_0$ = $X_0/X_{eq}$", ylim=(0.4, 1.0))
    axs[1].set(xlabel="Cycle", ylabel="$k_d^{std}$ (h$^{-1}$)", ylim=(0.6, 1.1))
    for a in axs:
        a.set_xticks([1, 2, 3, 4])
        style(a)
        a.legend(frameon=False, fontsize=7)
    fig.tight_layout()
    save(fig, "fig6_rf_vs_conventional.png")


if __name__ == "__main__":
    n = numbers()
    tables = {"family": table_family(), "kd": table_kd(), "rf": table_rf()}
    f1 = fig1(); f2g, f2p = fig2(); f3 = fig3(); f4 = fig4(); f5 = fig5(); fig6(tables["rf"])
    n["rf_eta0_mean"] = {k: round((g["X0_pct"] / g["Xeq_pct"]).mean(), 3) for k, g in tables["rf"].groupby("Mode")}
    n["rf_kd_mean"] = {k: round(g["kd_std"].mean(), 2) for k, g in tables["rf"].groupby("Mode")}
    kd = tables["kd"]
    ratio = kd["kd_std"] / kd["kd_rep"]
    n["n_kd_both"] = len(kd)
    n["n_kd_within2"] = int(((ratio >= 0.5) & (ratio <= 2)).sum())
    n["kd_S0005_ratio_min"] = round(ratio[kd["source_id"] == "S0005"].min())
    n["kd_S0005_ratio_max"] = round(ratio[kd["source_id"] == "S0005"].max())
    json.dump(n, open(os.path.join(OUT, "manuscript_numbers.json"), "w"), indent=1, default=float)
    pd.to_pickle({"fig1": f1, "fig2_grid": f2g, "fig2_points": f2p, "fig3": f3, "fig4": f4, "fig5": f5, **tables},
                 os.path.join(OUT, ".assets.pkl"))
    print(json.dumps(n, indent=1, default=float))

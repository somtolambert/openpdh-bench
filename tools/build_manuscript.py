#!/usr/bin/env python3
"""build_manuscript.py: the preprint as an editable Word document.

Plain-language note: run code/06_manuscript_assets.py first. This script
fills the manuscript text with the numbers it computed, writes the Markdown
source (paper/manuscript/OpenPDH-Bench_preprint.md) and converts it with
pandoc into paper/manuscript/OpenPDH-Bench_preprint.docx, with Word equations,
Word tables and the six figures. After this the Word file is the master copy
of the text: edit it directly.

Usage: python tools/build_manuscript.py
"""
import json
import os
import subprocess

import pandas as pd
from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Pt, RGBColor

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "paper", "manuscript")
N = json.load(open(os.path.join(OUT, "manuscript_numbers.json")))
A = pd.read_pickle(os.path.join(OUT, ".assets.pkl"))
REF = pd.read_csv(os.path.join(ROOT, "data", "processed", "equilibrium_reference.csv"))
VERSION, DOI_V, DOI_C = "1.0.1", "10.5281/zenodo.25307043", "10.5281/zenodo.25307042"
REPO = "https://github.com/somtolambert/openpdh-bench"


def f(x, d=1):
    return f"{x:.{d}f}"


# ---------------------------------------------------------------- tables
def md_table(header, rows, align=None, widths=None):
    align = align or ["l"] + ["r"] * (len(header) - 1)
    widths = widths or [6] * len(header)
    sep = [("-" * w + ":") if a == "r" else (":" + "-" * w) for a, w in zip(align, widths)]
    out = ["| " + " | ".join(header) + " |", "| " + " | ".join(sep) + " |"]
    out += ["| " + " | ".join(str(c) for c in r) + " |" for r in rows]
    return "\n".join(out)


T1 = md_table(["Quantity", "This work", "Reference", "Difference"], [
    ["$\\Delta_f H^\\circ_{298}$(C~3~H~8~) / kJ mol^−1^", "−104.679", "−104.70", "+0.021"],
    ["$\\Delta_f H^\\circ_{298}$(C~3~H~6~) / kJ mol^−1^", "19.710", "20.41", "−0.700"],
    ["$S^\\circ_{298}$(C~3~H~6~) / J mol^−1^ K^−1^", "266.666", "266.82", "−0.154"],
    ["$K_p$ at 500 °C", "0.031138", "0.029960", "+3.93%"],
    ["$K_p$ at 550 °C", "0.106136", "0.102849", "+3.20%"],
    ["$K_p$ at 600 °C", "0.314794", "0.307298", "+2.44%"],
    ["$K_p$ at 650 °C", "0.830661", "0.817068", "+1.66%"]])

ref = REF[(REF["P_bar"] == 1.0) & (REF["T_C"].between(450, 700))]
feeds = ["pure C3H8", "20% C3H8 in inert", "10% C3H8 in inert", "5% C3H8 in inert", "C3H8:H2 = 1:1, no inert", "C3H8:H2:inert = 1:1:8"]
piv = ref.pivot_table(index="T_C", columns="feed", values="X_eq")
kp = ref.groupby("T_C")["Kp"].first()
missing = [c for c in feeds if c not in piv.columns]
assert not missing, f"feeds not in equilibrium_reference.csv: {missing}; have {list(piv.columns)}"
T2 = md_table(["T (°C)", "$K_p$", "Pure C~3~H~8~", "20% C~3~H~8~", "10% C~3~H~8~", "5% C~3~H~8~", "C~3~H~8~:H~2~ 1:1", "C~3~H~8~:H~2~:inert 1:1:8"],
              [[int(T), f"{kp[T]:.6f}"] + [f"{piv.loc[T, c]:.4f}" for c in feeds] for T in piv.index])

fam = A["family"]
T3 = md_table(["Family", "$N_{src}$", "$N_{cat}$", "$N_{pts}$", "median $\\eta$", "max $\\eta$"],
              [[r.Family, r.N_src, r.N_cat, r.N_pts, f"{r.median_eta:.3f}", f"{r.max_eta:.3f}"] for r in fam.itertuples()])

REFNUM = {"S0001": 11, "S0004": 23, "S0008": 30, "S0012": 6, "S0003": 27, "S0005": 24, "S0006": 28, "S0009": 31, "S0014": 34, "S0017": 10}
q = A["fig5"]
rows = []
for r in q.itertuples():
    d = r.quoted_value_pct - r.this_calc_same_quantity_pct
    qty = "conv." if r.quantity == "conversion" else "yield"
    loc = (r.location.replace("Table", "Tab.").replace(", row ", ", ").replace(" (this work)", ", this work")
           .replace("Results, PDH section ", "").replace("Results, PDH paragraph ", "").replace("Suppl.", "SI").strip("()"))
    rows.append([f"{r.quote_id} [{REFNUM[r.source_id]}]", loc, qty, int(r.temperature_C), f"{r.pressure_bar:.3f}", f"{r.y_C3H8_in:.4f}",
                 f"{r.y_H2_in:.4f}", f"{r.quoted_value_pct:.1f}", f"{r.this_calc_same_quantity_pct:.2f}", f"{d:+.2f}" + ("†" if abs(d) > 2 else "")])
T4 = md_table(["ID", "Location", "Quantity", "T (°C)", "p (bar)", "$y_{C_3H_8}$", "$y_{H_2}$", "Quoted (%)", "This work (%)", "$\\Delta$"], rows,
              align=["l", "l", "l"] + ["r"] * 7, widths=[11, 17, 6, 5, 6, 7, 7, 7, 7, 7])

kd = A["kd"]
T5 = md_table(["Catalyst", "Label in paper", "T (°C)", "$X_0$ (%)", "$X_f$ (%)", "$\\Delta t$ (h)", "$k_d^{rep}$ (h^−1^)", "$k_d^{std}$ (h^−1^)", "ratio"],
              [[f"{r.catalyst_id} [{REFNUM[r.source_id]}]", r.label, int(r.T_C), f"{r.X0_pct:g}", f"{r.Xf_pct:g}", f"{r.dt_h:g}", f"{r.kd_rep:g}",
                f"{r.kd_std:.5f}", f"{r.kd_std / r.kd_rep:.2f}"] for r in kd.itertuples()], align=["l", "l"] + ["r"] * 7,
              widths=[12, 16, 5, 6, 6, 6, 8, 8, 6])

rf = A["rf"]
T6 = md_table(["Mode", "Cycle", "$X_0$ (%)", "$X_f$ (%)", "$S_0$ (%)", "$\\eta_0$", "$k_d^{std}$ (h^−1^)"],
              [[r.Mode, r.Cycle, f"{r.X0_pct:g}", f"{r.Xf_pct:g}", f"{r.S0_pct:g}", f"{r.X0_pct / r.Xeq_pct:.3f}", f"{r.kd_std:.3f}"] for r in rf.itertuples()])
RF_XEQ = rf["Xeq_pct"].iloc[0]
zn = fam[fam["Family"] == "ZnOx"].iloc[0]

g = N["initial_by_group"]
qconv_off = q[(q["quantity"] == "conversion") & ((q["quoted_value_pct"] - q["this_calc_same_quantity_pct"]).abs() > 2)]

# ---------------------------------------------------------------- text
TEXT_SRC = r"""---
title: "OpenPDH-Bench: An Open, Equilibrium-Referenced Benchmark of Propane Dehydrogenation Catalyst Performance"
---

**Somtochukwu Lambert**

Independent Researcher, College Station, Texas 77840, USA. ORCID: 0009-0008-1386-6141. Email: somto.lambert@gmail.com

Preprint, December 2026. Dataset version {VERSION}, https://doi.org/{DOI_V}

# Abstract

Reported catalyst performance for non-oxidative propane dehydrogenation (PDH) is difficult to compare across laboratories because each study selects its own temperature, pressure, dilution, hydrogen co-feed and space velocity, and the reaction is strongly limited by thermodynamic equilibrium. We present OpenPDH-Bench, an openly licensed, versioned benchmark that harmonizes literature results under a written extraction protocol and places every reported conversion against the single-reaction equilibrium limit computed at that result's own conditions from public-domain NASA thermodynamic data. The equilibrium layer reproduces NIST formation enthalpies to within 0.70 kJ mol^−1^ and an independent property library to within 3.9% in $K_p$ between 500 and 650 °C, which changes the ceiling for pure propane at 1 bar by at most 0.45 percentage points; all 18 physics checks pass. Version {VERSION} contains {N['n_points']} test points for {N['n_catalysts']} catalysts from {N['n_papers']} peer-reviewed papers ({N['year_min']}–{N['year_max']}), each checked row by row against its source, covering Pt–Sn, other Pt-based, Ga, Zn, Cr and Co catalysts and conventional, induction and radio-frequency heating. The median approach to equilibrium is {f(N['eta_median'], 2)} (interquartile range {f(N['eta_q1'], 2)}–{f(N['eta_q3'], 2)}), and only {N['eta_gt_08']} of {N['n_points']} points exceed 80% of their ceiling. Automatic checks flag {N['n_above']} results above the dehydrogenation ceiling, all of which lie within the 2-point tolerance on a propylene-yield basis; show that {N['n_quoted_conv_off']} of the {N['n_quoted_conv']} equilibrium conversions printed in the source papers differ from thermodynamics by {f(N['quoted_conv_off_min'])}–{f(N['quoted_conv_off_max'])} percentage points; and identify one set of deactivation constants that is {N['kd_S0005_ratio_min']}–{N['kd_S0005_ratio_max']} times smaller than the paper's own data imply. Temperature is the least standardized variable: {N['tb_unreported_pct']}% of the points do not state what the reported temperature measures, which matters most for electrified heating. The dataset, codebook, verification log, provenance log and full pipeline are released under CC BY 4.0 and MIT licenses.

**Keywords:** propane dehydrogenation; thermodynamic equilibrium; benchmark dataset; Pt–Sn catalysts; electrified heating; open data

# 1. Introduction

Propylene is one of the largest-volume building blocks of the chemical industry, and on-purpose production by direct, non-oxidative propane dehydrogenation (PDH),

$$\mathrm{C_3H_8} \rightleftharpoons \mathrm{C_3H_6} + \mathrm{H_2}, \qquad \Delta_r H^\circ_{{298}} = 124.4\ \mathrm{{kJ\,mol^{{-1}}}} \qquad (1)$$

has grown with the availability of shale-derived propane [1–4]. Commercial processes use supported Pt–Sn or chromia catalysts at roughly 550–650 °C, where the reaction is strongly endothermic and equilibrium-limited: the dimensionless equilibrium constant reaches unity only near 660 °C, and the attainable conversion depends on temperature, total pressure, dilution and hydrogen co-feed [1]. The literature on new PDH catalysts is large and growing [4], spanning Pt–Sn alloys, Pt–Ga, Pt–Zn and Pt–In intermetallics, single-site Ga, Zn, Co and Cr oxides, zeolite-confined clusters and supported liquid metals.

These results are difficult to compare. Each study selects its own temperature, pressure, propane fraction, diluent, hydrogen co-feed and space velocity, and many report conversion close to or far from a ceiling that is never stated. A catalyst that converts 30% of a 20% propane feed at 550 °C and one that converts 40% of pure propane at 600 °C cannot be ranked by conversion alone, because at 1 bar the first operates at 57% and the second at 82% of its own equilibrium limit. Motagamwala et al. [5] emphasized that practically useful catalysts must be stable and selective at thermodynamically limited conversion, and several recent studies report forward rate coefficients corrected for the approach to equilibrium [6, 7]. However, the corresponding conditions and ceilings are not collected anywhere in a form that allows cross-study comparison, and the equilibrium values quoted in individual papers are rarely reproducible because the thermodynamic data and assumptions behind them are not given.

A second, newer source of heterogeneity is the heating method. Electrified heating is being explored to decarbonize high-temperature endothermic chemistry, following demonstrations such as resistively heated methane reforming [8]. For PDH, microwave [9], radio-frequency (RF) [10] and magnetic-induction [11, 12] heating have been reported. In these systems the temperature that is measured (a set point, a bed thermocouple, a pyrometer reading of an outer wall, or an infrared image) may differ substantially from the temperature of the active sites, so the ceiling against which a result should be judged is itself uncertain unless the measurement basis is recorded.

Literature-derived datasets have been compiled for related problems, for example 270 data points for CO~2~-assisted oxidative dehydrogenation of propane used to train interpretable machine-learning models [13], and 198 experiments on Ga–Pt supported liquid metal catalysts for PDH [14]. To our knowledge, there is no openly licensed, versioned dataset of non-oxidative PDH performance across catalyst families that records the full test conditions, the temperature measurement basis and the heating mode, and places every result against a reproducible equilibrium reference.

In this work we introduce OpenPDH-Bench, built to meet that need and to follow the FAIR principles [15]. Section 2 derives the equilibrium reference, validates the thermodynamic data against independent sources, and tabulates the ceiling for the conditions most used in the literature. Section 3 describes the literature search, the extraction protocol, the harmonized schema and the derived quantities, the automatic quality checks and the row-by-row verification of every entry. Section 4 reports the composition of version {VERSION} and what the equilibrium layer reveals: the distribution of approach to equilibrium across catalyst families, results above the ceiling, an audit of equilibrium values quoted in the literature, an audit of reported deactivation constants, and a first comparison of electrified and conventional heating. Section 5 discusses limitations, and Section 6 summarizes.

# 2. Thermodynamic reference

## 2.1 Standard-state properties

The ceiling is computed for the single reaction (1) in an ideal-gas mixture with standard pressure $p^\circ$ = 1 bar. Standard-state properties of each species $i \in$ {{C~3~H~8~, C~3~H~6~, H~2~}} are taken from the NASA seven-term polynomials of McBride, Gordon and Reno [16], a public-domain United States Government work, as distributed with Cantera 3.2.0 [17]. For each species and temperature range,

$$\frac{{c^\circ_{{p,i}}}}{{R}} = a_1 + a_2 T + a_3 T^2 + a_4 T^3 + a_5 T^4 \qquad (2)$$

$$\frac{{H^\circ_i}}{{RT}} = a_1 + \frac{{a_2}}{{2}}T + \frac{{a_3}}{{3}}T^2 + \frac{{a_4}}{{4}}T^3 + \frac{{a_5}}{{5}}T^4 + \frac{{a_6}}{{T}} \qquad (3)$$

$$\frac{{S^\circ_i}}{{R}} = a_1 \ln T + a_2 T + \frac{{a_3}}{{2}}T^2 + \frac{{a_4}}{{3}}T^3 + \frac{{a_5}}{{4}}T^4 + a_7 \qquad (4)$$

with $R$ = 8.314462618 J mol^−1^ K^−1^. The standard Gibbs energy of reaction and the equilibrium constant follow as

$$\frac{{\Delta_r G^\circ(T)}}{{RT}} = \sum_i \nu_i \left( \frac{{H^\circ_i}}{{RT}} - \frac{{S^\circ_i}}{{R}} \right) \qquad (5)$$

$$K_p(T) = \exp\left[ -\frac{{\Delta_r G^\circ(T)}}{{RT}} \right] \qquad (6)$$

with stoichiometric coefficients $\nu$ = (−1, +1, +1). At 298.15 K these data give $\Delta_r H^\circ$ = 124.4 kJ mol^−1^ and $\Delta_r G^\circ$ = 86.5 kJ mol^−1^, and $K_p$ = 1 at 660 °C.

## 2.2 Equilibrium conversion

Consider an inlet stream with mole fractions $a = y_{{C_3H_8}}$, $b = y_{{C_3H_6}}$ and $c = y_{{H_2}}$, the balance $1 - a - b - c$ being inert (N~2~, Ar, He or steam). Taking one mole of feed as the basis and $\xi$ as the extent of reaction, the moles of propane, propylene and hydrogen are $a - \xi$, $b + \xi$ and $c + \xi$, and the total is $1 + \xi$. At total pressure $p$ the equilibrium condition is

$$K_p(T) = \frac{{(b + \xi)(c + \xi)}}{{(a - \xi)(1 + \xi)}} \frac{{p}}{{p^\circ}} \qquad (7)$$

The function $g(\xi) = (b + \xi)(c + \xi)\,p/p^\circ - K_p (a - \xi)(1 + \xi)$ is strictly increasing on the physical interval $-\min(b, c) < \xi < a$, negative at the lower end and positive at the upper end, so Eq. (7) has exactly one physical root, which we obtain by bisection to machine precision. The equilibrium propane conversion is

$$X_{{eq}}(T, p, a, b, c) = \xi_{{eq}} / a \qquad (8)$$

For an undiluted feed without co-feeds ($a$ = 1, $b = c$ = 0), Eq. (7) has the closed form

$$X_{{eq}} = \sqrt{{\frac{{K_p}}{{K_p + p/p^\circ}}}} \qquad (9)$$

which the numerical solver reproduces to better than 10^−9^ at all tested conditions. Dilution and lower pressure raise $X_{{eq}}$, while hydrogen or propylene co-feeds and higher pressure lower it (Le Chatelier). Because every converted propane molecule yields one propylene molecule in reaction (1), the single-reaction equilibrium propylene yield equals $X_{{eq}}$.

Eq. (1) excludes cracking to methane, ethane and ethylene, oligomerization and coke. A full Gibbs minimization including these products would give a different and, at the temperatures considered, less useful reference, because thermal cracking is kinetically rather than thermodynamically controlled under PDH conditions. The single-reaction ceiling is the reference commonly used in the PDH literature, and we adopt it here.

## 2.3 Validation

Table 1 compares the NASA-derived properties with independent references. The formation enthalpies at 298.15 K agree with the NIST Chemistry WebBook [18] to within 0.70 kJ mol^−1^, and the standard entropy of propylene agrees with the value adopted by NIST to within 0.2 J mol^−1^ K^−1^. As a fully independent check on the temperature dependence, we recomputed $K_p$ from the formation properties and ideal-gas heat capacities of the THERMO/CHEMICALS library [19]. The two data sets agree to within 3.9% in $K_p$ between 500 and 650 °C, which moves $X_{{eq}}$ for pure propane at 1 bar by at most 0.45 percentage points. The remaining automatic checks (formation properties, reaction enthalpy, closed-form agreement and the expected monotonic responses to temperature, pressure, dilution and hydrogen) all pass (18/18). We therefore regard differences of less than about 1 percentage point in the ceiling, or about 0.02 in the approach to equilibrium, as within the thermodynamic uncertainty.

: Table 1. Validation of the thermodynamic data used for the equilibrium ceiling. "This work" values follow from the NASA seven-term polynomials [16]; reference formation properties are from the NIST Chemistry WebBook [18], and reference equilibrium constants are computed independently from the THERMO/CHEMICALS property library [19] with standard state $p^\circ$ = 1 bar.

{T1}

## 2.4 The ceiling under common test conditions

Table 2 lists $X_{{eq}}$ at 1 bar for feeds typical of the PDH literature, and Fig. 1 shows the corresponding curves together with the effect of pressure. For pure propane at 1 bar the ceiling rises from 17.4% at 500 °C to 31.0%, 48.9%, 67.4% and 81.5% at 550, 600, 650 and 700 °C. Diluting to 10% propane raises the 600 °C ceiling to 80.8%, whereas an equimolar hydrogen co-feed without inert lowers it to 35.4%. Fig. 2 maps the ceiling over temperature and propane fraction and overlays the conditions of the hydrogen-free, near-atmospheric points in the dataset ({N['n_fig2_points']} points): the literature samples a band in which the ceiling ranges from about 25% to above 90%, so raw conversions from different studies are not commensurate.

: Table 2. Equilibrium propane conversion $X_{{eq}}$ (fraction) for C~3~H~8~ ⇌ C~3~H~6~ + H~2~ at a total pressure of 1 bar, for feed compositions common in the PDH literature (balance inert). $K_p$ is the dimensionless equilibrium constant ($p^\circ$ = 1 bar). The complete grid, including 0.2, 0.5 and 3 bar, is released as equilibrium_reference.csv.

{T2}

![Fig. 1. Equilibrium propane conversion for reaction (1) as a function of temperature at 1 bar for 10% propane in inert gas, pure propane, and an equimolar propane–hydrogen feed (thick lines), and for pure propane at 0.2 and 3 bar (thin dotted and dashed lines).](fig1_equilibrium_curves.png){{width=3.6in}}

![Fig. 2. Equilibrium conversion at 1 bar as a function of temperature and inlet propane mole fraction (balance inert, no co-feed). White contours mark 25, 50, 75 and 90%. Open circles show the conditions of the {N['n_fig2_points']} points in OpenPDH-Bench v{VERSION} with no hydrogen or propylene co-feed at a total pressure of about 1 bar.](fig2_ceiling_map.png){{width=3.8in}}

# 3. Data curation

## 3.1 Literature search and screening

The first release was built from the open-access literature indexed by Europe PMC [20], which provides machine-readable full text including tables. The query TITLE:"propane dehydrogenation" OR ABSTRACT:"propane dehydrogenation", restricted to open-access papers with full text, returned 108 records on 19 October 2026; the query, date and hit count are logged so the search can be repeated. Papers were screened against four inclusion criteria: (i) direct, non-oxidative PDH with no oxidant in the feed; (ii) propane conversion reported at a stated temperature for at least one catalyst; (iii) a determinable feed composition; and (iv) a peer-reviewed article with a DOI. Oxidative and CO~2~-assisted dehydrogenation, electric-field-assisted (non-thermal) PDH [21], purely computational studies, and membrane and chemical-looping reactors were excluded, because the equilibrium reference of Section 2 does not apply to them. In this release, 27 papers were screened: 17 were included, 9 were deferred because their performance data appear only in figures or supplementary files, and 1 was excluded as out of scope. One RF-heated study [10] was added from the publisher's open-access version. Every screening decision and its reason is released in screening_log.csv.

## 3.2 Extraction protocol and schema

Values are recorded in three linked tables. sources.csv holds one row per paper (DOI, first author, year, journal, curator, and who verified it and when). catalysts.csv holds one row per catalyst as named in the paper, with the active-phase family, the active elements and their loadings in wt% (nominal or measured), the support, the synthesis route and the pretreatment. measurements.csv holds one row per reported test point: one catalyst, at one condition, at one time on stream. Each measurement records the exact location of the value in the paper (for example "Table 2, row 4"), whether it came from a table or the text, the heating mode, the reaction temperature and what that temperature measures (set point, bed thermocouple, wall thermocouple, pyrometer, infrared camera, estimated, or unreported), the total pressure and whether it was stated or assumed, the inlet mole fractions of propane, hydrogen and propylene, the diluent, the space velocity and its source, the catalyst mass, the total flow, the time on stream, the conversion and its basis, the propylene selectivity and its basis, the reported yield, the reported deactivation constant and its definition, the test duration, the regeneration cycle, a run label that groups points from one continuous test, and free-text flags. A fourth table, quoted_equilibria.csv, records every equilibrium value that a source paper prints, with the conditions it refers to and the quantity it is: an equilibrium propane conversion or an equilibrium propylene yield. A printed equilibrium value is never assumed to be a conversion.

Units are fixed by the protocol: temperature in °C, pressure in bar (absolute; gauge values are converted by adding 1.01325 bar), feed composition as mole fractions, space velocity in g~C3H8~ g~cat~^−1^ h^−1^, and time in hours. When a paper gives no numerical pressure, 1.01325 bar is entered and flagged as assumed ({N['n_pressure_assumed']} points); the difference from 1 bar changes the ceiling for pure propane at 600 °C from 48.93% to 48.69%. Comparison tables that list results from other papers are never entered under the citing paper; only rows reported as "this work" are used. Approximate values ("about 30%"), ranges ("37–38%") and bounds ("over 29%") are entered as the stated or lower value and flagged. When the Methods and a figure caption of a paper disagree on feed or flow, the version consistent with the stated space velocity is entered and the conflict is recorded. Version {VERSION} contains only values printed as numbers: {N['n_table']} points come from tables and {N['n_text']} from the text. Values read from figures are deferred to later versions, for which the protocol prescribes WebPlotDigitizer [22] with the read coordinates released alongside the data.

## 3.3 Derived quantities

The release table adds the following computed columns to every point.

*Equilibrium ceiling and approach to equilibrium.* $X_{{eq}}$ is evaluated from Eq. (8) at the point's reported temperature, total pressure and inlet composition, including any hydrogen or propylene co-feed. The approach to equilibrium is

$$\eta = \frac{{X}}{{X_{{eq}}}} \qquad (10)$$

where $X$ is the reported conversion. A point is flagged as above the ceiling when $X > X_{{eq}}$ + 2 percentage points, a tolerance that covers the thermodynamic uncertainty of Section 2 and rounding in the sources.

*Propylene yield.* $Y = XS/100$, where $S$ is the reported propylene selectivity, is computed and compared with any yield the paper reports; disagreements larger than 2 percentage points are reported by the quality checks.

*Common deactivation constant.* Papers define deactivation constants in different ways. For every run labelled in the data, we recompute

$$k_d^{{std}} = \frac{{1}}{{\Delta t}} \left[ \ln\frac{{1 - X_f}}{{X_f}} - \ln\frac{{1 - X_0}}{{X_0}} \right] \qquad (11)$$

the first-order form widely used in the PDH literature [23, 24], where $X_0$ and $X_f$ are the first and last conversions (as fractions) of the run and $\Delta t$ is the time between them. Values are available for {N['n_kd_runs']} runs.

*Space velocity on a common basis.* When a paper reports the total flow $F$ (mL min^−1^ at standard conditions) and catalyst mass $m_{{cat}}$, we compute

$$\mathrm{{WHSV}} = \frac{{60\, F\, y_{{C_3H_8}}\, M_{{C_3H_8}}}}{{V_m\, m_{{cat}}}} \qquad (12)$$

with $M_{{C_3H_8}}$ = 44.097 g mol^−1^ and $V_m$ = 22 414 mL mol^−1^, and compare it with any stated value. Gas hourly space velocities per gram of catalyst, space velocities per gram of Pt, and space velocities on a total-feed basis are converted to the same basis and marked as computed. Space velocity is reported as stated for {N['whsv_reported']} points and converted for {N['whsv_computed']}, and Eq. (12) can be evaluated for {N['whsv_eq12_extra']} further points; across the dataset it spans {f(N['whsv_min'], 2)}–{f(N['whsv_max'])} h^−1^.

## 3.4 Quality assurance

Every build runs four groups of checks. (i) Schema checks: required fields, allowed values for every categorical column, plausible ranges for every numerical column, unique identifiers, and valid links between the tables. (ii) Citation checks: each DOI, first author, year and journal is compared with Crossref [25]; all 17 agree. (iii) Trace checks: every conversion and selectivity entered from a paper available in full text is searched for in that paper's text and tables, so that a transposed digit is caught; a deliberately planted error is detected by this test. (iv) Physics checks: results above the ceiling, yields inconsistent with conversion and selectivity, stated space velocities inconsistent with flow and mass, reported deactivation constants inconsistent with Eq. (11) by more than a factor of three, electrified-heating points with an unreported temperature basis, and quoted equilibrium values that differ from the single-reaction value of the same quantity by more than 2 percentage points. The released QA report for version {VERSION} lists no errors, {N['n_warnings']} warnings and {N['n_above']} above-ceiling flags, all of which are discussed below.

## 3.5 Row-by-row verification

Automatic checks cannot catch a value that is copied correctly but means something different from what the schema assumes. Every row of version {VERSION} was therefore checked by the maintainer against its source paper: all {N['n_points']} measurements (conditions, conversion, selectivity, time on stream and reported deactivation constant), all {N['n_catalysts']} catalysts (loadings, support, synthesis and pretreatment) and all {N['n_quoted']} quoted equilibrium values. Each judgment call was ruled on and recorded in a dated decision record, and every check and correction is listed in VERIFICATION_LOG.md. No reported conversion or selectivity needed correcting. The checks did change the interpretation of three items: a total pressure of 1.2 bar stated in one paper's Methods had been entered as an assumed atmospheric pressure [32], lowering that ceiling from {f(N['S0010_Xeq_atm'], 1)}% to {f(N['S0010_Xeq'], 1)}%; an equilibrium value that one paper quotes as a propylene yield [30] had been recorded as a conversion; and catalyst loadings stated in the text of five papers had been entered as not reported. In version 1.0.0 the papers had been marked as verified before this row-by-row check was complete; those marks were cleared and re-entered paper by paper, and version {VERSION} is the first release in which every paper is verified.

# 4. Results

## 4.1 Composition of version {VERSION}

OpenPDH-Bench v{VERSION} contains {N['n_points']} test points for {N['n_catalysts']} catalysts from {N['n_papers']} papers published between {N['year_min']} and {N['year_max']} (Table 3) [6, 7, 10, 11, 23, 24, 26–36]. Pt–Sn catalysts dominate, as they do the literature, followed by monometallic Pt and the Pt–Ga, Pt–Zn and Pt–In intermetallics; Pt-free families (Ga, Zn, Cr and Co oxides, a Zr-containing support and an Sn reference) contribute fewer points. Reaction temperatures span {int(N['T_min'])}–{int(N['T_max'])} °C, the inlet propane fraction spans {f(N['y_min'], 2)}–{f(N['y_max'], 2)}, {N['n_h2_cofeed']} points include a hydrogen co-feed, {N['n_c3h6_cofeed']} include a propylene co-feed, and {N['n_1barg']} were measured at 1 bar gauge. Propylene selectivity is available for {N['n_selectivity']} points. {N['by_heating']['conventional']} points use conventional furnace heating, {N['by_heating']['radio_frequency']} use radio-frequency heating and {N['by_heating']['induction']} use magnetic induction heating.

: Table 3. Composition of OpenPDH-Bench v{VERSION} by active-phase family. $N_{{src}}$, $N_{{cat}}$ and $N_{{pts}}$ are the numbers of papers, catalysts and test points; $\eta$ is the approach to equilibrium, $\eta = X/X_{{eq}}$ (median and maximum over all points of the family).

{T3}

The temperature measurement basis is the least standardized variable. Only {N['tb_bed']} points report a temperature measured in contact with the catalyst bed and {N['tb_pyrometer']} a pyrometer temperature; {N['tb_setpoint']} are furnace or reactor set points, and {N['tb_unreported']} ({N['tb_unreported_pct']}%) do not say what was measured.

## 4.2 Approach to equilibrium

Figure 3 places each of the {N['n_initial']} initial-activity points (time on stream ≤ 0.5 h, from all {N['n_initial_papers']} papers) against its own ceiling. Most results lie far below the ceiling: across all {N['n_points']} points the median $\eta$ is {f(N['eta_median'], 2)} (interquartile range {f(N['eta_q1'], 2)}–{f(N['eta_q3'], 2)}), {N['eta_lt_025']} points have $\eta$ < 0.25, and only {N['eta_gt_08']} exceed 0.8 and {N['eta_gt_09']} exceed 0.9. Among initial-activity points the median is {f(N['initial_eta_median'], 2)} and {N['initial_eta_gt_08']} exceed 0.8. Points close to the ceiling come mostly from the Pt–Zn, Pt–In and zeolite-confined Pt–Sn catalysts (Fig. 4), whereas most other Pt–Sn data were collected deliberately far from equilibrium, for example in kinetic studies [29] or at high space velocity [26].

![Fig. 3. Reported initial propane conversion versus the equilibrium ceiling at each result's reported conditions, for {N['n_initial']} points with time on stream ≤ 0.5 h. The dashed line is $X = X_{{eq}}$; grey lines mark $\eta$ = 0.5 and 0.8. Open diamonds denote electrified heating (RF or induction). Numbers in the legend are point counts.](fig3_initial_vs_ceiling.png){{width=3.6in}}

![Fig. 4. Approach to equilibrium $\eta = X/X_{{eq}}$ for all {N['n_points']} points, grouped by active-phase family (jittered horizontally). Black bars mark medians; the dashed line marks the ceiling.](fig4_eta_by_family.png){{width=3.6in}}

The approach to equilibrium is therefore not a measure of catalyst quality by itself: a catalyst run at a low space velocity can reach the ceiling without being very active, and a highly active catalyst run at a high space velocity can sit far below it. Its purpose is to make the regime of each measurement explicit. Results with $\eta$ close to unity carry little information about intrinsic activity and should be compared through stability and selectivity, while results with small $\eta$ can be compared through rates normalized by space velocity. Reporting $\eta$ with every point makes this distinction visible without returning to each paper.

## 4.3 Results above the ceiling

Three points exceed the ceiling by more than the 2-point tolerance. All three are initial conversions from one study of atomic-layer-deposited Pt and Pt–Sn on SiO~2~ [28], measured at 550 °C with 20% propane and 20% hydrogen in Ar, for which the ceiling is {f(N['above_Xeq'])}%. The reported initial conversions are {int(N['above_conv_min'])}–{int(N['above_conv_max'])}% ($\eta$ up to {f(N['above_eta_max'], 2)}). The corresponding propylene yields, {f(N['above_yield_min'])}–{f(N['above_yield_max'])}%, exceed the ceiling by at most {f(N['above_yield_excess_max'])} percentage points, within the 2-point tolerance. Conversion counts propane lost to cracking and coke, which the dehydrogenation equilibrium does not limit, so a conversion above the single-reaction ceiling is possible when selectivity is incomplete and is not by itself evidence of an error. On a yield basis, {N['n_yield_above']} of the {N['n_points']} points exceed the ceiling by more than 2 percentage points. The benchmark therefore reports both quantities, and we recommend that above-ceiling claims be assessed on a yield basis and with an explicit statement of where the temperature was measured.

## 4.4 Equilibrium values quoted in the literature

In total, {N['n_quoted']} equilibrium values are printed in the source papers together with sufficient conditions to recompute them (Table 4, Fig. 5). {N['n_quoted_conv']} are equilibrium propane conversions and {N['n_quoted_yield']} is an equilibrium propylene yield; each is compared with the single-reaction value of the same quantity, which for the yield equals $X_{{eq}}$ (Section 2.2). Of the {N['n_quoted_conv']} conversions, {N['n_quoted_conv_agree']} agree with Eq. (8) to within 2 percentage points, including one computed with Aspen Plus [6]. The other {N['n_quoted_conv_off']} differ by {f(N['quoted_conv_off_min'])}–{f(N['quoted_conv_off_max'])} points. Two of these come from a Gibbs minimization that includes side products [11], which is expected to differ from the single-reaction ceiling. The remaining two come from a comparison table in which the equilibrium for a cited study (52.7% quoted, $X_{{eq}}$ = 69.3% for the stated 3:10 propane–nitrogen feed at 600 °C) and for the authors' own conditions (40.8% quoted against 44.9% for pure propane at 590 °C) are both lower than the thermodynamic value [23]. Underestimating the ceiling inflates the apparent approach to equilibrium: the authors' 34.9% initial conversion corresponds to 85.5% of the quoted ceiling but 77.7% of the recomputed one. The equilibrium propylene yield of about 60% quoted in [30] lies {f(abs(N['quoted_yield_diff']))} points below the single-reaction value of 67.7%; a lower equilibrium yield is expected if the authors' calculation allowed side products, but the method is not stated in the main text. Because the thermodynamic data and assumptions behind quoted values are rarely stated, and because a printed equilibrium value may refer to conversion or to yield, a single, open, reproducible reference that states which quantity it gives is preferable to equilibrium values computed separately in each paper.

: Table 4. Equilibrium values printed in the source papers compared with the single-reaction value of the same quantity from this work at the stated conditions. Quantity: conv. = equilibrium propane conversion; yield = equilibrium propylene yield, which in the single-reaction reference equals $X_{{eq}}$. $\Delta$ = quoted − this work in percentage points; rows with |$\Delta$| > 2 are marked †. Where pressure was not stated, 1.01325 bar is assumed.

{T4}

![Fig. 5. Equilibrium values quoted in source papers versus the single-reaction value of this work for the same quantity at the same stated conditions. Circles are equilibrium conversions; the triangle is the one equilibrium propylene yield. The shaded band is ±2 percentage points. Labels identify the rows of Table 4 outside the band.](fig5_quoted_equilibria.png){{width=3.6in}}

## 4.5 Deactivation constants

Table 5 compares reported deactivation constants with Eq. (11) for the {N['n_kd_both']} runs in which both are available. In {N['n_kd_within2']} runs the two agree to within a factor of two, and in most of these to within a few percent, confirming that the first-order form is widely used and that it can be reproduced from the first and last points of a run. The four runs of one study [24] are the exception: the reported constants are {N['kd_S0005_ratio_min']}–{N['kd_S0005_ratio_max']} times smaller than Eq. (11) gives from the same paper's initial and final conversions over the stated duration of about 4 h. The ratio is close to 60, the number of minutes in an hour, which suggests that the constants were computed per minute and labelled per hour; the benchmark keeps the printed values and the warning, and readers can use $k_d^{{std}}$ instead. Recomputing deactivation constants on a single definition is what makes stability comparable across studies that define $k_d$ differently or report only conversion–time data.

: Table 5. Deactivation constants as reported ($k_d^{{rep}}$) and recomputed on the common first-order definition of Eq. (11) from the first ($X_0$) and last ($X_f$) points of the same run ($k_d^{{std}}$), for every run in which both are available. Ratios far from unity indicate a different definition, time basis or unit in the source.

{T5}

## 4.6 Electrified heating

Two studies in v{VERSION} use electrified heating with values printed as numbers. In the RF study [10], the same Pt/Al~2~O~3~ washcoat containing carboxyl-functionalized multi-walled carbon nanotubes as the RF susceptor was tested under RF and conventional heating at 500 °C with 6% propane and 3% hydrogen in Ar at atmospheric pressure, over four reaction–regeneration cycles (Table 6, Fig. 6). The ceiling at these conditions is {f(RF_XEQ)}%. The initial approach to equilibrium averages {f(N['rf_eta0_mean']['RF'], 3)} under RF heating and {f(N['rf_eta0_mean']['CH'], 3)} under conventional heating, and decreases with cycle number in both modes. Recomputed deactivation constants over the 1 h runs average {f(N['rf_kd_mean']['RF'], 2)} h^−1^ (RF) and {f(N['rf_kd_mean']['CH'], 2)} h^−1^ (conventional). Under RF heating the temperature was read by a pyrometer viewing a spot at the top of the catalyst-coated monolith through the reactor wall, and under conventional heating by a thermocouple at the centre of the catalyst-coated monolith, so the two modes have different temperature bases; the benchmark records both.

: Table 6. Radio-frequency (RF) versus conventional heating (CH) of the same Pt/Al~2~O~3~–MWCNT washcoat over four reaction–regeneration cycles at 500 °C, 6% C~3~H~8~ and 3% H~2~ in Ar (source S0017 [10]), with the ceiling $X_{{eq}}$ = {f(RF_XEQ, 2)}%. $X_0$, $X_f$: conversion at 0 and 1 h; $\eta_0 = X_0/X_{{eq}}$.

{T6}

![Fig. 6. Radio-frequency (RF) versus conventional heating (CH) of the same catalyst over four reaction–regeneration cycles (data of Ref. [10]). Left: initial approach to equilibrium. Right: deactivation constant recomputed with Eq. (11) over each 1 h run.](fig6_rf_vs_conventional.png){{width=6.3in}}

In the induction study [11], Pt–Sn deposited on carbon-encapsulated FeCo and Co nanoparticles that act as magnetic heating agents gave 2.7% and 10.4% conversion of pure propane at bed-thermocouple temperatures of 530 and 620 °C, corresponding to $\eta$ = 0.11 and 0.18 against ceilings of 24.8% and 56.3%. The authors note that the catalyst surface was probably hotter than the measured temperature, in which case the true ceiling is higher and the true $\eta$ lower. The microwave study of Kwak et al. [9], which compares microwave and conventional heating of PtSn/SiO~2~ with independent fiber-optic temperature measurement, reports its conversions in figures and is queued for digitization.

These cases show why the benchmark records the temperature basis separately from the heating mode. The ceiling is sensitive to temperature: for 20% propane at 550 °C it rises by 4.0 percentage points per 10 °C, and for pure propane at 600 °C by 3.8 points. Local measurements inside working catalysts show that such differences are realistic: Raman thermometry on individual CoO~x~-containing silicalite-1 crystals during PDH at 575 °C showed active-site temperatures about 6 and 14 °C below the cell temperature, depending on where the active clusters were located [36]. A 14 °C error at 550 °C with 20% propane shifts the ceiling by 5.6 points.

# 5. Discussion and limitations

The benchmark is designed to make cross-study comparison possible, not to rank catalysts on a single number, and several limitations follow from its construction.

*The ceiling is a single-reaction, ideal-gas reference.* Cracking, oligomerization and coking are excluded, as discussed in Section 2, so conversion can legitimately exceed the ceiling when selectivity is incomplete, and propylene yield should be compared alongside conversion.

*The ceiling is only as good as the reported temperature.* {N['tb_unreported_pct']}% of the points do not state what their temperature measures. The endothermic reaction can cool a catalyst bed below a furnace set point, while some electrified methods can heat active sites above a measured wall or bed temperature. The temperature basis column allows users to restrict an analysis to bed-measured temperatures, and we encourage authors to report it.

*Pressure matters and is often assumed.* {N['n_pressure_assumed']} points rely on the atmospheric assumption. Conversely, at 1 bar gauge, as in two of the included studies, the ceiling for 20% propane at 550 °C falls from 52.5% at atmospheric pressure to 41.0%, and the verification found one study whose stated 1.2 bar had been read as atmospheric (Section 3.5), so the distinction between stated, gauge and assumed pressure is not negligible.

*Space velocity is not a full kinetic normalization.* The approach to equilibrium identifies the regime of a measurement but not catalyst activity. Forward rate coefficients corrected for the approach to equilibrium [5–7] are a natural extension once particle-scale transport and dilution are also recorded. Where a paper's catalyst mass includes binders or susceptors, as for the whole washcoat of the RF study [10], computed space velocities are per gram of that mass, and this is noted in the data.

*Coverage and selection.* Version {VERSION} draws on open-access papers and on values printed as numbers. This favors papers that tabulate their key results and under-represents subscription-only journals and figure-only reports, including most of the electrified-heating literature. Pt-based catalysts make up most of the points, and chromia, the basis of one of the two dominant commercial processes, is represented by a single study. The screening log quantifies these exclusions, and later releases will add digitized figure data and subscription papers. Positive results are also more likely to be published than negative ones.

*Extraction errors.* Values were entered with software assistance, and every row was then checked against its source by the maintainer (Section 3.5); the automatic trace, citation and physics checks of Section 3 run on every build. Errors cannot be excluded, and the repository accepts corrections, each released as a new version so that earlier versions remain citable.

# 6. Concluding remarks

We have introduced OpenPDH-Bench, an open, versioned benchmark of non-oxidative propane dehydrogenation performance in which every literature result is recorded with its full conditions, its temperature measurement basis and its heating mode, and is placed against a reproducible single-reaction equilibrium ceiling computed from public-domain NASA data. The thermodynamic layer reproduces independent references to within 3.9% in $K_p$ and 0.45 percentage points in conversion, and its closed-form, monotonicity and literature checks all pass.

Version {VERSION} contains {N['n_points']} points for {N['n_catalysts']} catalysts from {N['n_papers']} papers, every one verified row by row against its source. Placing each point against its own ceiling shows that most published PDH results are collected far from equilibrium (median $\eta$ = {f(N['eta_median'], 2)}), that the few results above the ceiling fall within tolerance on a propylene-yield basis, consistent with conversion lost to side reactions, that {N['n_quoted_conv_off']} of {N['n_quoted_conv']} equilibrium conversions printed in the literature differ from thermodynamics by {f(N['quoted_conv_off_min'])}–{f(N['quoted_conv_off_max'])} points, and that a common deactivation constant reproduces most reported values while exposing a unit inconsistency in one study. For electrified heating, the benchmark records the temperature basis explicitly, because a 10 °C error moves the ceiling by about 4.0 points under typical conditions.

Planned releases will add digitized figure data, beginning with the deferred microwave, Ca-promoted Pt–Sn and atom-trapped Pt–Sn studies, broaden coverage of Pt-free catalysts (chromia, gallia and vanadia) and of electrified heating, extend the search beyond open-access papers, add an equilibrium-normalized rate layer, and accept contributed data from laboratories. We hope that a shared, open reference point will help researchers and engineers compare new catalysts and new heating methods on equal terms.

# Data availability

The dataset, codebook, extraction protocol with decision record, verification log, provenance log, search and screening logs, QA reports and the complete pipeline that regenerates every number, table and figure in this paper are archived on Zenodo (version {VERSION}: https://doi.org/{DOI_V}; all versions: https://doi.org/{DOI_C}) [37] and developed at {REPO}. Data and documentation are released under the Creative Commons Attribution 4.0 International License and code under the MIT License. The NASA coefficients are in the public domain. Full texts of the source papers are not redistributed.

# Conflict of interest

The author is a co-author of one of the included studies (Ref. [10], source S0017).

# Acknowledgments

The author thanks the authors of the included studies for reporting their results in tabulated form, and the maintainers of Europe PMC, Crossref, Cantera and the THERMO library for open infrastructure.

# References

[1] J. J. H. B. Sattler, J. Ruiz-Martinez, E. Santillan-Jimenez and B. M. Weckhuysen, Catalytic dehydrogenation of light alkanes on metals and metal oxides, Chem. Rev. 114, 10613 (2014).

[2] Z. Nawaz, Light alkane dehydrogenation to light olefin technologies: a comprehensive review, Rev. Chem. Eng. 31, https://doi.org/10.1515/revce-2015-0012 (2015).

[3] Z.-P. Hu, D. Yang, Z. Wang and Z.-Y. Yuan, State-of-the-art catalysts for direct dehydrogenation of propane to propylene, Chin. J. Catal. 40, 1233 (2019).

[4] S. Chen, X. Chang, G. Sun, T. Zhang, Y. Xu, Y. Wang, C. Pei and J. Gong, Propane dehydrogenation: catalyst development, new chemistry, and emerging technologies, Chem. Soc. Rev. 50, 3315 (2021).

[5] A. H. Motagamwala, R. Almallahi, J. Wortman, V. O. Igenegbai and S. Linic, Stable and selective catalysts for propane dehydrogenation operating at thermodynamic limit, Science 373, 217 (2021).

[6] Q. Cheng, X. Yao, L. Ou, Z. Hu, Y. Pan, L. Zheng, N. Morlanes, E. Abou-Hamad, X. Li, Y. Han and J. Gascon, Highly efficient catalytic propane dehydrogenation driven by MFI zeolite defect sites, Nat. Commun. 16, 5696 (2025).

[7] Y. Yuan, E. Huang, S. Hwang, P. Liu and J. G. Chen, Confining platinum clusters in indium-modified ZSM-5 zeolite to promote propane dehydrogenation, Nat. Commun. 15, 6529 (2024).

[8] S. T. Wismann, J. S. Engbæk, S. B. Vendelbo, F. B. Bendixen, W. L. Eriksen, K. Aasberg-Petersen, C. Frandsen, I. Chorkendorff and P. M. Mortensen, Electrified methane reforming: a compact approach to greener industrial hydrogen production, Science 364, 756 (2019).

[9] Y. Kwak, C. Wang, C. A. Kavale, K. Yu, E. Selvam, R. Mallada, J. Santamaria, I. Julian, J. M. Catala-Civera, H. Goyal, W. Zheng and D. G. Vlachos, Microwave-assisted, performance-advantaged electrification of propane dehydrogenation, Sci. Adv. 9, eadi8219 (2023).

[10] A. Rout, S. Lambert, A. Nair, K. Arole, D. Sengupta, M. A. Barteau, B. A. Wilhite and M. J. Green, Radio-frequency heating for catalytic propane dehydrogenation, React. Chem. Eng. 9, 3211 (2024).

[11] L. M. Martínez-Prieto, J. Marbaix, J. M. Asensio, C. Cerezo-Navarrete, P.-F. Fazzini, K. Soulantica, B. Chaudret and A. Corma, Ultrastable magnetic nanoparticles encapsulated in carbon for magnetically induced catalysis, ACS Appl. Nano Mater. 3, 7076 (2020).

[12] A. Bordet, W. Leitner and B. Chaudret, Magnetically induced catalysis: definition, advances, and potential, Angew. Chem. Int. Ed. 64, e202424151 (2025).

[13] H. Liu, K. Liu, H. Zhu, W. Guo and Y. Li, Explainable machine-learning predictions for catalysts in CO~2~-assisted propane oxidative dehydrogenation, RSC Adv. 14, 7276 (2024).

[14] A. Owsienko, P. Stangl, N. Madubuko, R. Lenz and M. Haumann, Statistical and predictive analysis of supported catalytically active metal solutions (SCALMS) in propane dehydrogenation, ChemCatChem 17, e00893 (2025).

[15] M. D. Wilkinson, M. Dumontier, I. J. Aalbersberg, G. Appleton, M. Axton, A. Baak, N. Blomberg, J.-W. Boiten, L. B. da Silva Santos, P. E. Bourne et al., The FAIR Guiding Principles for scientific data management and stewardship, Sci. Data 3, 160018 (2016).

[16] B. J. McBride, S. Gordon and M. A. Reno, Coefficients for calculating thermodynamic and transport properties of individual species, NASA TM-4513 (National Aeronautics and Space Administration, 1993).

[17] Cantera Developers, Cantera: an object-oriented software toolkit for chemical kinetics, thermodynamics, and transport processes, version 3.2.0 (2025), https://www.cantera.org.

[18] P. J. Linstrom and W. G. Mallard, NIST Chemistry WebBook, NIST Standard Reference Database Number 69 (2026), accessed 19 October 2026.

[19] C. Bell and contributors, Thermo: chemical properties component of the Chemical Engineering Design Library (ChEDL) (2026), https://github.com/CalebBell/thermo.

[20] The Europe PMC Consortium, Europe PMC: a full-text literature database for the life sciences and platform for innovation, Nucleic Acids Res. 43, D1042 (2014).

[21] J. Zhang, R. Ma, H. Ham, K.-i. Shimizu and S. Furukawa, Electroassisted propane dehydrogenation at low temperatures: far beyond the equilibrium limitation, JACS Au 1, 1688 (2021).

[22] A. Rohatgi, WebPlotDigitizer (2026), https://automeris.io.

[23] N. Zhang, Y. Shan, J. Song, X. Fan, L. Kong, X. Xiao, Z. Xie and Z. Zhao, Dendritic mesoporous silica nanoparticle supported PtSn catalysts for propane dehydrogenation, Int. J. Mol. Sci. 23, 12724 (2022).

[24] H. Niu, J. Ma, L. Gan and K. Li, The acid roles of PtSn@Al~2~O~3~ in the synthesis and performance of propane dehydrogenation, Molecules 29, 2959 (2024).

[25] Crossref, Crossref REST API (2026), https://api.crossref.org, accessed 19 October 2026.

[26] N. Iwanojko, E. Brack, D. Gioffrè, K. Sakamoto and C. Copéret, Tuning structure and activity of propane dehydrogenation catalysts using tailored PtSn alloys, Chem. Sci. 17, 18027 (2026).

[27] G. Festa, A. Serrano-Lotina, E. Meloni, R. Portela, C. Ruocco, M. Martino and V. Palma, Support screening to shape propane dehydrogenation SnPt-based catalysts, Ind. Eng. Chem. Res. 63, 16269 (2024).

[28] H. Ye, L. Cao, M. Gu, H. Nie, Q. Gu, B. Yang, Y. Bai, Q. Nie, W. Huang and J. Lu, Atomically precise design of PtSn catalyst for the understanding of the role of Sn in propane dehydrogenation, Precis. Chem. 2, 245 (2024).

[29] G.-D. Wang, J.-W. Jiang, Z.-J. Sui, Y.-A. Zhu and X.-G. Zhou, Kinetic promotion effect of hydrogen and dimethyl disulfide addition on propane dehydrogenation over the Pt–Sn–K/Al~2~O~3~ catalyst, ACS Omega 7, 30773 (2022).

[30] Y. Nakaya, J. Hirayama, S. Yamazoe, K.-i. Shimizu and S. Furukawa, Single-atom Pt in intermetallics as an ultrastable and selective catalyst for propane dehydrogenation, Nat. Commun. 11, 2838 (2020).

[31] K. Searles, G. Siddiqi, O. V. Safonova and C. Copéret, Silica-supported isolated gallium sites as highly active, selective and stable propane dehydrogenation catalysts, Chem. Sci. 8, 2661 (2017).

[32] D. Zhao, X. Tian, D. E. Doronkin, S. Han, V. A. Kondratenko, J.-D. Grunwaldt, A. Perechodjuk, T. H. Vuong, J. Rabeah, R. Eckelt, U. Rodemerck, D. Linke, G. Jiang, H. Jiao and E. V. Kondratenko, In situ formation of ZnO~x~ species for efficient propane dehydrogenation, Nature 599, 234 (2021).

[33] E. V. Golubina, I. Y. Kaplin, A. V. Gorodnova, E. S. Lokteva, O. Y. Isaikina and K. I. Maslakov, Non-oxidative propane dehydrogenation on CrO~x~-ZrO~2~-SiO~2~ catalyst prepared by one-pot template-assisted method, Molecules 27, 6095 (2022).

[34] L. Rochlitz, J. W. A. Fischer, Q. Pessemesse, A. H. Clark, A. Ashuiev, D. Klose, P.-A. Payard, G. Jeschke and C. Copéret, Ti-doping in silica-supported PtZn propane dehydrogenation catalysts: from improved stability to the nature of the Pt–Ti interaction, JACS Au 3, 1939 (2023).

[35] N. Raman, M. Wolf, M. Heller, N. Heene-Würl, N. Taccardi, M. Haumann, P. Felfer and P. Wasserscheid, GaPt supported catalytically active liquid metal solution catalysis for propane dehydrogenation – support influence and coking studies, ACS Catal. 11, 13423 (2021).

[36] B. Zhao, Z. Xu, G. Li, G. Meng, H. Chen, T. Zhao, H. Zhu, D. Zhao, M. Gao, M. Ye and Z. Liu, Unveiling the role of local temperature gradients in individual zeolites containing metal active sites, Chem. Sci. 17, 12925 (2026).

[37] S. Lambert, OpenPDH-Bench: an open, equilibrium-referenced benchmark of propane dehydrogenation catalyst performance, version {VERSION} (Zenodo, 2026), https://doi.org/{DOI_V}.
"""


def render(src):
    """Fill {placeholders} with values; {{ and }} are literal braces (LaTeX)."""
    import re
    pat = re.compile(r"\{((?:N\[|f\(|int\(|abs\(|VERSION|DOI_V|DOI_C|REPO|T\d|RF_XEQ)[^{}]*)\}")
    out = pat.sub(lambda m: str(eval(m.group(1))), src)
    return out.replace("{{", "{").replace("}}", "}")


TEXT = render(TEXT_SRC)


def reference_docx(path):
    subprocess.run(["pandoc", "-o", path, "--print-default-data-file", "reference.docx"], check=True)
    d = Document(path)
    st = d.styles
    for name in ("Normal", "Body Text", "First Paragraph", "Compact", "Table Caption", "Image Caption", "Caption", "Bibliography", "Abstract"):
        try:
            s = st[name]
        except KeyError:
            continue
        s.font.name = "Times New Roman"
        s.font.size = Pt(11)
        s.font.color.rgb = RGBColor(0, 0, 0)
    for s in st:
        if s.name in ("Table Caption", "Image Caption", "Caption"):
            s.font.size = Pt(9.5)
            s.font.italic = False
    sizes = {"title": 16, "heading 1": 13, "heading 2": 11.5, "heading 3": 11}
    for s in st:
        if s.name is None or s.name.lower() not in sizes:
            continue
        size = sizes[s.name.lower()]
        s.font.name = "Times New Roman"
        s.font.size = Pt(size)
        s.font.bold = True
        s.font.italic = False
        s.font.color.rgb = RGBColor(0, 0, 0)
    for name in ("Body Text", "First Paragraph"):
        try:
            st[name].paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
            st[name].paragraph_format.space_after = Pt(6)
        except KeyError:
            pass
    d.save(path)


if __name__ == "__main__":
    md = os.path.join(OUT, "OpenPDH-Bench_preprint.md")
    open(md, "w", encoding="utf-8").write(TEXT)
    refdoc = os.path.join(OUT, ".reference.docx")
    reference_docx(refdoc)
    docx = os.path.join(OUT, "OpenPDH-Bench_preprint.docx")
    subprocess.run(["pandoc", md, "-f", "markdown+tex_math_dollars+pipe_tables+superscript+subscript+implicit_figures",
                    "-o", docx, "--reference-doc", refdoc, "--resource-path", OUT], check=True)
    # tables: full width, small font, borders top/bottom like a journal table
    d = Document(docx)
    for tbl in d.tables:
        tbl.style = d.styles["Table"] if "Table" in [s.name for s in d.styles] else tbl.style
        for row in tbl.rows:
            for cell in row.cells:
                for p in cell.paragraphs:
                    for r in p.runs:
                        r.font.size = Pt(8.5)
    d.save(docx)
    print("wrote", os.path.relpath(docx, ROOT))

#!/usr/bin/env python3
"""build_figure_workbook.py: the preprint's figures and tables as an editable Excel workbook.

Plain-language note: run code/06_manuscript_assets.py first. This script then
writes paper/manuscript/OpenPDH-Bench_figures_and_tables.xlsx: one sheet per
figure (its data plus an Excel chart you can restyle) and one per table (with
formulas, so derived columns recalculate if you change an input).

Usage: python tools/build_figure_workbook.py
"""
import os

import pandas as pd
from openpyxl import Workbook
from openpyxl.chart import Reference, ScatterChart, Series
from openpyxl.chart.marker import Marker
from openpyxl.drawing.image import Image
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "paper", "manuscript")
A = pd.read_pickle(os.path.join(OUT, ".assets.pkl"))
BLUE, ORANGE, GREEN, GREY = "2A78D6", "EB6834", "1BAF7A", "52514E"
F = "Arial"
HEAD = Font(name=F, bold=True)
NOTE = Font(name=F, italic=True, color="52514E", size=9)
FILL = PatternFill("solid", fgColor="EEF3FA")

wb = Workbook()


def sheet(name, note):
    ws = wb.create_sheet(name)
    ws["A1"] = note
    ws["A1"].font = NOTE
    return ws


def table(ws, df, row=3, col=1, fmt=None):
    for j, c in enumerate(df.columns):
        cell = ws.cell(row, col + j, c)
        cell.font = HEAD
        cell.fill = FILL
        ws.column_dimensions[get_column_letter(col + j)].width = max(11, len(str(c)) + 2)
    for i, r in enumerate(df.itertuples(index=False), start=1):
        for j, v in enumerate(r):
            if isinstance(v, float) and pd.isna(v):
                v = None
            cell = ws.cell(row + i, col + j, v.item() if hasattr(v, "item") else v)
            cell.font = Font(name=F)
            if fmt and df.columns[j] in fmt:
                cell.number_format = fmt[df.columns[j]]
    return row + len(df)


def chart(title, xt, yt, xmin=None, xmax=None, ymin=None, ymax=None, w=16, h=11):
    c = ScatterChart()
    c.title, c.style, c.width, c.height = title, 13, w, h
    c.scatterStyle = "lineMarker"
    c.x_axis.title, c.y_axis.title = xt, yt
    c.x_axis.scaling.min, c.x_axis.scaling.max = xmin, xmax
    c.y_axis.scaling.min, c.y_axis.scaling.max = ymin, ymax
    c.x_axis.delete = c.y_axis.delete = False
    c.roundedCorners = False
    c.legend.position = "b"
    c.legend.overlay = False
    c.title.overlay = False
    c.x_axis.majorGridlines = None
    return c


def add(c, ws, xcol, ycol, r0, r1, name, color, line=False, dash=None, marker="circle", size=5, hollow=False, width=19050):
    s = Series(Reference(ws, min_col=ycol, min_row=r0, max_row=r1), Reference(ws, min_col=xcol, min_row=r0, max_row=r1), title=name)
    if line:
        s.marker = Marker("none")
        s.graphicalProperties.line.solidFill = color
        s.graphicalProperties.line.width = width
        if dash:
            s.graphicalProperties.line.dashStyle = dash
        s.smooth = False
    else:
        s.marker = Marker(marker, size=size)
        if hollow:
            s.marker.graphicalProperties.noFill = True
        else:
            s.marker.graphicalProperties.solidFill = color
        s.marker.graphicalProperties.line.solidFill = color
        s.graphicalProperties.line.noFill = True
    c.series.append(s)


# ---------------------------------------------------------------- README
ws = wb.active
ws.title = "README"
lines = [
    ("OpenPDH-Bench v1.0.1: data behind every figure and table of the preprint", HEAD),
    ("", None),
    ("Each 'Fig' sheet holds the plotted data and an Excel chart drawn from it. Click a chart to restyle it (colours, fonts, axis ranges) or to copy it into Word.", None),
    ("Each 'Table' sheet holds the table as printed. Columns marked (formula) recalculate if you change an input, so you can check each derived number.", None),
    ("Figure 2 is a contour map, which Excel cannot draw from a grid; its sheet holds the full grid and the overlaid points, plus the published image.", None),
    ("Figure 4 uses a numbered x axis (family index); the family names are listed next to the data.", None),
    ("The PNG figures in the Word manuscript come from code/06_manuscript_assets.py; this workbook is rebuilt by tools/build_figure_workbook.py from the same numbers.", None),
    ("If you edit a value here, the repository data are unchanged: corrections to the data go into data/extraction/ and the scripts are re-run.", None),
    ("", None),
    ("Sheets", HEAD),
]
names = [("Fig1", "Equilibrium conversion against temperature (Eq. 8)"), ("Fig2", "Ceiling map, 1 bar, with dataset conditions"),
         ("Fig3", "Initial conversion against own ceiling"), ("Fig4", "Approach to equilibrium by family"),
         ("Fig5", "Quoted equilibria against this work"), ("Fig6", "RF against conventional heating, by cycle"),
         ("Table1", "Thermodynamic validation"), ("Table2", "Ceiling under common conditions"), ("Table3", "Composition by family"),
         ("Table4", "Quoted equilibrium values"), ("Table5", "Deactivation constants"), ("Table6", "RF against conventional heating"),
         ("Data", "The full v1.0.1 release table (openpdh_measurements.csv)")]
for i, (txt, f) in enumerate(lines, start=1):
    ws.cell(i, 1, txt).font = f or Font(name=F)
for i, (s, d) in enumerate(names, start=len(lines) + 1):
    ws.cell(i, 1, s).font = Font(name=F, bold=True)
    ws.cell(i, 2, d).font = Font(name=F)
ws.column_dimensions["A"].width = 14
ws.column_dimensions["B"].width = 60

# ---------------------------------------------------------------- Fig1
f1 = A["fig1"]
ws = sheet("Fig1", "Fig. 1. Equilibrium propane conversion (%) for C3H8 = C3H6 + H2, from code/pdh_equilibrium.py. Thick lines 1 bar; thin lines pure propane at 0.2 and 3 bar.")
end = table(ws, f1, fmt={c: "0.0" for c in f1.columns[1:]})
c = chart("Fig. 1", "Temperature (°C)", "Xeq (%)", 400, 750, 0, 100)
for j, (color, dash, wdt) in enumerate([(BLUE, None, 28575), (ORANGE, None, 28575), (GREEN, None, 28575), (ORANGE, "sysDot", 12700), (ORANGE, "dash", 12700)]):
    add(c, ws, 1, j + 2, 4, end, f1.columns[j + 1], color, line=True, dash=dash, width=wdt)
ws.add_chart(c, "H3")

# ---------------------------------------------------------------- Fig2
g = A["fig2_grid"]
ws = sheet("Fig2", "Fig. 2. Xeq at 1 bar (%) by temperature (columns, °C) and inlet propane mole fraction (rows, balance inert, no co-feed). Points: hydrogen-free, propylene-free, atmospheric-pressure rows of the dataset.")
ws.cell(3, 1, "y_C3H8 \\ T (°C)").font = HEAD
for j, T in enumerate(g.columns, start=2):
    ws.cell(3, j, int(T)).font = HEAD
for i, (y, r) in enumerate(g.iterrows(), start=4):
    ws.cell(i, 1, float(y)).number_format = "0.0000"
    for j, v in enumerate(r, start=2):
        ws.cell(i, j, float(v)).number_format = "0.0"
r0 = 4 + len(g) + 2
ws.cell(r0, 1, "Overlaid points").font = HEAD
table(ws, A["fig2_points"], row=r0 + 1)
img = Image(os.path.join(OUT, "fig2_ceiling_map.png"))
img.width, img.height = img.width * 0.35, img.height * 0.35
ws.add_image(img, "AM3")

# ---------------------------------------------------------------- Fig3
f3 = A["fig3"]
ws = sheet("Fig3", "Fig. 3. Initial points (time on stream ≤ 0.5 h). One column pair per series so each can be styled separately. Reference lines: X = Xeq, η = 0.5, η = 0.8.")
blocks = []
col = 1
for lab, color, m in (("Pt–Sn", BLUE, False), ("Other Pt-based", ORANGE, False), ("Pt-free", GREEN, False)):
    s = f3[(f3["group"] == lab) & (f3["heating_mode"] == "conventional")][["X_eq_pct", "conversion_pct"]]
    n_all = (f3["group"] == lab).sum()
    ws.cell(2, col, f"{lab} ({n_all})").font = HEAD
    end = table(ws, s, row=3, col=col)
    blocks.append((col, end, f"{lab} ({n_all})", color, "circle", False))
    col += 3
e = f3[f3["heating_mode"] != "conventional"][["X_eq_pct", "conversion_pct", "group"]]
ws.cell(2, col, "Electrified heating").font = HEAD
end = table(ws, e, row=3, col=col)
blocks.append((col, end, "Electrified heating", GREY, "diamond", True))
col += 4
ref = pd.DataFrame({"x": [0, 100], "X = Xeq": [0, 100], "eta 0.8": [0, 80], "eta 0.5": [0, 50]})
ws.cell(2, col, "Reference lines").font = HEAD
table(ws, ref, row=3, col=col)
c = chart("Fig. 3", "Xeq at reported conditions (%)", "Reported initial conversion X (%)", 0, 100, 0, 100, w=15, h=15)
for k, (nm, dash) in enumerate((("X = Xeq", "dash"), ("η = 0.8", None), ("η = 0.5", None))):
    add(c, ws, col, col + 1 + k, 4, 5, nm, GREY if k == 0 else "BBBBBB", line=True, dash=dash, width=12700)
for c0, end, nm, color, mk, hollow in blocks:
    add(c, ws, c0, c0 + 1, 4, end, nm, color, marker=mk, size=8 if hollow else 4, hollow=hollow)
ws.add_chart(c, get_column_letter(col + 5) + "3")

# ---------------------------------------------------------------- Fig4
f4 = A["fig4"].sort_values(["family_index", "measurement_id"])
ws = sheet("Fig4", "Fig. 4. η = X/Xeq for all points, by family (x = family index + random jitter). Median column is a formula over each family's rows.")
end = table(ws, f4, fmt={"eta": "0.000"})
fams = list(dict.fromkeys(f4["family"]))
mc = 7
for j, h in enumerate(["family_index", "family", "median_eta (formula)", "first_row", "last_row"]):
    ws.cell(3, mc + j, h).font = HEAD
for i, f in enumerate(fams, start=4):
    rows = f4.reset_index(drop=True).index[f4["family"].values == f] + 4
    ws.cell(i, mc, i - 3)
    ws.cell(i, mc + 1, f)
    ws.cell(i, mc + 2, f"=MEDIAN(E{rows.min()}:E{rows.max()})").number_format = "0.000"
    ws.cell(i, mc + 3, int(rows.min()))
    ws.cell(i, mc + 4, int(rows.max()))
mend = 3 + len(fams)
c = chart("Fig. 4", "Family index (see table)", "Approach to equilibrium η = X/Xeq", 0, len(fams) + 1, 0, 1.3)
gc = 13
for lab, color in (("Pt–Sn", BLUE), ("Other Pt-based", ORANGE), ("Pt-free", GREEN)):
    s = f4[f4["family"].map(lambda f: "Pt–Sn" if f == "Pt-Sn" else ("Other Pt-based" if f.startswith("Pt") else "Pt-free")) == lab]
    ws.cell(2, gc, lab).font = HEAD
    e2 = table(ws, s[["x_jittered", "eta"]], row=3, col=gc, fmt={"eta": "0.000"})
    add(c, ws, gc, gc + 1, 4, e2, lab, color, size=3)
    gc += 3
add(c, ws, mc, mc + 2, 4, mend, "Median", "000000", marker="dash", size=12)
ws.add_chart(c, get_column_letter(gc + 1) + "3")

# ---------------------------------------------------------------- Fig5
q = A["fig5"][["quote_id", "quantity", "temperature_C", "pressure_bar", "y_C3H8_in", "y_H2_in", "quoted_value_pct", "this_calc_same_quantity_pct"]].copy()
ws = sheet("Fig5", "Fig. 5. Equilibrium values printed in source papers against this work's single-reaction value for the same quantity. Difference is a formula.")
end = table(ws, q)
ws.cell(3, 9, "difference_pp (formula)").font = HEAD
ws.cell(3, 10, "within ±2 (formula)").font = HEAD
for r in range(4, end + 1):
    ws.cell(r, 9, f"=G{r}-H{r}").number_format = "0.00"
    ws.cell(r, 10, f'=IF(ABS(I{r})<=2,"yes","no")')
band = pd.DataFrame({"x": [20, 90], "y = x": [20, 90], "+2": [22, 92], "-2": [18, 88]})
table(ws, band, row=3, col=12)
# split series for colours
agree = q[(abs(q["quoted_value_pct"] - q["this_calc_same_quantity_pct"]) <= 2)]
off = q[(abs(q["quoted_value_pct"] - q["this_calc_same_quantity_pct"]) > 2) & (q["quantity"] == "conversion")]
yl = q[q["quantity"] == "propylene_yield"]
r = 8
for nm, df in (("Conversion, agrees", agree), ("Conversion, differs by >2 points", off), ("Propylene yield (S0008)", yl)):
    ws.cell(r, 12, nm).font = HEAD
    e2 = table(ws, df[["this_calc_same_quantity_pct", "quoted_value_pct", "quote_id"]], row=r + 1, col=12)
    df.attrs["rows"] = (r + 2, e2)
    r = e2 + 2
c = chart("Fig. 5", "Single-reaction equilibrium, this work (%)", "Equilibrium value quoted in source (%)", 20, 90, 20, 90, w=15, h=15)
add(c, ws, 12, 13, 4, 5, "y = x", GREY, line=True, width=9525)
add(c, ws, 12, 14, 4, 5, "+2 points", "BBBBBB", line=True, dash="dash", width=9525)
add(c, ws, 12, 15, 4, 5, "−2 points", "BBBBBB", line=True, dash="dash", width=9525)
for (nm, df, color, mk, hollow) in (("Conversion, agrees", agree, BLUE, "circle", False), ("Conversion, differs by >2 points", off, ORANGE, "circle", False),
                                    ("Propylene yield (S0008)", yl, ORANGE, "triangle", True)):
    a, b = df.attrs["rows"]
    add(c, ws, 12, 13, a, b, nm, color, marker=mk, size=7, hollow=hollow)
ws.add_chart(c, "Q3")

# ---------------------------------------------------------------- Fig6 / Table6
rf = A["rf"]
for name, note in (("Fig6", "Fig. 6. RF against conventional heating (CH) of the same catalyst (S0017). eta0 and kd_std are formulas (Eq. 10, Eq. 11 with Δt = 1 h)."),
                   ("Table6", "Table VI. RF against conventional heating (CH), S0017. eta0 = X0/Xeq and kd_std (Eq. 11, Δt = 1 h) are formulas.")):
    ws = sheet(name, note)
    df = rf[["Mode", "Cycle", "X0_pct", "Xf_pct", "S0_pct", "Xeq_pct"]]
    end = table(ws, df)
    ws.cell(3, 7, "eta0 (formula)").font = HEAD
    ws.cell(3, 8, "kd_std_h-1 (formula)").font = HEAD
    for r in range(4, end + 1):
        ws.cell(r, 7, f"=C{r}/F{r}").number_format = "0.000"
        ws.cell(r, 8, f"=(LN((1-D{r}/100)/(D{r}/100))-LN((1-C{r}/100)/(C{r}/100)))/1").number_format = "0.000"
    if name == "Fig6":
        for k, (col, yt, lo, hi) in enumerate(((7, "η0 = X0/Xeq", 0.4, 1.0), (8, "kd_std (1/h)", 0.6, 1.1))):
            c = chart(f"Fig. 6{'ab'[k]}", "Cycle", yt, 0.5, 4.5, lo, hi, w=11, h=8)
            add(c, ws, 2, col, 4, 7, "RF", ORANGE, line=True, width=19050)
            add(c, ws, 2, col, 4, 7, "RF points", ORANGE, marker="circle", size=7)
            add(c, ws, 2, col, 8, 11, "CH", BLUE, line=True, width=19050)
            add(c, ws, 2, col, 8, 11, "CH points", BLUE, marker="square", size=7)
            ws.add_chart(c, "J3" if k == 0 else "J20")

# ---------------------------------------------------------------- Table1
ws = sheet("Table1", "Table I. NASA-derived properties against independent references (values as in qa_equilibrium.txt; Kp references from the THERMO/CHEMICALS library). Difference is a formula.")
t1 = pd.DataFrame([["ΔfH298(C3H8) / kJ mol-1", -104.679, -104.70, "abs"], ["ΔfH298(C3H6) / kJ mol-1", 19.710, 20.41, "abs"],
                   ["S298(C3H6) / J mol-1 K-1", 266.666, 266.82, "abs"], ["Kp at 500 °C", 0.031138, 0.029960, "rel"],
                   ["Kp at 550 °C", 0.106136, 0.102849, "rel"], ["Kp at 600 °C", 0.314794, 0.307298, "rel"], ["Kp at 650 °C", 0.830661, 0.817068, "rel"]],
                  columns=["Quantity", "This work", "Reference", "type"])
end = table(ws, t1)
ws.cell(3, 5, "Difference (formula)").font = HEAD
for r in range(4, end + 1):
    if ws.cell(r, 4).value == "abs":
        ws.cell(r, 5, f"=B{r}-C{r}").number_format = "+0.000;-0.000"
    else:
        ws.cell(r, 5, f"=B{r}/C{r}-1").number_format = "+0.00%;-0.00%"

# ---------------------------------------------------------------- Table2
ref = pd.read_csv(os.path.join(ROOT, "data", "processed", "equilibrium_reference.csv"))
ref = ref[(ref["P_bar"] == 1.0) & (ref["T_C"].between(450, 700))]
piv = ref.pivot_table(index="T_C", columns="feed", values="X_eq").reset_index()
kp = ref.groupby("T_C")["Kp"].first().reset_index()
t2 = kp.merge(piv, on="T_C")
ws = sheet("Table2", "Table II. Xeq (fraction) at 1 bar, from data/processed/equilibrium_reference.csv (the full grid includes 0.2, 0.5 and 3 bar).")
table(ws, t2, fmt={c: "0.0000" for c in t2.columns[2:]} | {"Kp": "0.000000"})

# ---------------------------------------------------------------- Data + Table3
data = pd.read_csv(os.path.join(ROOT, "data", "processed", "openpdh_measurements.csv"))
wsd = sheet("Data", "OpenPDH-Bench v1.0.1 release table (data/processed/openpdh_measurements.csv). Column definitions: docs/CODEBOOK.md.")
dend = table(wsd, data)
fcol = get_column_letter(list(data.columns).index("family") + 1)
ecol = get_column_letter(list(data.columns).index("approach_to_eq") + 1)
t3 = A["family"]
ws = sheet("Table3", "Table III. Composition by family. N_pts and max η are formulas over the Data sheet; N_src, N_cat and median η are counts and medians from code/06_manuscript_assets.py.")
end = table(ws, t3[["Family", "N_src", "N_cat", "median_eta"]])
ws.cell(3, 5, "N_pts (formula)").font = HEAD
ws.cell(3, 6, "max_eta (formula)").font = HEAD
for r in range(4, end):
    ws.cell(r, 5, f"=COUNTIF(Data!${fcol}$4:${fcol}${dend},A{r})")
    ws.cell(r, 6, f"=_xlfn.MAXIFS(Data!${ecol}$4:${ecol}${dend},Data!${fcol}$4:${fcol}${dend},A{r})").number_format = "0.000"
ws.cell(end, 5, f"=SUM(E4:E{end - 1})")
ws.cell(end, 6, f"=MAX(Data!${ecol}$4:${ecol}${dend})").number_format = "0.000"

# ---------------------------------------------------------------- Table4
ws = sheet("Table4", "Table IV. Equilibrium values printed in the source papers. Δ = quoted − this work (formula); † when |Δ| > 2 percentage points.")
q4 = A["fig5"][["quote_id", "location", "quantity", "temperature_C", "pressure_bar", "y_C3H8_in", "y_H2_in", "quoted_value_pct", "this_calc_same_quantity_pct", "method_stated"]]
end = table(ws, q4)
ws.cell(3, 11, "Δ_pp (formula)").font = HEAD
ws.cell(3, 12, "flag (formula)").font = HEAD
for r in range(4, end + 1):
    ws.cell(r, 11, f"=H{r}-I{r}").number_format = "+0.00;-0.00"
    ws.cell(r, 12, f'=IF(ABS(K{r})>2,"†","")')

# ---------------------------------------------------------------- Table5
ws = sheet("Table5", "Table V. Reported against recomputed deactivation constants. kd_std (Eq. 11) and the ratio are formulas from X0, Xf and Δt.")
kd = A["kd"][["catalyst_id", "label", "T_C", "X0_pct", "Xf_pct", "dt_h", "kd_rep"]]
end = table(ws, kd)
ws.cell(3, 8, "kd_std_h-1 (formula)").font = HEAD
ws.cell(3, 9, "ratio kd_std/kd_rep (formula)").font = HEAD
for r in range(4, end + 1):
    ws.cell(r, 8, f"=(LN((1-E{r}/100)/(E{r}/100))-LN((1-D{r}/100)/(D{r}/100)))/F{r}").number_format = "0.00000"
    ws.cell(r, 9, f"=H{r}/G{r}").number_format = "0.00"

for w in wb.worksheets:
    for row in w.iter_rows(min_row=3, max_row=3):
        for cell in row:
            cell.alignment = Alignment(wrap_text=False)
    w.freeze_panes = "A4" if w.title not in ("README",) else None
p = os.path.join(OUT, "OpenPDH-Bench_figures_and_tables.xlsx")
wb.save(p)
print("wrote", os.path.relpath(p, ROOT))

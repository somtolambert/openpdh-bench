# Verification log

*Plain language: a public record of the maintainer checking the dataset against the source papers, row by row. A paper is marked verified in `data/extraction/sources.csv` only after every one of its rows has been checked here.*

## Status

| Paper | Rows | Catalysts | Verified | Date | Corrections |
|---|---|---|---|---|---|
| S0001 (Martínez-Prieto 2020) | 2 | 1 | yes | 2026-11-28 | none; 2 quoted equilibria checked 2026-11-29 |
| S0002 (Iwanojko 2026) | 11 | 4 | yes | 2026-11-28 | heating mode confirmed (flag removed) |
| S0003 (Festa 2024) | 8 | 4 | yes | 2026-11-28 | none to values; WHSV basis noted |
| S0004 (Zhang 2022) | 5 | 5 | yes | 2026-11-29 | none; 7 quoted equilibria checked 2026-11-29 |
| S0005 (Niu 2024) | 8 | 4 | yes | 2026-11-29 | none |
| S0006 (Ye 2024) | 14 | 6 | yes | 2026-11-29 | pressure now stated, not assumed |
| S0007 (Wang 2022) | 29 | 1 | yes | 2026-11-29 | 1 catalyst correction (loadings) |
| S0008 (Nakaya 2020) | 4 | 2 | yes | 2026-11-29 | quoted equilibrium relabelled as a propylene yield |
| S0009 (Searles 2017) | 2 | 1 | yes | 2026-11-29 | Ga loading added from elemental analysis |
| S0010 (Zhao 2021) | 3 | 2 | yes | 2026-11-30 | pressure 1.2 bar stated (was assumed atmospheric) |
| S0011 (Golubina 2022) | 6 | 2 | yes | 2026-11-30 | no corrections |
| S0012 (Cheng 2025) | 13 | 7 | yes | 2026-12-01 | Sn loading and one yield added; equilibrium method recorded |
| S0013 (Yuan 2024) | 6 | 2 | yes | 2026-12-01 | Pt and In loadings of C02 added |
| S0014 (Rochlitz 2023) | 14 | 3 | yes | 2026-12-02 | no corrections |
| S0015 (Raman 2021) | 9 | 3 | yes | 2026-12-02 | no corrections |
| S0016 (Zhao 2026) | 3 | 3 | yes | 2026-12-06 | no corrections |
| S0017 (Rout 2024) | 16 | 1 | yes | 2026-11-28 | none to values; 2 notes clarified |

## Checks and corrections

Each entry: date, row ID, what was checked, result, and any correction (old value to new value, with the paper location).

### 2026-11-28: S0017 (Rout et al., Reaction Chemistry & Engineering, 2024), verified by SL

- Rows S0017-C01-M01 to M16 (Table 1, RF and conventional heating, cycles 1 to 4, initial and final): every value checked against the paper (temperature, pressure, feed, flow, catalyst mass, time on stream, conversion, selectivity). All 16 match. No corrections.
- Catalyst S0017-C01 (loading, support, synthesis, pretreatment): matches. No correction.
- Catalyst mass: confirmed to be the whole washcoat mass. Value unchanged; note added to all 16 rows.
- Selectivity basis: molar basis confirmed. Unchanged.
- Temperature measurement: RF rows read by pyrometer at a spot on top of the catalyst-coated monolith through the reactor wall; conventional rows by a thermocouple at the center of the monolith. Labels unchanged; description added to the row notes.
- Reactor pressure: atmospheric (confirmed earlier, 19 Oct 2026).

### 2026-11-28: S0001 (Martínez-Prieto et al., ACS Applied Nano Materials, 2020), verified by SL

- Rows S0001-C01-M01 and M02 (Table 1, PDH rows at 44 and 65 mT): every value checked against the paper. Both match. No corrections.
- Catalyst S0001-C01: matches. No correction.
- Temperature basis: kept as bed thermocouple (the measured value, which the authors note may be below the catalyst-surface temperature); conversions kept from Table 1 rather than the rounded text.

### 2026-11-28: S0002 (Iwanojko et al., Chemical Science, 2026), verified by SL

- Rows S0002-C01-M01 to S0002-C04-M02 (Table 3, 0.2, 2 and 30 h): every value checked against the paper. All 11 match. No value corrections.
- Catalysts S0002-C01 to C04 (measured loadings, SiO2-700 support, SOMC synthesis, H2 pretreatment at 600 C): all match.
- Heating mode: a tubular furnace was used, so `conventional` is now confirmed; the `heating_mode_inferred` flag is removed from all 11 rows and a note added.
- Pressure: kept as 1 bar gauge (2.01325 bar absolute).

### 2026-11-28: S0003 (Festa et al., Industrial & Engineering Chemistry Research, 2024), verified by SL

- Rows S0003-C01-M01 to S0003-C03-M03 (text and Tables 1 and 3): every value checked against the paper. All 8 match.
- Catalysts S0003-C01 to C04: all match.
- Space velocity: the paper states WHSV = 4 h-1 on the total feed (propane + steam). Kept on the benchmark's propane basis (3.63 h-1) so it compares with other studies; the paper's stated value and basis are now in each row's notes.

### 2026-11-29: S0004 (Zhang et al., International Journal of Molecular Sciences, 2022), verified by SL

- Rows S0004-C01-M01 to S0004-C05-M01 (Section 2.2 text and Table 2): every value checked against the paper. All 5 match, including the 34.9% initial conversion of Pt1Sn2/DMSN in Table 2. No corrections.
- Catalysts S0004-C01 to C05: all match.

### 2026-11-29: Gap found in the verification workbook

The workbook used for S0017, S0001, S0002, S0003 and S0004 listed measurements and catalysts but not the equilibrium conversions that papers print (`quoted_equilibria.csv`, 11 rows from S0001, S0004, S0008 and S0012). A tab for them has been added. The 2 rows from S0001 and 7 from S0004 are still to be checked; until they are, those two papers are verified for their measurements and catalysts only. S0017, S0002 and S0003 print no equilibrium values, so they are unaffected.

### 2026-11-29: Quoted equilibria of S0001 and S0004, checked by SL

- S0001-Q01 and Q02 (Table 1) and S0004-Q01 to Q07 (Table 2): temperature, feed and quoted equilibrium conversion checked against each paper. All 9 match. No corrections. S0001 and S0004 are now verified in full.

### 2026-11-29: S0005 (Niu et al., Molecules, 2024), verified by SL

- Rows S0005-C01-M01 to S0005-C04-M02 (Table 2, initial and final): every value checked against the paper. All 8 match. No corrections.
- Catalysts S0005-C01 to C04: all match (Pt and Sn loadings are not reported in the paper).
- Feed: the Methods feed (16% C3H8, 20% H2, balance N2) is kept over the Fig. 5 caption (C3H8:N2 = 1:5); the conflict stays flagged.
- Deactivation constants: kept as printed, with the QA warning that they are about 60 to 80 times smaller than the paper's own formula gives from its Table 2 conversions.
- Run length: final time on stream kept at about 4 h, as the text states.

### 2026-11-29: S0006 (Ye et al., Precision Chemistry, 2024), verified by SL

- Rows S0006-C01-M01 to S0006-C04-M03 (text describing Figs. 4a, 5a and 5d): every value checked against the paper. All 14 match. No value corrections.
- Catalysts S0006-C01 to C06: all match.
- Pressure: Section 2.3 states atmospheric pressure, so `pressure_assumed` is now FALSE for all 14 rows (value unchanged, 1.01325 bar). Section 2.3 also gives 0.05 g catalyst diluted with 1 g quartz in a 10 mm quartz reactor; added to the row notes.
- The three 550 C initial conversions above the equilibrium ceiling (S0006-C01-M01, C03-M01, C04-M01) are kept as printed, with their flag.
- S0006-C04-M03 (600 C): the caption flow (30 mL/min) and stated WHSV (17.7 h-1) are kept; the conflict with the Methods flow stays flagged.
- Approximate and lower-bound values are kept with their flags; the same rule applies to the other papers that give approximate values.

### 2026-11-29: S0007 (Wang et al., ACS Omega, 2022), verified by SL

- Rows S0007-C01-M01 to M29 (Table 2, experiments 1 to 29): every value checked against the paper. All 29 match. No value corrections.
- **Correction, catalyst S0007-C01:** loadings were entered as not reported. Section 3.1 (Catalyst Properties) gives ICP-AES results of 0.27 wt% Pt, 0.13 wt% Sn and 0.1 wt% K, with a trace of Fe. `active_elements` changed from `Pt:na;Sn:na;K:na` to `Pt:0.27;Sn:0.13;K:0.1`, `loading_basis` from `unreported` to `measured`, and the trace Fe noted in `synthesis`.
- Sulfur (DMDS) and propylene co-feeds: all 29 runs kept; the propylene co-feed stays in the ceiling and the temperature stays labelled as the set point.

### 2026-11-29: S0008 (Nakaya et al., Nature Communications, 2020), verified by SL

- Rows S0008-C01-M01 to S0008-C02-M03 (results text on Fig. 4 and Suppl. Fig. 14): every value checked against the paper. All 4 match. No value corrections.
- Catalysts S0008-C01 and C02: both match.
- The 650 C run's "37 to 38% for several hours" stays entered as 37% at the start of the run, flagged as a range.
- **Correction, quoted equilibrium S0008-Q01:** the paper's "about 60%" is an equilibrium propylene *yield*, not an equilibrium propane conversion. The quoted-equilibrium table could only hold a conversion, so it now has a `quantity` column (`conversion` or `propylene_yield`), and the value column is renamed `quoted_value_pct`. S0008-Q01 is labelled `propylene_yield`; the other 10 quoted values are conversions. The check compares like with like: in the single-reaction ceiling every converted propane becomes propylene, so its equilibrium propylene yield equals its equilibrium conversion (67.7% here). The paper's lower 60% may count side products, which the single-reaction ceiling leaves out.

### 2026-11-29: S0009 (Searles et al., 2017), verified by SL

- Rows S0009-C01-M01 and M02 (PDH paragraph of the Results, Fig. 4): both match. No value corrections.
- Catalyst S0009-C01: matches. **Addition from the maintainer's note:** the Supporting Information synthesis of material 3 gives elemental analysis Ga 1.45 wt%, so the Ga loading is now entered as `Ga:1.45`, `measured` (previously not reported). The synthesis entry now names the thermolysis conditions (high vacuum, stepwise to 500 C, 10 h at 500 C).
- Decisions J17 and J18 ruled "keep as entered" for every paper they touch: when a paper does not name its heating method and a tube furnace is implied, heating is `conventional` with the flag `heating_mode_inferred` (72 rows); an "initial" value with no stated time is entered at time on stream 0.

### 2026-11-30: S0010 (Zhao et al., Nature, 2021), verified by SL

- Rows S0010-C01-M01, C01-M02 and C02-M01 (main text, Extended Data Fig. 1a): conversions, times, feed, flow and mass all match.
- **Correction, all 3 rows (from the maintainer's note):** the Methods ("Catalytic tests") state a total pressure of 1.2 bar absolute. The rows had atmospheric pressure assumed (1.01325 bar). Now 1.2 bar, not assumed. The ceiling at 550 C, 40% propane drops from 42.1% to 39.4%; the reductively treated catalyst's "about 30%" is 0.76 of the corrected ceiling.
- Catalysts S0010-C01 and C02: match. The maintainer's note quotes the ICP result of 1.2 wt% Zn for S-1_1(H2). In the paper, S-1_1(H2) is a different material: the silicalite-1 layer collected after a two-layer H2 treatment with ZnO upstream behind quartz wool. It is not the ZnO + S-1_1 physical mixture these two catalysts are, so 1.2 wt% is not entered for them. Their loading, previously not reported, is now Zn 6.4 wt% nominal: the paper's 8 wt% ZnO converted to Zn (8 x 65.38/81.38); the support entry keeps "8 wt% ZnO" as printed.

### 2026-11-30: S0011 (Golubina et al., Molecules, 2022), verified by SL

- Rows S0011-C01-M01 to C02-M03 (Section 2.2 text and Fig. 6): all 6 match. No value corrections. Pressure 1 bar as stated; the 9CrZrSi values stay entered as approximate text values (J10); the initial points with no stated time stay at time 0 (J18).
- Catalysts S0011-C01 (ZrSi support) and C02 (9CrZrSi): both match.

### 2026-12-01: S0012 (Cheng et al., 2025), verified by SL

- Rows S0012-C01-M01 to C07-M02 (Results, Fig. 4a to 4d): all 13 match. No value corrections.
- **Addition, S0012-C02-M02:** the text gives the propylene yield over Pt@MFI at 12 h as 6.7% beside the 6.9% conversion; the yield is now entered.
- Catalysts: all 7 match. **Addition, S0012-C01:** the Methods give the Pt and Sn amounts in Pt@Sn-MFI as 0.4 and 0.8 wt%; Sn, previously not reported, is now 0.8.
- Quoted equilibrium S0012-Q01: matches, and is an equilibrium propane conversion. **Addition:** the Suppl. Fig. 6 caption says it was calculated with Aspen Plus at a propane partial pressure of 0.10; `method_stated` now records this. This project's single-reaction value is 63.6%, 1.0 point above the paper's 62.6%.
- Decision J13 ruled "keep as entered": the paper's GHSV per gram of catalyst is converted to WHSV on the propane basis at STP.

### 2026-12-01: S0013, verified by SL

- Rows S0013-C01-M01 to C02-M02 (Results text, Fig. 2a, 2f, 2g): all 6 match. No value corrections.
- Catalysts S0013-C01 and C02: both match. **Addition, S0013-C02 (from the maintainer's note on the Methods):** Pt/In-Si-MFI is 1 wt% Pt on In/Si-MFI of 4.5 wt% In, made by the same two-step method as Pt/In-ZSM-5 (In/Si-MFI reduced at 550 C, then the Pt precursor introduced). Loadings, previously not reported, are now Pt 1, In 4.5 (nominal); the In value is that of In/Si-MFI before Pt was added.
- Decision J11 ruled "keep as entered": the captions' 20.3 kPa is the propane partial pressure (20 vol% propane in Ar at atmospheric total pressure), not the total pressure. The ceiling at 550 C stays 52.5%.

### 2026-12-02: S0014, verified by SL

- Rows S0014-C01-M01 to C03-M06 (Tables 2 and 3): all 14 match. No value corrections. Pressure stays 1 barg (2.01325 bar absolute) as stated; temperature basis bed thermocouple.
- Catalysts S0014-C01 to C03: all 3 match (measured loadings).
- Decision J14 ruled "keep as entered": the paper's WHSV per gram of Pt is converted to per gram of catalyst with each catalyst's measured Pt loading, marked `computed`.

### 2026-12-02: S0015, verified by SL

- Rows S0015-C01-M01 to C03-M03 (Table 3, 500, 550 and 600 C): all 9 match. No value corrections. Temperature basis stays `setpoint`; pressure assumed atmospheric.
- Catalysts S0015-C01 to C03: all 3 match (measured Ga and Pt loadings).

### 2026-12-06: S0016 (Zhao et al., Chemical Science, 2026), verified by SL

- Rows S0016-C01-M01, C02-M01 and C03-M01 (Results, thermometry and durability sections, Fig. 2a): all 3 match. No value corrections. The values stay entered as approximate text values (J10).
- Catalysts S0016-C01 to C03: all 3 match.
- Decision J15 ruled "keep as entered": the paper's WHSV per gram of zeolite is entered as reported, not converted to per gram of catalyst.

With S0016, all 17 papers are verified row by row: 153 measurements, 51 catalysts and 11 quoted equilibrium values.

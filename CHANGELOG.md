# Changelog

## v1.0.1 (2026-12-16)

Zenodo: https://doi.org/10.5281/zenodo.25307043 (all versions: https://doi.org/10.5281/zenodo.25307042).

Every paper verified row by row by the maintainer against the source; see docs/VERIFICATION_LOG.md.

- Verification marks reset. In v1.0.0 every paper was marked as verified (`verified_by`) when the release was approved, before a row-by-row check of each paper against its source had been done. The marks are now cleared and are being re-entered paper by paper as each one is verified row by row; progress and every correction are recorded in `docs/VERIFICATION_LOG.md`.
- S0016 verified row by row (3 rows, 3 catalysts): no corrections; WHSV per g zeolite kept as reported. All 17 papers are now verified.
- S0015 verified row by row (9 rows, 3 catalysts): no corrections.
- S0014 verified row by row (14 rows, 3 catalysts): no corrections; WHSV per g Pt converted to per g catalyst confirmed.
- S0013 verified row by row (6 rows, 2 catalysts): no value corrections; Pt (1 wt%) and In (4.5 wt%) loadings of S0013-C02 added from the Methods; 20.3 kPa confirmed as propane partial pressure.
- S0012 verified row by row (13 rows, 7 catalysts, 1 quoted equilibrium): no value corrections; Sn loading of S0012-C01 (0.8 wt%) and the 12 h propylene yield of S0012-C02-M02 (6.7%) added from the paper; S0012-Q01 method recorded as Aspen Plus.
- S0011 verified row by row (6 rows, 2 catalysts): no corrections.
- S0010 verified row by row (3 rows, 2 catalysts): pressure corrected from assumed atmospheric to the stated 1.2 bar absolute (ceiling 42.1% to 39.4%); Zn loading of both catalysts entered as 6.4 wt% nominal from the printed 8 wt% ZnO.
- S0009 verified row by row (2 rows, 1 catalyst): no value corrections; Ga loading of S0009-C01 added from the SI elemental analysis (1.45 wt%, measured). Inferred heating mode and time-0 initial points confirmed for all papers.
- S0008 verified row by row (4 rows, 2 catalysts): no value corrections.
- Quoted equilibria now record which quantity the paper quoted: new required column `quantity` (`conversion` or `propylene_yield`), and `X_eq_quoted_pct` renamed `quoted_value_pct`. S0008's value is an equilibrium propylene yield and is now labelled and compared as one; the processed check column is renamed `this_calc_same_quantity_pct`.
- S0007 verified row by row (29 rows, 1 catalyst): catalyst loadings corrected from "not reported" to the ICP-AES values in Section 3.1 (0.27 wt% Pt, 0.13 wt% Sn, 0.1 wt% K); all 29 runs kept.
- S0006 verified row by row (14 rows, 6 catalysts): no value corrections; pressure is now marked as stated (Section 2.3) rather than assumed, and the reactor and catalyst dilution are noted. The three above-ceiling rows are kept and flagged, and approximate values are kept and flagged here and in every other paper.
- S0005 verified row by row (8 rows, 4 catalysts): no corrections; the Methods feed, the printed kd values (with their warning) and the 4 h run length are kept.
- Quoted equilibria of S0001 (2) and S0004 (7) checked: all match.
- S0004 verified row by row (5 rows, 5 catalysts): no corrections. Its 7 quoted equilibrium values, and S0001's 2, were missing from the verification workbook at first; they were checked afterwards (see the S0001/S0004 quoted-equilibria line above).
- S0003 verified row by row (8 rows, 4 catalysts): no value corrections; each row now records the paper's stated WHSV (4 h-1, total-feed basis) beside the propane-basis value.
- S0002 verified row by row (11 rows, 4 catalysts): no value corrections; heating mode confirmed as a tubular furnace, so its inferred-heating flag is removed.
- S0001 verified row by row (2 rows, 1 catalyst): no corrections.
- S0017 verified row by row (16 rows, 1 catalyst): no value corrections; row notes now state that the catalyst mass is the whole washcoat and describe where each temperature was measured.

## v1.0.0 (2026-10-19)

First public release.

- 153 reported test points for 51 catalysts from 17 peer-reviewed papers (2017 to 2026), all checked against the source papers by the curator.
- Heating modes: conventional, induction (magnetically induced) and radio-frequency.
- Equilibrium layer: single-reaction ceiling from NASA TM-4513 data for every row; 18 of 18 physics checks pass, including agreement with NIST heats of formation and with an independent property library.
- Comparison columns: approach to equilibrium, above-ceiling flag, propylene yield, computed space velocity, deactivation constant on one common definition.
- Quoted-equilibrium check: 11 equilibrium values printed in papers compared with the calculator; 5 differ by more than 2 percentage points.
- Codebook, extraction protocol with decision record, provenance log, search and screening logs, QA reports.

# Paper outline (IEEE conference style) — OUTLINE ONLY

Working title (author to finalise): *Transparent Estimation of
Contained-Metal Value and Multi-Criteria Recycling Recommendation
for End-of-Life Laptops in India*

Target: ICICIS 2027 (IEEE, Pune, full paper deadline 31 Mar 2027).
Author writes all final text in own words. This file is structure,
evidence mapping, and honesty guardrails — not draft prose.

## Abstract (bullets to cover, ~150–200 words)
- Problem: India e-waste scale (Fig. 1), no public ground-truth
  recycler payout data.
- Approach: literature composition ranges × dated metal prices ×
  teardown-anchored board-mass model; uncertainty + sensitivity;
  ML surrogate; multi-criteria route scoring.
- Headline results: median PCB contained-metal value ≈ ₹327/laptop
  (base case, gross upper bound, Pd excluded); Au ≈ 80% of value;
  reuse/refurbish ranks first under stated weights.
- Limitation sentence in abstract itself (estimate, not payout).

## I. Introduction
- Global context: 62 Bt e-waste 2022, 22.3% formally recycled
  (Global E-waste Monitor 2024).
- India: CPCB FY2020-21→2024-25 generated/recycled (Fig. 1,
  Table I); EPR rules 2022, 106 categories; reporting-regime caveat.
- Gap: valuation studies often hide coefficients / synthetic
  targets; no open Indian recycler payout dataset.
- Contributions (claim only these): (1) transparent, sourced,
  reproducible value-estimation framework with intervals;
  (2) sensitivity showing which assumptions dominate;
  (3) ML surrogate framing with oracle baseline;
  (4) multi-criteria recommendation with weight-stability check.

## II. Related Work
- WPCB composition/value: Cui & Anderson 2020 (ranges, 2017
  $15,231/t baseline); Priya & Hait 2017 (PCB 3–6% device mass).
- Recovery processes: RSC Sustainability 2025 (pyro/hydro/biometal
  recovery ranges, cost/emission ordering); J. Cleaner Production
  2024 hydro leaching + GWP; Waste Management 2024 LCA caveat
  (electricity mix flips hydro vs pyro).
- Reuse benefits: Fraunhofer/Interzero 2025; André et al. 2019;
  Williams & Sasaki 2003.
- ML for e-waste value (imaging/component detection etc.) — note
  difference: those need teardown/imaging ground truth we lack.

## III. Data
- Table I: CPCB series + source + EPR method caveat.
- Laptops: 992 India 2025 listings, 27 cols, CC0, Smartprix scrape;
  retail specs, NOT end-of-life units; missing weight/Wh/casing/
  condition — explicitly not fabricated.
- Prices: World Bank Pink Sheet monthly to 2026-11 (CC BY 4.0);
  USD/INR FRED DEXINUS; Pd price missing → Pd excluded.
- Composition: Cui & Anderson Table 1 ranges (Table II in paper).

## IV. Methodology
- A. Board-mass model: equation, Apple teardown anchors
  (51–250 g), GPU/category factors labelled assumptions,
  low/base/high = 0.6×/1×/1.6×.
- B. Value model: Σ mass × fraction range × dated price;
  100% recovery = gross upper bound; battery partial value
  (Ni+Cu+Al, Argonne BatPaC) reported separately, not summed.
- C. ML surrogate: features, grouped split, models, oracle =
  formula itself; permutation importance.
- D. Recycling recommendation: criteria, weights
  (.35/.25/.20/.20), score sources vs labelled assumptions,
  weight-sensitivity protocol.

## V. Results
- Fig. 2 value distribution + by category (Gaming median ₹521,
  Convertible ₹251; overall median ₹327).
- Fig. 3 metal contribution: Au ₹2,166/kg PCB (~80% of ₹2,701),
  Cu ₹260, Sn ₹167, Ag ₹87, rest small; Pd excluded note.
- Fig. 4 sensitivity tornado: board mass −40/+60%, composition
  −36/+30%, gold ±20% price → ±16% value.
- Fig. 5 + Table: ML surrogate MAE (GB ₹0.3, RF ₹0.6, LR ₹5.6,
  mean baseline ₹97.7) vs oracle 0 — surrogate fidelity only.
- Fig. 6 route-score heatmap + category recommendations table;
  reuse first everywhere; PCB final route hydro if not reused;
  ranking flips only at extreme weights (state which).

## VI. Discussion
- Why contained value (hundreds of ₹) ≪ retail price and ≪ old
  paper's ~₹23k: recovery, processing, grade discount, Pd,
  non-PCB components excluded — recycler payout will differ.
- What would validate: recycler buy-back quotes, teardown masses,
  condition/age data, Pd price series.
- Policy/practice: EPR, formalisation, reuse hierarchy.

## VII. Limitations (own section, do not bury)
- No ground-truth payout data; estimate is model-based upper bound.
- Board mass modelled, not measured; anchors mostly Apple 2013–19.
- Composition ranges from mixed WPCB studies, not laptop-specific.
- Pd, Fe, display, casing excluded; battery partial only.
- ML learns the assumption function; correlations built in.
- Route scores convert qualitative ordering to numbers; no plant
  cost/emission data; condition/age unknown → default hierarchy.
- CPCB generation is EPR-model estimate; regime change Apr 2023.

## VIII. Conclusion & Future Work
- Framework + findings restated with caveats; collect recycler
  quotes/teardowns; add Pd; per-unit triage with condition;
  extend beyond laptops.

## Tables / figures mapping
| Item | Source file |
|---|---|
| Fig. 1 CPCB generated vs recycled | results/figures/fig1_cpcb_india_ewaste.png |
| Fig. 2 value histogram + category box | fig2_value_distribution.png |
| Fig. 3 metal contribution | fig3_metal_contribution.png |
| Fig. 4 sensitivity tornado | fig4_sensitivity_tornado.png |
| Fig. 5 ML surrogate MAE | fig5_ml_surrogate_mae.png |
| Fig. 6 route-score heatmap | fig6_recycling_route_scores.png |
| Table I CPCB data | data/raw/cpcb_ewaste_india.csv |
| Table II composition ranges | docs/composition_coefficients.md |
| Table III sensitivity | results/tables/module4_sensitivity.csv |
| Table IV ML results | results/tables/module5_ml_results.csv |
| Table V route scores / category recs | results/tables/module6_*.csv |

## Claims we CAN make
- Transparent, reproducible estimate with sourced coefficients,
  intervals, and sensitivity; code+data in repo.
- Au dominates contained PCB value at Nov-2026 prices (~80%).
- Board-mass/composition assumptions dominate uncertainty.
- ML surrogate approximates the formula closely (fidelity claim).
- Under stated weights, reuse ranks first; ranking stability
  quantified.

## Claims we CANNOT make
- Real scrap/recycler payout accuracy; any R²/MAE vs real value.
- "Optimal" recycling route in absolute terms.
- Per-laptop true board mass/composition; battery/display value.
- GHG savings quantified from our scores; India-wide totals
  extrapolated from 992 retail listings.
- Anything from the old e-waste-final paper (R²=0.9888 etc.).

## References (from docs/ — verify each before submission)
1. Cui & Anderson, Metals 2020, 10, 462. DOI 10.3390/met10040462.
2. MoEFCC/CPCB via Parliament: RS Unstarred Q.525 (04.12.2025);
   LS Unstarred Q.2571 (09.03.2026).
3. Global E-waste Monitor 2024 (ITU/UNITAR).
4. RSC Sustainability 2025, 3, 2434–2454. DOI 10.1039/D5SU00049A.
5. J. Cleaner Production 2024, 435, 140458 (hydro leaching LCA).
6. Waste Management 2024, WPCB Cu/Au LCA (electricity-mix caveat).
7. Priya & Hait 2017 (PCB 3–6% of EEE weight; Das 2009, Li 2004).
8. Chan et al., Scientific Data 2020 (disassembly BOM database).
9. Oguchi et al., Waste Management 2011, 31, 2150–2160.
10. Apple Product Environmental Reports (board-mass anchors,
    list in docs/component_mass_model.md).
11. André et al., Waste Management 2019, 88 (second-hand impact).
12. Williams & Sasaki, IEEE ISEE 2003 (resell/upgrade savings).
13. Fraunhofer UMSICHT/Interzero reuse study, reported 2025.
14. World Bank Commodity Price Data (Pink Sheet), Dec 2026 update.
15. FRED DEXINUS USD/INR series.
16. India laptops dataset 2025 (CC0), abhinavflac/laptops-specs-dataset.
17. Argonne BatPaC (battery Ni/Cu/Al kg/kWh, NMC622).

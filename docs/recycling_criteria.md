# Recycling criteria (Module 6) — sources and assumptions

Multi-criteria scoring, NOT fixed lookup, NOT ML. Scores 0–1 (higher
better): recovery/value retention, GHG benefit, low cost, low hazard.
Base weights: recovery 0.35, GHG 0.25, cost 0.20, hazard 0.20 —
explicit judgement, sensitivity-tested in
`results/tables/module6_weight_sensitivity.csv`.

## Literature anchors
- **Recovery:** Pyrometallurgy 85–98% (base & precious), hydrometallurgy
  80–95% (precious), biometallurgy 50–85%; pyro = high cost, high
  emissions (CO2/dioxins/furans, slag); hydro = moderate cost, lower
  emissions, hazardous wastewater. RSC Sustainability 2025, 3,
  2434–2454, DOI 10.1039/D5SU00049A.
  https://pubs.rsc.org/se/content/articlepdf/2025/su/d5su00049a?page=search
- **Hydro detail:** acidic leaching of WPCB: Cu 99%, Sn 92%, Ni 94%,
  Zn 79%; alkaline: Cu 93%, Sn 96%, Ni 74%, Zn 78%, lower GWP
  (11,395 vs 12,459 kg CO2e/t WPCB). J. Cleaner Production 2024, 435,
  140458. https://research.aalto.fi/en/publications/process-simulation-and-life-cycle-assessment-of-hydrometallurgica/
- **LCA caveat:** pyro can beat hydro on impact with fossil electricity;
  hydro/hybrid wins GWP with carbon-free electricity; both beat primary
  production. Waste Management 2024 (Cu/Au from WPCB LCA).
  https://www.sciencedirect.com/science/article/abs/pii/S0304389424011245
  → GHG ordering hydro>pyro is not universal; sensitivity covers this.
- **Reuse GHG:** refurbished/reused laptops ~31% lower GHG vs new
  (Fraunhofer UMSICHT/Interzero study, reported 2025).
  https://therecycler.com/posts/study-confirms-reuse-cuts-emissions-by-up-to-37/
  Second-hand laptops 39–50% lower impact per year of use, reuse
  activities negligible (André et al., Waste Management 88, 2019, via
  secondary summary). Resell/upgrade ~20×/12× more life-cycle energy
  saving than recycling (Williams & Sasaki, IEEE ISEE 2003).
  http://people.cs.uchicago.edu/~ftchong/290N-F06/Williams&Sasaki2003.pdf

## Labelled assumptions (no direct source)
- Mechanical separation scores: bulk fraction recovery, low precious
  recovery, low GHG/cost — ordinal author-assigned judgement; in practice mechanical
  is pre-treatment before hydro/pyro, not a final precious route.
- Component adjustments (battery pyro Li loss/hazard, display low
  metal value, storage/RAM high reuse value): qualitative, from
  component function; no per-component plant data in hand.
- Cost/hazard numeric scores convert qualitative literature ordering
  (high/moderate/low) to 0–1; they are decision aids, not measured
  ₹/kg or emission factors.
- Reuse gated on functional + battery-safety testing; data wiping
  required for storage. Condition/age not in dataset, so category
  recommendation is a default hierarchy, not per-unit triage.

## Interpretation rule
Report top route WITH its weight-stability share. If ranking flips
under plausible weights, say so — do not claim a uniquely "optimal"
route. Real optimisation needs recycler-specific recovery, cost and
emission data (future work).


## Complete component-by-route scoring matrix

Aggregation: $S=0.35R+0.25G+0.20C+0.20H$ where R=recovery/value retention, G=GHG benefit, C=low cost, H=low hazard (all 0-1, higher better). Scores are literature-anchored ordinal author-assigned judgements (anchors above), not measured plant data.

| Component | Route | R | G | C | H | S | Frac. first (scores ±0.10) | Frac. first (scores+weights) |
|---|---|---|---|---|---|---|---|---|
| battery | reuse_refurbish | 0.70 | 0.85 | 0.60 | 0.60 | 0.697 | 0.992 | 0.965 |
| battery | hydrometallurgy | 0.90 | 0.50 | 0.45 | 0.35 | 0.600 | 0.008 | 0.035 |
| battery | mechanical | 0.35 | 0.60 | 0.70 | 0.40 | 0.492 | 0.000 | 0.000 |
| battery | pyrometallurgy | 0.70 | 0.25 | 0.35 | 0.20 | 0.417 | 0.000 | 0.000 |
| display | reuse_refurbish | 0.85 | 0.85 | 0.65 | 0.90 | 0.820 | 1.000 | 1.000 |
| display | mechanical | 0.55 | 0.65 | 0.80 | 0.70 | 0.655 | 0.000 | 0.001 |
| display | hydrometallurgy | 0.40 | 0.40 | 0.40 | 0.40 | 0.400 | 0.000 | 0.000 |
| display | pyrometallurgy | 0.30 | 0.25 | 0.35 | 0.30 | 0.297 | 0.000 | 0.000 |
| pcb | reuse_refurbish | 0.60 | 0.80 | 0.50 | 0.90 | 0.690 | 0.888 | 0.785 |
| pcb | mechanical | 0.45 | 0.65 | 0.80 | 0.75 | 0.630 | 0.071 | 0.098 |
| pcb | hydrometallurgy | 0.90 | 0.50 | 0.50 | 0.40 | 0.620 | 0.040 | 0.115 |
| pcb | pyrometallurgy | 0.92 | 0.30 | 0.35 | 0.30 | 0.527 | 0.000 | 0.003 |
| storage_ram | reuse_refurbish | 0.90 | 0.85 | 0.75 | 0.95 | 0.867 | 1.000 | 1.000 |
| storage_ram | mechanical | 0.40 | 0.65 | 0.80 | 0.75 | 0.613 | 0.000 | 0.000 |
| storage_ram | hydrometallurgy | 0.85 | 0.50 | 0.50 | 0.40 | 0.603 | 0.000 | 0.000 |
| storage_ram | pyrometallurgy | 0.88 | 0.30 | 0.35 | 0.30 | 0.513 | 0.000 | 0.000 |
| whole_laptop | reuse_refurbish | 0.95 | 0.90 | 0.70 | 0.95 | 0.887 | 1.000 | 1.000 |
| whole_laptop | mechanical | 0.40 | 0.65 | 0.80 | 0.80 | 0.623 | 0.000 | 0.000 |
| whole_laptop | hydrometallurgy | 0.80 | 0.45 | 0.45 | 0.40 | 0.562 | 0.000 | 0.000 |
| whole_laptop | pyrometallurgy | 0.88 | 0.30 | 0.35 | 0.30 | 0.513 | 0.000 | 0.000 |

Score uncertainty: 10,000 Monte Carlo draws, seed 42, each score perturbed independently Uniform(-0.10,+0.10) clipped [0,1], base weights fixed. Combined case: same score perturbation plus weights drawn independently per draw from Dirichlet(alpha), alpha = base_weight × concentration 50 = (17.5, 12.5, 10.0, 10.0) for (recovery, GHG, cost, hazard); Dirichlet mean = base weights, draws sum to 1 by construction. Exact ties for first place share the win fractionally (1/k each); with continuous perturbations ties have probability ~0 and do not affect reported values (verified: rerun reproduces saved table exactly). Reported quantity is the **fraction of simulated scenarios in which the route ranks first**, conditional on the assumed scores, perturbation ranges and weights — not a probability of real-world superiority. Reuse fraction-first = 1.000 whole laptop/display/storage-RAM, 0.992 battery, 0.888 PCB (0.785 combined). Full output: `results/tables/module6_score_uncertainty.csv` (columns `frac_first_*`).

## Per-score justification (how each number was assigned)

Scale convention (author-assigned judgement (no external experts participated)): 0.90–0.95 excellent, 0.75–0.89 good,
0.55–0.74 moderate, 0.35–0.54 poor, ≤0.34 very poor, for that criterion.
Where literature gives a quantitative range, the score is its midpoint
or a stated point inside it; otherwise the score is an ordinal author-assigned judgement
converting the literature's qualitative ordering, labelled as such.
No score is measured plant data.

### Recovery / value retention (R)
- PCB pyrometallurgy 0.92: midpoint of 85–98% base/precious recovery (Phogat et al. 2025).
- PCB hydrometallurgy 0.90: inside 80–95% precious range (Phogat); Cu 93–99% leaching (Nan et al. 2024), discounted for multi-element recovery.
- Battery/storage hydro 0.90/0.85, pyro 0.70/0.88: same anchors; battery pyro discounted for Li loss to slag (author-assigned author-assigned judgement); storage/RAM hydro discounted for small-board handling (author-assigned author-assigned judgement).
- Whole-laptop hydro 0.80 / pyro 0.88: PCB anchors discounted because whole-device feed dilutes grade (author-assigned author-assigned judgement).
- Mechanical 0.35–0.55: bulk fraction separation only, low precious-metal recovery; display 0.55 (glass/Al bulk), PCB 0.45, whole/storage 0.40, battery 0.35 (judgement, no direct source).
- Reuse 0.60–0.95: fraction of function/value retained if unit passes testing (author-assigned author-assigned judgement): whole laptop 0.95, storage/RAM 0.90, display 0.85, battery 0.70 (degradation/safety discount), PCB 0.60 (parts harvest only).

### GHG benefit (G, higher = lower emissions)
- Reuse 0.80–0.90: author-assigned mapping G = 0.5 + saving fraction (0.5 = neutral/no saving, 1.0 = 50% saving). ~31% GHG saving (Fraunhofer/Interzero, commissioned) -> G=0.81; ~41% impact reduction baseline (André et al. 2019) -> G=0.91. Component scores rounded within 0.80-0.90 (whole laptop 0.90, PCB parts-harvest 0.80, others 0.85). This is a stated convention, not a measured emission factor.
- Hydrometallurgy 0.40–0.50: leaching GWP 11,395–12,459 kg CO2e/t WPCB (Nan et al.); ordering vs pyro reverses with electricity mix (Schwartz et al. 2024), hence mid score.
- Pyrometallurgy 0.25–0.30: high emissions (CO2/dioxins/furans, slag) per Phogat et al.; battery lowest (0.25).
- Mechanical 0.60–0.65: low-energy physical separation (author-assigned author-assigned judgement).

### Low cost (C) and low hazard (H)
- Qualitative literature ordering mapped ordinally (author-assigned author-assigned judgement): pyro = high cost (0.35) and high hazard (0.20–0.30); hydro = moderate cost (0.40–0.50), wastewater hazard (0.35–0.40); mechanical = low cost (0.70–0.80), moderate-low hazard (0.40 battery — electrolyte/fire risk — to 0.80 whole); reuse = moderate testing/refurbishment cost (0.50–0.75), low hazard (0.90–0.95) except battery second life 0.60 (safety-gated).
- These are not Rs/kg costs or emission factors; a recycler-specific costing could reorder C/H and is future work.

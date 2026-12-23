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
  recovery, low GHG/cost — ordinal judgement; in practice mechanical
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

Aggregation: $S=0.35R+0.25G+0.20C+0.20H$ where R=recovery/value retention, G=GHG benefit, C=low cost, H=low hazard (all 0-1, higher better). Scores are literature-anchored ordinal judgements (anchors above), not measured plant data.

| Component | Route | R | G | C | H | S | P(top, scores ±0.10) | P(top, scores+weights) |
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

Score-uncertainty: 10,000 Monte Carlo draws, seed 42, each score perturbed independently Uniform(-0.10,+0.10) clipped [0,1]; combined case also draws weights Dirichlet(base×50). Reuse P(top)=1.000 whole laptop/display/storage-RAM, 0.992 battery, 0.888 PCB (0.785 combined). Full output: `results/tables/module6_score_uncertainty.csv`.

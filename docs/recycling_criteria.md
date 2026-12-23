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

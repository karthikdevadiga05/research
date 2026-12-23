# E-Waste Resource Value Estimation — Research Rebuild

Machine learning based estimation of e-waste resource value and
recycling method recommendation for end-of-life laptops (India context).

## Why rebuild
Previous implementation (e-waste-final) used a hand-written formula as
target and trained ML to reverse-engineer it. This rebuild is honest:
transparent, literature-sourced coefficients, uncertainty analysis,
reproducible metrics.

## Plan
1. Data: India laptop specs 2025 (CC0) + CPCB e-waste stats + metal prices
2. Composition model: published PCB/component material fractions (ranges)
3. Value model: composition x dated metal prices, sensitivity analysis
4. ML: predict value estimate from specs, compare vs formula baseline,
   grouped split, no leakage, SHAP
5. Recycling recommendation: multi-criteria scoring
   (recovery %, GHG, cost, hazard) — not fixed lookup
6. Paper: framework + limitations, target ICICIS 2027 (deadline 31 Mar 2027)

## Structure
data/raw, data/processed, src, notebooks, results, paper, docs

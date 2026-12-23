# E-Waste Resource Value Estimation — Research Rebuild

Machine learning based estimation of e-waste resource value and
recycling method recommendation for end-of-life laptops (India context).

## Why rebuild
Previous implementation (e-waste-final) used a hand-written formula as
target and trained ML to reverse-engineer it. This rebuild is honest:
transparent, literature-sourced coefficients, uncertainty analysis,
reproducible metrics.

## Plan
1. Data: India laptop specs 2025 (README states CC0 for data/code; repo LICENSE file is MIT — see docs/DATA_SOURCES.md) + CPCB e-waste stats + metal prices
2. Composition model: published PCB/component material fractions (ranges)
3. Value model: composition x dated metal prices, sensitivity analysis
4. ML: predict value estimate from specs, compare vs formula baseline,
   grouped split, no leakage, SHAP
5. Recycling recommendation: multi-criteria scoring
   (recovery %, GHG, cost, hazard) — not fixed lookup
6. Paper: framework + limitations, target ICICIS 2027 (deadline 31 Mar 2027)

## Structure
data/raw, data/processed, src, notebooks, results, paper, docs

## Run locally
```bash
pip install -r requirements.txt
python run_all.py   # runs src/02..07 in order
```
Outputs: `data/processed/*.csv`, `results/tables/*.csv`, `results/figures/*.png`. Raw data are committed under `data/raw/`; no downloads or API keys needed. Seeds fixed at 42 where randomness is used.

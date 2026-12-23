"""
Module 6: Multi-criteria recycling route recommendation.

Not a fixed lookup and not ML: explicit weighted scoring per component
route. Criteria scores (0-1, higher=better) are literature-anchored
ranges documented in docs/recycling_criteria.md; where literature gives
ranges/qualitative ordering, midpoint/ordinal scores are labelled
assumptions. Weights are explicit and sensitivity-tested.

Routes: reuse/refurbish, hydrometallurgy, pyrometallurgy, mechanical.
Components: whole laptop, PCB, battery, display, storage/RAM.
Applicability: reuse only where functional reuse is plausible.
"""
import itertools
import numpy as np
import pandas as pd

# score = (recovery/value retention, GHG benefit, low cost, low hazard)
# Anchors: RSC Sustainability 2025 pyro 85-98%, hydro 80-95% recovery,
# pyro high emissions/cost, hydro moderate cost, wastewater hazard;
# J Clean Prod 2024 hydro Cu 93-99% etc.; reuse GHG: laptops ~31%
# saving vs new (Fraunhofer/Interzero), second-hand 39-50% lower
# impact/yr (Andre et al. 2019). Mechanical: bulk separation, low
# precious recovery, low GHG/cost/hazard (ordinal assumption).
CRITERIA = {
    # component: route -> [recovery, ghg, cost, hazard, applicable]
    "whole_laptop": {
        "reuse_refurbish": [0.95, 0.90, 0.70, 0.95, True],
        "hydrometallurgy": [0.80, 0.45, 0.45, 0.40, True],
        "pyrometallurgy":  [0.88, 0.30, 0.35, 0.30, True],
        "mechanical":      [0.40, 0.65, 0.80, 0.80, True]},
    "pcb": {
        "reuse_refurbish": [0.60, 0.80, 0.50, 0.90, True],   # parts harvest
        "hydrometallurgy": [0.90, 0.50, 0.50, 0.40, True],
        "pyrometallurgy":  [0.92, 0.30, 0.35, 0.30, True],
        "mechanical":      [0.45, 0.65, 0.80, 0.75, True]},  # pre-treatment
    "battery": {
        "reuse_refurbish": [0.70, 0.85, 0.60, 0.60, True],   # second life, safety-gated
        "hydrometallurgy": [0.90, 0.50, 0.45, 0.35, True],
        "pyrometallurgy":  [0.70, 0.25, 0.35, 0.20, True],   # Li loss, hazard
        "mechanical":      [0.35, 0.60, 0.70, 0.40, True]},
    "display": {
        "reuse_refurbish": [0.85, 0.85, 0.65, 0.90, True],
        "hydrometallurgy": [0.40, 0.40, 0.40, 0.40, True],
        "pyrometallurgy":  [0.30, 0.25, 0.35, 0.30, True],
        "mechanical":      [0.55, 0.65, 0.80, 0.70, True]},
    "storage_ram": {
        "reuse_refurbish": [0.90, 0.85, 0.75, 0.95, True],
        "hydrometallurgy": [0.85, 0.50, 0.50, 0.40, True],
        "pyrometallurgy":  [0.88, 0.30, 0.35, 0.30, True],
        "mechanical":      [0.40, 0.65, 0.80, 0.75, True]},
}
# Per-score justification (full table: docs/recycling_criteria.md):
# Recovery R: pyro PCB 0.92 ~ midpoint of 85-98% literature range;
# hydro PCB 0.90 within 80-95% (Cu 93-99% in Nan et al.); mechanical
# 0.40-0.55 = bulk separation, low precious recovery (judgement);
# reuse 0.60-0.95 = value retained if functional (judgement by
# component: whole/storage high, PCB parts-harvest lower, battery
# second-life discounted for degradation/safety).
# GHG G: reuse 0.80-0.90 from 31-41% saving studies; hydro 0.40-0.50
# mid (leaching GWP quantified, electricity-mix dependent); pyro
# 0.25-0.30 low (high emissions); mechanical 0.60-0.65 (judgement).
# Cost C / Hazard H: qualitative literature ordering (pyro high cost/
# emissions, hydro moderate cost + wastewater hazard, mechanical low
# cost/hazard, reuse low hazard except battery 0.60) mapped to 0-1
# ordinal judgement scores -- not measured Rs/kg or emission factors.
BASE_W = {"recovery": 0.35, "ghg": 0.25, "cost": 0.20, "hazard": 0.20}

def rank(weights):
    rows = []
    for comp, routes in CRITERIA.items():
        for route, (rec, ghg, cost, haz, ok) in routes.items():
            if not ok: continue
            score = (weights["recovery"]*rec + weights["ghg"]*ghg
                     + weights["cost"]*cost + weights["hazard"]*haz)
            rows.append({"component": comp, "route": route,
                         "recovery": rec, "ghg_benefit": ghg,
                         "low_cost": cost, "low_hazard": haz,
                         "weighted_score": round(score, 3)})
    df = pd.DataFrame(rows)
    df["rank"] = df.groupby("component")["weighted_score"].rank(
        ascending=False, method="dense").astype(int)
    return df.sort_values(["component", "rank"])

base = rank(BASE_W)
base.to_csv("results/tables/module6_route_scores.csv", index=False)
print("Base weights", BASE_W); print(base.to_string(index=False))

# Sensitivity: vary each weight 0.1-0.5, renormalise rest proportionally
sens = []
for key in BASE_W:
    for v in [0.1, 0.2, 0.3, 0.4, 0.5]:
        w = {k: (v if k == key else BASE_W[k]*(1-v)/(1-BASE_W[key]))
             for k in BASE_W}
        top = rank(w).query("rank==1")
        for _, r in top.iterrows():
            sens.append({"varied_weight": key, "value": v,
                         "component": r.component, "top_route": r.route})
sens = pd.DataFrame(sens)
sens.to_csv("results/tables/module6_weight_sensitivity.csv", index=False)
stable = sens.groupby("component")["top_route"].agg(
    lambda s: s.value_counts(normalize=True).max()).round(2)
print("\nTop-route stability across weight sweep (share of 20 scenarios):")
print(stable.to_string())
print(sens.groupby(["component","top_route"]).size().to_string())

# Per laptop-category recommendation (whole device first, then components)
cats = pd.read_csv("data/processed/laptops_component_value.csv")
summary = cats.groupby("device_category").agg(
    n=("model","count"), median_pcb_value_inr=("pcb_value_base_inr","median"),
    median_price_inr=("price_inr","median")).reset_index()
top = base.query("rank==1").set_index("component")["route"]
summary["recommended_first_route"] = top["whole_laptop"]
summary["pcb_final_route_if_not_reused"] = base.query(
    "component=='pcb' and route in ['hydrometallurgy','pyrometallurgy']").nsmallest(1,"rank")["route"].iloc[0]
summary["pcb_pretreatment"] = "mechanical (pre-treatment, not final precious recovery)" 
summary["battery_route_if_not_reused"] = base.query(
    "component=='battery' and route!='reuse_refurbish'").nsmallest(1,"rank")["route"].iloc[0]
summary.to_csv("results/tables/module6_category_recommendations.csv", index=False)
print("\n", summary.to_string(index=False))
print("\nNOTE: scores are literature-anchored decision aids, not measured "
      "plant performance; reuse gated on functional/safety testing.")

# --- Score-uncertainty sensitivity (reviewer request) ---
# Perturb every criterion score independently, Uniform(-0.10,+0.10),
# clipped to [0,1], base weights fixed; 10,000 draws, seed 42.
# Combined case: scores perturbed AND weights drawn per draw from
# Dirichlet(alpha), alpha = base_weight * concentration, with
# concentration = 50, i.e. alpha = (17.5, 12.5, 10.0, 10.0) for
# (recovery, GHG, cost, hazard); mean of Dirichlet = base weights,
# each draw renormalised by construction (weights sum to 1).
# Reported quantity: fraction of simulated scenarios in which the
# route ranks first, conditional on these assumed scores/weights --
# NOT a probability of real-world superiority.
# Tie handling: exact ties for the maximum share the win fractionally
# (each tied route credited 1/k); with continuous perturbations exact
# ties have probability ~0, so this does not change reported values.
DIRICHLET_CONCENTRATION = 50
rng = np.random.default_rng(42)
N = 10_000
comps = list(CRITERIA); routes = list(next(iter(CRITERIA.values())))
S = np.array([[CRITERIA[c][r][:4] for r in routes] for c in comps], float)
w_base = np.array([BASE_W[k] for k in ["recovery","ghg","cost","hazard"]])
def top_probs(score_draws, weight_draws):
    # score_draws: (N,comp,route,crit); weight_draws:(N,crit)
    tot = np.einsum("nijc,nc->nij", score_draws, weight_draws)
    is_max = tot == tot.max(axis=2, keepdims=True)
    win_share = is_max / is_max.sum(axis=2, keepdims=True)  # ties split 1/k
    return win_share.mean(axis=0), tot
pert = np.clip(S[None]+rng.uniform(-0.10,0.10,(N,*S.shape)),0,1)
p_score, tot = top_probs(pert, np.tile(w_base,(N,1)))
alpha = w_base * DIRICHLET_CONCENTRATION  # (17.5, 12.5, 10, 10)
w_dir = rng.dirichlet(alpha, size=N)
p_both, _ = top_probs(pert, w_dir)
rows=[]
for i,c in enumerate(comps):
    for j,r in enumerate(routes):
        rows.append({"component":c,"route":r,
          "base_weighted_score":round(float(S[i,j]@w_base),3),
          "frac_first_score_perturb_pm0.10":round(float(p_score[i,j]),3),
          "frac_first_score_and_weight_perturb":round(float(p_both[i,j]),3),
          "mean_score_perturbed":round(float(tot[:,i,j].mean()),3),
          "sd_score_perturbed":round(float(tot[:,i,j].std()),3)})
unc=pd.DataFrame(rows)
unc.to_csv("results/tables/module6_score_uncertainty.csv",index=False)
print("\nScore-uncertainty sensitivity (10,000 draws, seed 42, scores +/-0.10):")
print(unc.to_string(index=False))

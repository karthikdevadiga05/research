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
# Also combined: scores perturbed AND weights drawn Dirichlet centred
# on base weights (concentration 50). Reports P(route ranks first).
rng = np.random.default_rng(42)
N = 10_000
comps = list(CRITERIA); routes = list(next(iter(CRITERIA.values())))
S = np.array([[CRITERIA[c][r][:4] for r in routes] for c in comps], float)
w_base = np.array([BASE_W[k] for k in ["recovery","ghg","cost","hazard"]])
def top_probs(score_draws, weight_draws):
    # score_draws: (N,comp,route,crit); weight_draws:(N,crit)
    tot = np.einsum("ncrc,nc->ncr", score_draws, weight_draws) if False else np.einsum("nijc,nc->nij", score_draws, weight_draws)
    top = tot.argmax(axis=2)
    return np.array([[(top[:,i]==j).mean() for j in range(len(routes))] for i in range(len(comps))]), tot
pert = np.clip(S[None]+rng.uniform(-0.10,0.10,(N,*S.shape)),0,1)
p_score, tot = top_probs(pert, np.tile(w_base,(N,1)))
w_dir = rng.dirichlet(w_base*50, size=N)
p_both, _ = top_probs(pert, w_dir)
rows=[]
for i,c in enumerate(comps):
    for j,r in enumerate(routes):
        rows.append({"component":c,"route":r,
          "base_weighted_score":round(float(S[i,j]@w_base),3),
          "p_top_score_perturb_pm0.10":round(float(p_score[i,j]),3),
          "p_top_score_and_weight_perturb":round(float(p_both[i,j]),3),
          "mean_score_perturbed":round(float(tot[:,i,j].mean()),3),
          "sd_score_perturbed":round(float(tot[:,i,j].std()),3)})
unc=pd.DataFrame(rows)
unc.to_csv("results/tables/module6_score_uncertainty.csv",index=False)
print("\nScore-uncertainty sensitivity (10,000 draws, seed 42, scores +/-0.10):")
print(unc.to_string(index=False))

"""
Module 5: ML surrogate for the transparent value model.

HONEST FRAMING / CIRCULARITY LIMITATION
---------------------------------------
Target = pcb_value_base_inr from Module 4, which is itself a transparent
assumption model: modelled board mass (display/GPU/category formula,
docs/component_mass_model.md) x literature composition x dated metal
prices. It is NOT measured scrap/recycler value. Therefore ML here does
NOT discover real e-waste value and high R2 does NOT validate the value
model. It only shows how well specs can approximate (surrogate) the
formula.

Utility, stated narrowly:
- Fast what-if estimation at scale when re-running composition/price
  scenarios over large catalogues, and a sanity check of which specs
  drive the assumption model (importance = assumption drivers).
- A pipeline ready to retrain IF real teardown/recycler ground truth
  is ever collected; only then would metrics mean external accuracy.

Grouped split by brand+model-family avoids near-duplicate leakage.
Preprocessing fit on train only via sklearn Pipeline.
"""
import re
import numpy as np, pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.dummy import DummyRegressor
from sklearn.ensemble import GradientBoostingRegressor, RandomForestRegressor
from sklearn.impute import SimpleImputer
from sklearn.inspection import permutation_importance
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.model_selection import GroupShuffleSplit
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

try:
    from xgboost import XGBRegressor
    HAS_XGB = True
except ImportError:
    HAS_XGB = False

ROOT = "."
df = pd.read_csv(f"{ROOT}/data/processed/laptops_component_value.csv")

def family(row):
    m = re.sub(r"\b\d{2,}[A-Z0-9-]*\b", "", str(row["model"]).lower())
    m = re.sub(r"[^a-z ]", " ", m)
    return row["brand"] + "|" + " ".join(m.split()[:4])

df["group"] = df.apply(family, axis=1)
TARGET = "pcb_value_base_inr"
NUM = ["price_inr","rating","cpu_core_count","cpu_thread_count","ram_gb",
       "storage_gb","display_size_inch","display_width_px","display_height_px",
       "gpu_vram_gb","gpu_dedicated","warranty_years"]
CAT = ["brand","device_category","cpu_brand","cpu_family","ram_type",
       "storage_type","gpu_brand","gpu_type","os_name"]
X, y, g = df[NUM+CAT], df[TARGET], df["group"]
print(f"rows={len(df)} groups={g.nunique()} target mean=Rs{y.mean():.0f} "
      f"median=Rs{y.median():.0f} range=Rs{y.min():.0f}-{y.max():.0f}")

split = GroupShuffleSplit(n_splits=1, test_size=0.2, random_state=42)
tr, te = next(split.split(X, y, g))
assert not set(g.iloc[tr]) & set(g.iloc[te]), "group leakage"
print(f"train={len(tr)} test={len(te)} test groups={g.iloc[te].nunique()}")

pre = ColumnTransformer([
    ("num", Pipeline([("imp", SimpleImputer(strategy="median")),
                      ("sc", StandardScaler())]), NUM),
    ("cat", Pipeline([("imp", SimpleImputer(strategy="most_frequent")),
                      ("oh", OneHotEncoder(handle_unknown="ignore"))]), CAT)])

models = {
    "MeanBaseline": DummyRegressor(strategy="mean"),
    "LinearRegression": LinearRegression(),
    "RandomForest": RandomForestRegressor(n_estimators=400, random_state=42, n_jobs=-1),
    "GradientBoosting": GradientBoostingRegressor(random_state=42),
}
if HAS_XGB:
    models["XGBoost"] = XGBRegressor(n_estimators=400, learning_rate=0.05,
                                     max_depth=5, random_state=42, n_jobs=-1)

rows, fitted = [], {}
for name, model in models.items():
    pipe = model if name == "MeanBaseline" else Pipeline([("pre", pre), ("m", model)])
    pipe.fit(X.iloc[tr], y.iloc[tr])
    pred = pipe.predict(X.iloc[te]); fitted[name] = pipe
    rows.append({"model": name,
                 "MAE_INR": round(mean_absolute_error(y.iloc[te], pred), 1),
                 "RMSE_INR": round(np.sqrt(mean_squared_error(y.iloc[te], pred)), 1),
                 "R2": round(r2_score(y.iloc[te], pred), 4),
                 "note": "surrogate approx. of Module-4 formula, NOT real scrap accuracy"})
# Oracle: direct formula itself (target by construction)
rows.append({"model": "DirectFormulaOracle", "MAE_INR": 0.0, "RMSE_INR": 0.0,
             "R2": 1.0, "note": "target IS this formula; ML can only approach it"})
res = pd.DataFrame(rows)
res.to_csv(f"{ROOT}/results/tables/module5_ml_results.csv", index=False)
print(res.to_string(index=False))

best = res[res.model != "DirectFormulaOracle"].sort_values("MAE_INR").iloc[0]["model"]
imp = permutation_importance(fitted[best], X.iloc[te], y.iloc[te],
                             n_repeats=10, random_state=42)
pi = pd.DataFrame({"feature": NUM+CAT, "importance_MAE_increase": imp.importances_mean}
                  ).sort_values("importance_MAE_increase", ascending=False)
pi.to_csv(f"{ROOT}/results/tables/module5_permutation_importance.csv", index=False)
print(f"\nPermutation importance ({best}):\n", pi.to_string(index=False))
print("\nLIMITATION: importance shows assumption drivers (display/GPU/category "
      "set board mass), not discovered recycling economics.")

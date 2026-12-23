"""Module 3: transparent PCB material-value estimate.

Value = PCB mass (SCENARIO ASSUMPTION, see below) x element fraction
range (Cui & Anderson, Metals 2020, Table 1) x dated metal price
(World Bank Pink Sheet, latest month) x USD/INR (FRED latest).

ASSUMPTIONS, explicitly not measured data:
- Total PCB mass per laptop (motherboard + memory/storage boards):
  low 0.20 kg / base 0.35 kg / high 0.50 kg. PLACEHOLDER scenario
  pending cited teardown literature; sensitivity shows its effect.
- Gross contained-metal value: recovery rate = 100% upper bound.
  Real recycler value is lower (recovery <100%, processing cost,
  grade discounts). Recovery-rate layer is a later module.
- Palladium EXCLUDED: composition known (27-220 ppm) but no dated
  price series sourced yet. This understates value; Cui & Anderson
  2017 table had Pd as 2nd-largest contributor.
- Fe and Al excluded: no Fe price in Pink Sheet; no Al fraction in
  composition table. Battery/display/casing not included (need
  separate composition sources).
No random noise. This is a model-based estimate with intervals,
NOT ground-truth scrap value.
"""
import pandas as pd
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
prices = pd.read_csv(ROOT / "data/raw/metal_prices_worldbank_monthly.csv")
latest = prices.iloc[-1]
fx = pd.read_csv(ROOT / "data/raw/usd_inr_fred_daily.csv",
                 header=None, names=["date", "inr_per_usd"])
inr = float(fx.inr_per_usd.iloc[-1])
TROY_OZ_G = 31.1035

# USD per kg metal
usd_kg = {
    "Cu": latest["Copper ($/mt)"] / 1000,
    "Sn": latest["Tin ($/mt)"] / 1000,
    "Ni": latest["Nickel ($/mt)"] / 1000,
    "Zn": latest["Zinc ($/mt)"] / 1000,
    "Pb": latest["Lead ($/mt)"] / 1000,
    "Au": latest["Gold ($/troy oz)"] / TROY_OZ_G * 1000,
    "Ag": latest["Silver ($/troy oz)"] / TROY_OZ_G * 1000,
}
# fraction of PCB mass: (low, average, high) Cui & Anderson Table 1
frac = {
    "Cu": (0.138, 0.215, 0.306), "Sn": (0.0069, 0.0409, 0.0736),
    "Ni": (0.000024, 0.0085, 0.0165), "Zn": (0.0004, 0.0134, 0.026),
    "Pb": (0.0039, 0.0277, 0.067),
    "Au": (130e-6, 191e-6, 238e-6), "Ag": (450e-6, 618e-6, 704e-6),
}
# INR value per kg of PCB, per element, low/base/high composition
per_kg = {el: tuple(f * usd_kg[el] * inr for f in frac[el])
          for el in frac}
tot_per_kg = tuple(sum(per_kg[el][i] for el in per_kg) for i in range(3))

print(f"prices month={latest['month']} USD/INR={inr} ({fx.date.iloc[-1]})")
for el in per_kg:
    print(el, "INR/kg PCB low/base/high:",
          [round(v) for v in per_kg[el]])
print("TOTAL INR per kg PCB low/base/high:",
      [round(v) for v in tot_per_kg],
      "= USD/tonne base", round(tot_per_kg[1] / inr * 1000))
print("NOTE Pd excluded (no price series); recovery=100% upper bound")

mass = {"low": 0.20, "base": 0.35, "high": 0.50}  # kg, assumption
df = pd.read_csv(ROOT / "data/processed/laptops_features.csv")
# Same PCB scenario for every laptop: dataset has no board-mass data,
# so per-laptop variation is NOT invented here. Differentiation by
# specs is the ML/surrogate module's job, honestly framed.
df["pcb_value_low_inr"] = round(mass["low"] * tot_per_kg[0])
df["pcb_value_base_inr"] = round(mass["base"] * tot_per_kg[1])
df["pcb_value_high_inr"] = round(mass["high"] * tot_per_kg[2])
df["value_basis"] = (f"PCB contained-metal, {latest['month']} prices, "
                     "Pd excluded, 100% recovery upper bound")
out = ROOT / "data/processed/laptops_value_estimates.csv"
df.to_csv(out, index=False)
print(df[["pcb_value_low_inr", "pcb_value_base_inr",
          "pcb_value_high_inr"]].iloc[0].to_dict())
print("base value as % of median retail price:",
      round(df.pcb_value_base_inr.iloc[0] / df.price_inr.median() * 100, 2))
print("saved", out, len(df), "rows")

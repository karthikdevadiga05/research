"""Module 4: per-laptop component value with modelled board mass.

Replaces Module 3's constant PCB-mass scenario. Board mass is an
ASSUMPTION MODEL anchored to published teardown masses (Apple
environmental reports: circuit boards 51-115 g integrated 11-13in,
133-250 g dedicated-GPU/larger/older; PCB = 3-6% of device weight,
Das et al. 2009 / Li et al. 2004). See docs/component_mass_model.md.

  base_g = (85 + 18*(display_inch-13)) * gpu_factor * category_factor
  gpu_factor: dedicated 1.45 else 1.0
  category_factor: Thin & Light/Convertible 0.90, Gaming 1.10, else 1.00
  low = 0.60*base, high = 1.60*base   (anchor spread at fixed size)

Value = mass x element fraction range (Cui & Anderson, Metals 2020)
x dated price (World Bank Pink Sheet latest) x USD/INR (FRED latest).
Pd EXCLUDED (no price series). Recovery = 100% => gross contained
value, an upper bound, NOT recycler payout. No random noise.

Battery: dataset has no Wh. Category Wh scenario x 4.8 g/Wh;
partial contained value Ni+Cu+Al only (Argonne BatPaC NMC622 kg/kWh;
Co/Li prices and per-model chemistry unknown) reported SEPARATELY,
not added to headline total. Display value excluded (no sourced
composition). Correlations with specs are built in by construction.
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

usd_kg = {
    "Cu": latest["Copper ($/mt)"] / 1000,
    "Sn": latest["Tin ($/mt)"] / 1000,
    "Ni": latest["Nickel ($/mt)"] / 1000,
    "Zn": latest["Zinc ($/mt)"] / 1000,
    "Pb": latest["Lead ($/mt)"] / 1000,
    "Au": latest["Gold ($/troy oz)"] / TROY_OZ_G * 1000,
    "Ag": latest["Silver ($/troy oz)"] / TROY_OZ_G * 1000,
    "Al": latest["Aluminum ($/mt)"] / 1000,
}
frac = {  # (low, average, high) fraction of PCB mass, Cui & Anderson T1
    "Cu": (0.138, 0.215, 0.306), "Sn": (0.0069, 0.0409, 0.0736),
    "Ni": (0.000024, 0.0085, 0.0165), "Zn": (0.0004, 0.0134, 0.026),
    "Pb": (0.0039, 0.0277, 0.067),
    "Au": (130e-6, 191e-6, 238e-6), "Ag": (450e-6, 618e-6, 704e-6),
}
per_kg = {el: tuple(f * usd_kg[el] * inr for f in frac[el]) for el in frac}
tot_per_kg = tuple(sum(per_kg[el][i] for el in per_kg) for i in range(3))

df = pd.read_csv(ROOT / "data/processed/laptops_features.csv")

CAT_FACTOR = {"Thin & Light": 0.90, "Convertible": 0.90, "Gaming": 1.10,
              "Business": 1.00, "General": 1.00}
CAT_WH = {"Thin & Light": 60, "Convertible": 55, "Business": 55,
          "General": 50, "Gaming": 85}  # scenario, not data

df["gpu_flag_missing"] = df.gpu_dedicated.isna().astype(int)
ded = df.gpu_dedicated.fillna(0)
base_g = ((85 + 18 * (df.display_size_inch - 13))
          * ded.map({1.0: 1.45, 0.0: 1.00})
          * df.device_category.map(CAT_FACTOR).fillna(1.00))
df["pcb_mass_low_g"] = (0.60 * base_g).round(0)
df["pcb_mass_base_g"] = base_g.round(0)
df["pcb_mass_high_g"] = (1.60 * base_g).round(0)
for lvl, mass_g, perkg in [("low", df.pcb_mass_low_g, tot_per_kg[0]),
                           ("base", df.pcb_mass_base_g, tot_per_kg[1]),
                           ("high", df.pcb_mass_high_g, tot_per_kg[2])]:
    df[f"pcb_value_{lvl}_inr"] = (mass_g / 1000 * perkg).round(0)

# Battery scenario: partial Ni+Cu+Al value only, kept separate.
df["battery_wh_scenario"] = df.device_category.map(CAT_WH)
df["battery_mass_scenario_g"] = (df.battery_wh_scenario * 4.8).round(0)
batt_kg_per_kwh = {"Ni": 0.52, "Cu": 0.32, "Al": 0.14}  # Argonne NMC622
batt_inr_per_kwh = sum(kg * usd_kg[el] * inr
                       for el, kg in batt_kg_per_kwh.items())
df["battery_partial_value_inr"] = (
    df.battery_wh_scenario / 1000 * batt_inr_per_kwh).round(0)
df["value_basis"] = (f"PCB contained-metal, {latest['month']} prices, "
                     "modelled board mass (assumption), Pd excluded, "
                     "100% recovery upper bound; battery partial separate")

out = ROOT / "data/processed/laptops_component_value.csv"
df.to_csv(out, index=False)

print(f"prices month={latest['month']} USD/INR={inr} ({fx.date.iloc[-1]})")
print("INR per kg PCB low/base/high:", [round(v) for v in tot_per_kg])
print("\nPCB mass base g: mean %.0f median %.0f range %.0f-%.0f"
      % (df.pcb_mass_base_g.mean(), df.pcb_mass_base_g.median(),
         df.pcb_mass_base_g.min(), df.pcb_mass_base_g.max()))
for c in ["pcb_value_low_inr", "pcb_value_base_inr", "pcb_value_high_inr",
          "battery_partial_value_inr"]:
    s = df[c]
    print(f"{c}: mean {s.mean():.0f} median {s.median():.0f} "
          f"p10 {s.quantile(.1):.0f} p90 {s.quantile(.9):.0f} "
          f"range {s.min():.0f}-{s.max():.0f}")
print("\nbase value by category (median INR, median mass g, n):")
print(df.groupby("device_category").agg(
    n=("pcb_value_base_inr", "size"),
    median_value=("pcb_value_base_inr", "median"),
    median_mass_g=("pcb_mass_base_g", "median"),
    median_price=("price_inr", "median")).round(0))
print("\nbase value by dedicated GPU:")
print(df.groupby("gpu_dedicated").pcb_value_base_inr.median())
print("\ncorrelations with pcb_value_base_inr (built-in by construction):")
for c in ["price_inr", "display_size_inch", "gpu_dedicated", "ram_gb",
          "storage_gb"]:
    sub = df[[c, "pcb_value_base_inr"]].dropna()
    print(f"  {c}: Pearson {sub.corr().iloc[0,1]:.3f}  "
          f"Spearman {sub.corr(method='spearman').iloc[0,1]:.3f}  n={len(sub)}")
print("base value as pct of retail price: median %.2f"
      % (100 * (df.pcb_value_base_inr / df.price_inr).median()))

# One-at-a-time sensitivity on mean base value.
mean_base = df.pcb_value_base_inr.mean()
sens = {
    "board mass low (0.6x)": 0.60,
    "board mass high (1.6x)": 1.60,
    "composition low": tot_per_kg[0] / tot_per_kg[1],
    "composition high": tot_per_kg[2] / tot_per_kg[1],
    "gold price -20%": 1 - 0.2 * per_kg["Au"][1] / tot_per_kg[1],
    "gold price +20%": 1 + 0.2 * per_kg["Au"][1] / tot_per_kg[1],
    "no GPU factor (1.0)": ((85 + 18 * (df.display_size_inch - 13))
                            * df.device_category.map(CAT_FACTOR)
                            ).mean() / base_g.mean(),
    "no category factor": ((85 + 18 * (df.display_size_inch - 13))
                           * ded.map({1.0: 1.45, 0.0: 1.00})
                           ).mean() / base_g.mean(),
    "+ battery partial value": 1 + df.battery_partial_value_inr.mean()
    / mean_base,
}
print("\nsensitivity: mean base value INR %.0f; one-at-a-time:" % mean_base)
rows = []
for k, f in sens.items():
    print(f"  {k}: INR {mean_base*f:.0f} ({(f-1)*100:+.1f}%)")
    rows.append({"factor": k, "mean_value_inr": round(mean_base * f),
                 "change_pct": round((f - 1) * 100, 1)})
tab = ROOT / "results/tables"
tab.mkdir(parents=True, exist_ok=True)
pd.DataFrame(rows).to_csv(tab / "module4_sensitivity.csv", index=False)
print("saved", out, len(df), "rows; sensitivity table in", tab)

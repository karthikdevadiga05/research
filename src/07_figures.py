"""Module 7: paper figures (vector PDFs + 300 dpi PNGs in results/figures/).

All figures plot existing module outputs only; no new modelling.
Caveats are printed on the figures themselves so they cannot be
lifted into the paper without their honesty labels:
- value = estimated gross contained value of included PCB metals (Pd excluded, 100% recovery assumed assumed
  modelled board mass), NOT recycler payout, not a guaranteed
  upper bound on total laptop value;
- ML = surrogate approximation of the Module-4 formula, NOT real
  scrap-value accuracy;
- recycling scores = multi-criteria decision aid with labelled
  assumptions, NOT measured plant performance.
"""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FIG = ROOT / "results/figures"
FIG.mkdir(parents=True, exist_ok=True)

plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 11,
    "axes.titlesize": 12, "axes.labelsize": 11,
    "xtick.labelsize": 10, "ytick.labelsize": 10,
    "legend.fontsize": 10, "figure.dpi": 300,
    "savefig.dpi": 300, "savefig.bbox": "tight",
    "pdf.fonttype": 42,
})
TEAL, ORANGE, GREY, GOLD = "#0f766e", "#ea580c", "#6b7280", "#b45309"


def save(fig, name):
    fig.savefig(FIG / name)                       # 300 dpi PNG
    fig.savefig(FIG / (Path(name).stem + ".pdf"))  # vector PDF for LaTeX
    plt.close(fig)
    print("saved", FIG / name, "+ PDF")


# 1) CPCB India e-waste generated vs recycled, FY2020-21..2024-25
cpcb = pd.read_csv(ROOT / "data/raw/cpcb_ewaste_india.csv")
cpcb = cpcb[~cpcb.financial_year.str.contains("provisional")]
fig, ax = plt.subplots(figsize=(7, 4.2))
x = np.arange(len(cpcb)); w = 0.38
ax.bar(x - w/2, cpcb.ewaste_generated_mt / 1e6, w,
       label="Generated", color=GREY)
ax.bar(x + w/2, cpcb.ewaste_recycled_mt / 1e6, w,
       label="Recycled", color=TEAL)
for xi, share in zip(x, cpcb.recycled_share_of_generated_pct):
    ax.annotate(f"{share:.0f}%", (xi, 1.68), ha="center", fontsize=10)
ax.set_xticks(x, ["FY" + y for y in cpcb.financial_year])
ax.set_ylabel("E-waste (million tonnes)")
ax.set_title("India e-waste generated vs recycled (CPCB via MoEFCC)\n"
             "labels: recycled as % of generated (EPR reporting regime "
             "changed Apr 2023)")
ax.legend(frameon=False); ax.set_ylim(0, 1.85)
ax.spines[["top", "right"]].set_visible(False)
save(fig, "fig1_cpcb_india_ewaste.png")

# 2) Value distribution histogram + by category box/strip
val = pd.read_csv(ROOT / "data/processed/laptops_component_value.csv")
fig, axes = plt.subplots(1, 2, figsize=(7.5, 4.0),
                         gridspec_kw={"width_ratios": [1, 1.3]})
axes[0].hist(val.pcb_value_base_inr, bins=30, color=TEAL, alpha=0.85)
axes[0].axvline(val.pcb_value_base_inr.median(), color=ORANGE, ls="--",
                label=f"median Rs {val.pcb_value_base_inr.median():.0f}")
axes[0].set_xlabel("PCB contained-metal value, base case (Rs/laptop)")
axes[0].set_ylabel("Laptops"); axes[0].legend(frameon=False)
cats = (val.groupby("device_category").pcb_value_base_inr.median()
        .sort_values().index.tolist())
data = [val.loc[val.device_category == c, "pcb_value_base_inr"]
        for c in cats]
axes[1].boxplot(data, tick_labels=[c.replace(" ", "\n") for c in cats],
                patch_artist=True,
                boxprops=dict(facecolor="#ccfbf1"),
                medianprops=dict(color=ORANGE))
rng = np.random.default_rng(42)
for i, d in enumerate(data, 1):
    axes[1].scatter(rng.normal(i, 0.05, len(d)), d, s=3,
                    color=TEAL, alpha=0.25)
axes[1].set_ylabel("PCB value, base case (Rs/laptop)")
fig.suptitle("Estimated PCB contained-metal value, 992 India laptops (2025)\n"
             "estimated gross contained value (included PCB metals): Pd excluded, 100% recovery, modelled "
             "board mass - not recycler payout", fontsize=11)
for ax in axes:
    ax.spines[["top", "right"]].set_visible(False)
save(fig, "fig2_value_distribution.png")

# 3) Metal contribution per kg PCB (same formula as Module 4)
prices = pd.read_csv(ROOT / "data/raw/metal_prices_worldbank_monthly.csv")
latest = prices.iloc[-1]
fx = pd.read_csv(ROOT / "data/raw/usd_inr_fred_daily.csv", header=None,
                 names=["date", "inr_per_usd"])
inr = float(fx.inr_per_usd.iloc[-1]); TROY = 31.1035
usd_kg = {"Cu": latest["Copper ($/mt)"] / 1000,
          "Sn": latest["Tin ($/mt)"] / 1000,
          "Ni": latest["Nickel ($/mt)"] / 1000,
          "Zn": latest["Zinc ($/mt)"] / 1000,
          "Pb": latest["Lead ($/mt)"] / 1000,
          "Au": latest["Gold ($/troy oz)"] / TROY * 1000,
          "Ag": latest["Silver ($/troy oz)"] / TROY * 1000}
frac_avg = {"Cu": 0.215, "Sn": 0.0409, "Ni": 0.0085, "Zn": 0.0134,
            "Pb": 0.0277, "Au": 191e-6, "Ag": 618e-6}
contrib = pd.Series({el: frac_avg[el] * usd_kg[el] * inr
                     for el in frac_avg}).sort_values(ascending=True)
fig, ax = plt.subplots(figsize=(7, 4.0))
colors = [GOLD if el == "Au" else TEAL for el in contrib.index]
ax.barh(contrib.index, contrib.values, color=colors)
total = contrib.sum()
for el, v in contrib.items():
    ax.annotate(f"Rs {v:,.0f} ({100*v/total:.1f}%)", (v + 60, el),
                va="center", fontsize=10)
ax.set_xlim(0, contrib.max() * 1.32)
ax.set_xlabel(f"Contained-metal value per kg PCB (Rs, {latest['month']} "
              f"prices, average composition)")
ax.set_title("Gold dominates PCB material value despite ppm content\n"
             "Pd excluded (no dated price series); 100% recovery assumed")
ax.spines[["top", "right"]].set_visible(False)
save(fig, "fig3_metal_contribution.png")
print("contribution Rs/kg PCB:\n", contrib.round(0).to_dict(),
      "total", round(total))

# 4) Sensitivity tornado (Module 4 one-at-a-time)
sens = pd.read_csv(ROOT / "results/tables/module4_sensitivity.csv")
pairs = [("board mass (0.6x / 1.6x)", -40.0, 60.0),
         ("composition (low / high)", -35.8, 30.0),
         ("gold price (-20% / +20%)", -16.0, 16.0),
         ("no GPU factor", -13.7, 0.0),
         ("+ battery partial value", 0.0, 19.8),
         ("no category factor", -1.3, 0.0)]
pairs.sort(key=lambda p: p[2] - p[1])
fig, ax = plt.subplots(figsize=(7, 4.0))
for i, (label, lo, hi) in enumerate(pairs):
    ax.barh(i, lo, color=ORANGE, alpha=0.85)
    ax.barh(i, hi, color=TEAL, alpha=0.85)
    ax.annotate(f"{lo:+.0f}%", (lo - 1, i), ha="right", va="center",
                fontsize=10)
    if hi:
        ax.annotate(f"{hi:+.0f}%", (hi + 1, i), va="center", fontsize=10)
ax.set_yticks(range(len(pairs)), [p[0] for p in pairs])
ax.axvline(0, color="black", lw=0.8)
ax.set_xlabel("Change in mean estimated value (%)")
ax.set_title("One-at-a-time sensitivity of mean PCB value estimate\n"
             "board-mass and composition assumptions dominate")
ax.spines[["top", "right"]].set_visible(False)
save(fig, "fig4_sensitivity_tornado.png")

# 5) ML surrogate results (MAE by model, log scale)
ml = pd.read_csv(ROOT / "results/tables/module5_ml_results.csv")
ml = ml[ml.model != "DirectFormulaOracle"]
fig, ax = plt.subplots(figsize=(7, 4.0))
bars = ax.bar(ml.model, ml.MAE_INR,
              color=[GREY, "#38bdf8", TEAL, ORANGE])
ax.set_yscale("log")
for b, v in zip(bars, ml.MAE_INR):
    ax.annotate(f"Rs {v}", (b.get_x() + b.get_width()/2, v * 1.25),
                ha="center", fontsize=10)
ax.set_ylabel("MAE vs formula target (Rs, log scale)")
ax.set_title("ML surrogate approximation of the Module-4 value formula\n"
             "NOT real scrap-value accuracy - target is the formula itself "
             "(oracle MAE = 0)")
ax.spines[["top", "right"]].set_visible(False)
save(fig, "fig5_ml_surrogate_mae.png")

# 6) Recycling route scores heatmap
routes = pd.read_csv(ROOT / "results/tables/module6_route_scores.csv")
piv = routes.pivot(index="component", columns="route",
                   values="weighted_score")
order_r = ["reuse_refurbish", "mechanical", "hydrometallurgy",
           "pyrometallurgy"]
order_c = ["whole_laptop", "storage_ram", "display", "battery", "pcb"]
piv = piv.loc[order_c, order_r]
fig, ax = plt.subplots(figsize=(7, 4.2))
im = ax.imshow(piv.values, cmap="YlGn", vmin=0.25, vmax=0.95)
ax.set_xticks(range(len(order_r)),
              ["reuse/\nrefurbish", "mechanical", "hydro-\nmetallurgy",
               "pyro-\nmetallurgy"])
ax.set_yticks(range(len(order_c)),
              [c.replace("_", " ") for c in order_c])
for i in range(piv.shape[0]):
    for j in range(piv.shape[1]):
        ax.annotate(f"{piv.values[i, j]:.2f}", (j, i), ha="center",
                    va="center", fontsize=9,
                    color="black" if piv.values[i, j] < 0.75 else "white")
ax.set_title("Multi-criteria recycling route scores (0-1, higher better)\n"
             "weights: recovery .35, GHG .25, cost .20, hazard .20 - "
             "decision aid, labelled assumptions")
fig.colorbar(im, ax=ax, shrink=0.85, label="weighted score")
save(fig, "fig6_recycling_route_scores.png")

print("done:", sorted(p.name for p in FIG.glob("*.png")),
      sorted(p.name for p in FIG.glob("*.pdf")))

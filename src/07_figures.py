"""Module 7: paper figures (vector PDFs + 300 dpi PNGs in results/figures/).

All figures plot existing module outputs only; no new modelling.
Caveats are printed on the figures themselves so they cannot be
lifted into the paper without their honesty labels:
- value = estimated gross contained value of included PCB metals (Pd excluded, 100% recovery assumed,
  modelled board mass), NOT recycler payout, not a guaranteed
  upper bound on total laptop value;
- ML = surrogate approximation of the Module-4 formula, NOT real
  scrap-value accuracy;
- recycling scores = multi-criteria decision aid with labelled
  assumptions, NOT measured plant performance.

Readability: all fonts >= 12 pt at figure size. Two-panel figures
(fig2, fig3) are stacked vertically instead of side by side so each
panel gets the full width; fig3 adds a zoomed second panel (same
data, gold omitted) because gold otherwise makes every other metal
invisible on a linear scale.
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
    "font.family": "DejaVu Sans", "font.size": 12,
    "axes.titlesize": 13, "axes.labelsize": 12,
    "xtick.labelsize": 12, "ytick.labelsize": 12,
    "legend.fontsize": 12, "figure.dpi": 300,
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
fig, ax = plt.subplots(figsize=(7.5, 4.6))
x = np.arange(len(cpcb)); w = 0.38
ax.bar(x - w/2, cpcb.ewaste_generated_mt / 1e6, w,
       label="Generated", color=GREY)
ax.bar(x + w/2, cpcb.ewaste_recycled_mt / 1e6, w,
       label="Recycled", color=TEAL)
for xi, share in zip(x, cpcb.recycled_share_of_generated_pct):
    ax.annotate(f"{share:.0f}%", (xi, 1.68), ha="center", fontsize=12)
ax.set_xticks(x, ["FY" + y for y in cpcb.financial_year])
ax.set_ylabel("E-waste (million tonnes)")
ax.set_title("India e-waste generated vs recycled\n"
             "(CPCB via MoEFCC; labels: recycled as % of generated;\n"
             "EPR reporting regime changed Apr 2023)")
ax.legend(frameon=False, loc="upper right")
ax.set_ylim(0, 2.18)  # headroom so legend clears the % labels
ax.spines[["top", "right"]].set_visible(False)
save(fig, "fig1_cpcb_india_ewaste.png")

# 2) Value distribution histogram + by category box/strip.
# Stacked vertically (was side by side): each panel gets full width,
# so the category labels no longer collide.
val = pd.read_csv(ROOT / "data/processed/laptops_component_value.csv")
fig, axes = plt.subplots(2, 1, figsize=(7.5, 7.2))
axes[0].hist(val.pcb_value_base_inr, bins=30, color=TEAL, alpha=0.85)
axes[0].axvline(val.pcb_value_base_inr.median(), color=ORANGE, ls="--",
                label=f"median Rs {val.pcb_value_base_inr.median():.0f}")
axes[0].set_xlabel("PCB contained-metal value, base case (Rs/laptop)")
axes[0].set_ylabel("Laptops"); axes[0].legend(frameon=False, loc="upper right")
axes[0].set_title("(a) Distribution over all 992 laptops", loc="left")
cats = (val.groupby("device_category").pcb_value_base_inr.median()
        .sort_values().index.tolist())
data = [val.loc[val.device_category == c, "pcb_value_base_inr"]
        for c in cats]
axes[1].boxplot(data, patch_artist=True,
                boxprops=dict(facecolor="#ccfbf1"),
                medianprops=dict(color=ORANGE))
axes[1].set_xticks(range(1, len(cats) + 1),
                   [c.replace(" & ", " &\n") for c in cats])
rng = np.random.default_rng(42)
for i, d in enumerate(data, 1):
    axes[1].scatter(rng.normal(i, 0.05, len(d)), d, s=3,
                    color=TEAL, alpha=0.25)
axes[1].set_ylabel("PCB value, base case\n(Rs/laptop)")
axes[1].set_title("(b) By device category (ordered by median)", loc="left")
fig.suptitle("Estimated PCB contained-metal value,\n"
             "992 India laptops (2025)\n"
             "estimated gross contained value (included PCB metals):\n"
             "Pd excluded, 100% recovery, modelled board mass -\n"
             "not recycler payout", fontsize=13)
for ax in axes:
    ax.spines[["top", "right"]].set_visible(False)
fig.tight_layout()
save(fig, "fig2_value_distribution.png")

# 3) Metal contribution per kg PCB (same formula as Module 4).
# Two stacked panels: (a) all included metals, (b) zoom with gold
# omitted so the other metals are visible. Same data in both panels;
# both axes linear (no log/broken axis).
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
                     for el in frac_avg}).sort_values(ascending=False)
total = contrib.sum()
NAMES = {"Au": "Gold (Au)", "Cu": "Copper (Cu)", "Sn": "Tin (Sn)",
         "Ag": "Silver (Ag)", "Ni": "Nickel (Ni)", "Pb": "Lead (Pb)",
         "Zn": "Zinc (Zn)"}
fig, axes = plt.subplots(2, 1, figsize=(7.5, 7.0))
for ax, series, heading in (
        (axes[0], contrib, "(a) All included metals"),
        (axes[1], contrib.drop("Au"),
         "(b) Zoom: same data without gold (expanded x-axis)")):
    colors = [GOLD if el == "Au" else TEAL for el in series.index]
    # reverse so the largest bar is at the top
    ax.barh([NAMES[el] for el in series.index][::-1],
            series.values[::-1], color=colors[::-1])
    for el, v in series.items():
        ax.annotate(f"Rs {v:,.0f} ({100*v/total:.1f}%)",
                    (v + 0.02 * series.max(), NAMES[el]),
                    va="center", fontsize=12)
    ax.set_xlim(0, series.max() * 1.42)
    ax.set_title(heading, loc="left")
    ax.set_xlabel(f"Contained-metal value per kg PCB (Rs, "
                  f"{latest['month']} prices,\naverage composition)")
    ax.spines[["top", "right"]].set_visible(False)
fig.suptitle("Gold dominates PCB material value despite ppm content\n"
             "Pd excluded (no dated price series); "
             "100% recovery assumed", fontsize=13)
fig.tight_layout()
save(fig, "fig3_metal_contribution.png")
print("contribution Rs/kg PCB:\n", contrib.round(0).to_dict(),
      "total", round(total))

# 4) Sensitivity tornado (Module 4 one-at-a-time)
sens = pd.read_csv(ROOT / "results/tables/module4_sensitivity.csv")
pairs = [("board mass\n(0.6x / 1.6x)", -40.0, 60.0),
         ("composition\n(low / high)", -35.8, 30.0),
         ("gold price\n(-20% / +20%)", -16.0, 16.0),
         ("no GPU factor", -13.7, 0.0),
         ("+ battery\npartial value", 0.0, 19.8),
         ("no category\nfactor", -1.3, 0.0)]
pairs.sort(key=lambda p: p[2] - p[1])
fig, ax = plt.subplots(figsize=(7.8, 4.9))
for i, (label, lo, hi) in enumerate(pairs):
    ax.barh(i, lo, color=ORANGE, alpha=0.85)
    ax.barh(i, hi, color=TEAL, alpha=0.85)
    # annotations offset clear of the bar ends; x-limits below leave
    # room inside the axes so they never touch the y tick labels.
    # A zero side gets no label (previously printed a stray "+0%").
    if lo:
        ax.annotate(f"{lo:+.0f}%", (lo - 1.5, i), ha="right",
                    va="center", fontsize=12)
    if hi:
        ax.annotate(f"{hi:+.0f}%", (hi + 1.5, i), va="center",
                    fontsize=12)
ax.set_yticks(range(len(pairs)), [p[0] for p in pairs])
ax.set_xlim(-56, 74)
ax.axvline(0, color="black", lw=0.8)
ax.set_xlabel("Change in mean estimated value (%)")
ax.set_title("One-at-a-time sensitivity of mean PCB value estimate\n"
             "board-mass and composition assumptions dominate")
ax.spines[["top", "right"]].set_visible(False)
save(fig, "fig4_sensitivity_tornado.png")

# 5) ML surrogate results (MAE by model, log scale)
ml = pd.read_csv(ROOT / "results/tables/module5_ml_results.csv")
ml = ml[ml.model != "DirectFormulaOracle"]
MODEL_LABELS = {"MeanBaseline": "Mean\nBaseline",
                "LinearRegression": "Linear\nRegression",
                "RandomForest": "Random\nForest",
                "GradientBoosting": "Gradient\nBoosting"}
fig, ax = plt.subplots(figsize=(7.8, 4.9))
bars = ax.bar([MODEL_LABELS.get(m, m) for m in ml.model], ml.MAE_INR,
              color=[GREY, "#38bdf8", TEAL, ORANGE])
ax.set_yscale("log")
ax.set_ylim(0.18, 320)  # headroom so the tallest label clears the title
for b, v in zip(bars, ml.MAE_INR):
    ax.annotate(f"Rs {v}", (b.get_x() + b.get_width()/2, v * 1.3),
                ha="center", fontsize=12)
ax.set_ylabel("MAE vs formula target (Rs, log scale)")
ax.set_title("ML surrogate approximation of the\n"
             "Module-4 value formula\n"
             "NOT real scrap-value accuracy - target is the\n"
             "formula itself (oracle MAE = 0)")
ax.spines[["top", "right"]].set_visible(False)
save(fig, "fig5_ml_surrogate_mae.png")

# 6) Recycling route scores heatmap. aspect="auto" lets the cells
# fill the wider figure instead of being squeezed into a square,
# which is what crowded the route labels before.
routes = pd.read_csv(ROOT / "results/tables/module6_route_scores.csv")
piv = routes.pivot(index="component", columns="route",
                   values="weighted_score")
order_r = ["reuse_refurbish", "mechanical", "hydrometallurgy",
           "pyrometallurgy"]
order_c = ["whole_laptop", "storage_ram", "display", "battery", "pcb"]
piv = piv.loc[order_c, order_r]
fig, ax = plt.subplots(figsize=(8.2, 5.4))
# pcolormesh (not imshow) so the cells stay vector in the PDF
im = ax.pcolormesh(np.arange(len(order_r) + 1) - 0.5,
                   np.arange(len(order_c) + 1) - 0.5,
                   piv.values, cmap="YlGn", vmin=0.25, vmax=0.95,
                   edgecolors="white", linewidth=2)
ax.invert_yaxis()
ax.set_xticks(range(len(order_r)),
              ["Reuse /\nrefurbish", "Mechanical", "Hydro-\nmetallurgy",
               "Pyro-\nmetallurgy"])
ax.set_yticks(range(len(order_c)),
              ["Whole laptop", "Storage / RAM", "Display", "Battery",
               "PCB"])
for i in range(piv.shape[0]):
    for j in range(piv.shape[1]):
        ax.annotate(f"{piv.values[i, j]:.2f}", (j, i), ha="center",
                    va="center", fontsize=13,
                    color="black" if piv.values[i, j] < 0.75 else "white")
ax.set_title("Multi-criteria recycling route scores\n"
             "(0-1, higher better)\n"
             "weights: recovery .35, GHG .25, cost .20, hazard .20 -\n"
             "decision aid, labelled assumptions")
cbar = fig.colorbar(im, ax=ax, shrink=0.9, label="weighted score")
cbar.ax.tick_params(labelsize=12)
save(fig, "fig6_recycling_route_scores.png")

print("done:", sorted(p.name for p in FIG.glob("*.png")),
      sorted(p.name for p in FIG.glob("*.pdf")))

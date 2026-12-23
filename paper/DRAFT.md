# Transparent Estimation of Contained-Metal Value and Multi-Criteria Recycling Recommendation for End-of-Life Laptops in India

> **WORKING DRAFT — NOT FOR SUBMISSION.**
> The author must rewrite this draft in their own words, verify every
> reference and every number against the source files in this repository
> before submission, and disclose AI assistance in accordance with the
> target venue's rules. Sections marked `[AUTHOR: ...]` require the
> author's own contribution, interpretation, or verification and must
> not be submitted as-is. References flagged `[VERIFY]` were taken from
> project notes and have not been independently checked against the
> original publication.

[AUTHOR: Full name], [AUTHOR: Co-author / guide name, if any]

[AUTHOR: Department, Institution, City, Country; email]

---

## Abstract

India generated an estimated 1.40 million metric tonnes of e-waste in
FY2024–25, of which 1.16 million tonnes were reported as recycled
under the extended producer responsibility (EPR) framework [2]. For
individual end-of-life devices, however, no public dataset of actual
recycler payout values exists, which makes claims of accurate
machine-learned scrap valuation difficult to defend. This paper
presents a transparent, reproducible framework for estimating the
*contained-metal value* of laptop printed circuit boards (PCBs) in the
Indian context, together with a multi-criteria recommendation of
recycling routes. The estimate combines literature composition ranges
for waste PCBs [1], dated World Bank metal prices (November 2026), and
a board-mass model anchored to published manufacturer teardown data,
with low/base/high uncertainty intervals and sensitivity analysis
throughout. Applied to 992 laptops listed for sale in India in 2025,
the median base-case contained-metal value is approximately ₹327 per
laptop (mean ₹369, range ₹132–₹754). This is a gross upper bound at
100% recovery, excludes palladium, and is not a recycler payout.
Gold contributes about 80% of the contained value despite being
present only at parts-per-million levels. Board-mass and composition
assumptions dominate the uncertainty. A machine-learning surrogate is
evaluated strictly as an approximation of the transparent formula
(Gradient Boosting mean absolute error ₹0.3 against the formula,
versus ₹97.7 for a mean baseline), not as evidence of real-world
valuation accuracy. Under explicitly stated criteria weights,
reuse/refurbishment ranks first for the whole laptop and every
component examined, with hydrometallurgy as the final route for PCBs
and batteries that cannot be reused; this ranking is stable across
most weight variations tested. [AUTHOR: Add one sentence, in your own
words, on what you personally take to be the main contribution.]

**Keywords:** e-waste; contained-metal value; printed circuit boards;
uncertainty analysis; machine-learning surrogate; multi-criteria
decision analysis; recycling recommendation; India; EPR

---

## I. Introduction

Electronic waste is one of the fastest-growing waste streams in the
world. The Global E-waste Monitor 2024 estimates that 62 billion
kilograms of e-waste were generated globally in 2022, of which only
22.3% was documented as formally collected and recycled [3]
`[VERIFY]`. The remainder is landfilled, informally processed, or
unaccounted for, representing both an environmental hazard and a loss
of recoverable metals, including copper, gold, silver, and palladium.

India is a major and growing contributor to this stream. Data
reported by the Ministry of Environment, Forest and Climate Change
(MoEFCC) from the Central Pollution Control Board (CPCB) put Indian
e-waste generation at 1,346,496 metric tonnes (MT) in FY2020–21,
rising to 1,397,956 MT in FY2024–25, with reported recycling rising
from 354,541 MT (26.3% of the generation estimate) to 1,159,228 MT
(82.9%) over the same period [2] (Table I, Fig. 1). These figures must
be read with care: generation is estimated from producer sales data
reported on the EPR portal multiplied by average product life across
106 notified equipment categories under the E-Waste (Management)
Rules, 2022, and the sharp change after FY2022–23 partly reflects the
new EPR-portal reporting regime that began on 1 April 2023 rather
than physical change alone. Recycled tonnage in a given year is also
not simply a share of that year's generation physically recycled,
because EPR targets lag the sales years on which they are based.

Against this background, a practical question arises for recyclers,
refurbishers, institutions disposing of equipment, and policymakers:
what is an individual end-of-life laptop actually worth as a source of
recoverable materials, and which recycling route should it follow?
Published valuation approaches frequently answer this question with
machine-learning models trained on targets that were themselves
constructed from the input features by a hand-written formula. In
such a design, a high coefficient of determination demonstrates only
that the model has reverse-engineered its authors' formula; it says
nothing about real scrap markets. The problem is compounded by the
absence of any public ground-truth dataset of recycler payouts for
end-of-life laptops in India, which we searched for and did not find.

This paper takes a deliberately different approach. Rather than
claiming predictive accuracy against unobserved ground truth, we
build an estimation framework in which every coefficient is sourced,
every assumption is labelled, and uncertainty is propagated and
reported as intervals rather than hidden inside a point estimate. Our
contributions are:

1. A transparent, reproducible contained-metal value model for laptop
   PCBs, combining literature composition ranges [1], dated metal
   prices, and a teardown-anchored board-mass model, applied to 992
   laptops listed in India in 2025.
2. A sensitivity analysis identifying which assumptions dominate the
   estimate, so that future data collection can be targeted where it
   matters most.
3. An honest evaluation of machine learning as a *surrogate* for the
   transparent formula, benchmarked against the formula itself as an
   oracle, with grouped train/test splitting to avoid near-duplicate
   leakage.
4. A multi-criteria recycling-route recommendation with explicit
   weights and a weight-stability analysis, rather than a fixed
   lookup table presented as optimisation.

[AUTHOR: State, in your own words, why this problem matters to you
and what motivated the rebuild of the earlier implementation. Do not
claim accuracy against real recycler payouts anywhere in the paper.]

---

## II. Related Work

### A. Composition and contained value of waste PCBs

Waste printed circuit boards (WPCBs) consist of roughly 30–40%
metals, about 30% organic resin, and about 30% refractory oxides,
mainly glass fibre, with composition varying by design, age, and
application [1]. Cui and Anderson [1] tabulate WPCB composition
across six studies: copper ranges from 13.8 to 30.6 wt% (average
21.5 wt%), tin 0.69–7.36 wt%, nickel up to 1.65 wt%, zinc up to
2.6 wt%, lead 0.39–6.70 wt%, gold 130–238 ppm (average 191 ppm),
silver 450–704 ppm (average 618 ppm), and palladium 27–220 ppm
(average 124 ppm, from only two studies). At December 2017 prices and
average composition, they valued one tonne of WPCBs at US$15,231, of
which gold contributed US$7,927 and palladium US$4,030 [1]. The width
of these ranges is itself an important finding: any single-point
composition assumption understates uncertainty. Laptop-specific
characterisation reported by Priya and Hait [7] `[VERIFY]` falls
inside the Cui and Anderson ranges (copper 20.6–22.6 wt%, gold
194–223 ppm, silver about 633–636 ppm), which supports using the
broader ranges as priors. Priya and Hait also cite printed circuit
boards as constituting 3–6% of total electrical and electronic
equipment weight [7] `[VERIFY]`, a figure we use as a cross-check on
board mass. Oguchi et al. [9] `[VERIFY]` report whole-device material
composition for 130 end-of-life laptops, and Chan et al. [8]
`[VERIFY]` provide a disassembly bill-of-materials database covering
95 products; both are methodological references for future teardown
validation rather than direct inputs here.

### B. Recovery processes

Three families of processes are commonly compared for WPCB metal
recovery. A 2025 review in *RSC Sustainability* [4] `[VERIFY]` reports
recovery of 85–98% for pyrometallurgy and 80–95% for hydrometallurgy
(precious metals), with pyrometallurgy carrying high cost and high
emissions (including dioxins, furans, and slag) and hydrometallurgy
moderate cost, lower emissions, but hazardous wastewater. A 2024
life-cycle study of hydrometallurgical leaching [5] `[VERIFY]`
reports copper recovery of 93–99% depending on leaching route, with
global-warming potential of 11,395–12,459 kg CO₂e per tonne of WPCB.
Importantly, a 2024 life-cycle assessment of copper and gold recovery
from WPCBs [6] `[VERIFY]` finds that the environmental ordering of
pyrometallurgy and hydrometallurgy can reverse with the electricity
mix: pyrometallurgy can perform better under fossil electricity,
while hydrometallurgy or hybrid routes win on global-warming
potential with carbon-free electricity. Any recommendation that
asserts a universally "optimal" route without stating such
conditions is therefore overclaiming, and our scoring in Section IV-D
is presented as a decision aid under stated weights, not as
optimisation.

### C. Reuse versus recycling

The waste hierarchy places reuse above material recovery, and the
literature supports this ordering for laptops. A Fraunhofer
UMSICHT/Interzero study reported in 2025 [13] `[VERIFY]` found
refurbished/reused laptops to have roughly 31% lower greenhouse-gas
emissions than new devices. André et al. [11] `[VERIFY]` report
second-hand laptops having 39–50% lower environmental impact per year
of use. Williams and Sasaki [12] `[VERIFY]` estimated that reselling
or upgrading a computer saves roughly an order of magnitude more
life-cycle energy than recycling it. These results motivate treating
reuse/refurbishment as a candidate route in its own right, gated on
functional and battery-safety testing, rather than assuming material
recovery from the outset.

### D. Machine learning for e-waste valuation

Machine learning has been applied to e-waste classification and to
value estimation from imaging or component detection. Such approaches
depend on ground truth obtained from teardown, imaging, or realised
prices. Where that ground truth is absent — as it is for Indian
laptop recycler payouts — training a model on a formula-derived
target and reporting its fit as valuation accuracy is circular. Our
use of machine learning is therefore restricted to a surrogate role
(Section IV-C), and we report the direct formula as an oracle
baseline so that the circularity is visible rather than concealed.

[AUTHOR: Add 2–4 related-work references you have personally read,
with one sentence each on how they differ from this work. Verify
every reference in this section against the original before
submission; several are currently flagged `[VERIFY]`.]

---

## III. Data

### A. Indian e-waste generation and recycling

Table I reproduces the CPCB series obtained from MoEFCC answers in
Parliament [2]. The provisional FY2025–26 figure is excluded from
analysis because it is dynamic and changes with EPR-portal
registrations.

**TABLE I. E-waste generated and recycled in India (CPCB via MoEFCC [2])**

| Financial year | Generated (MT) | Recycled (MT) | Recycled share of generation estimate (%) |
|---|---:|---:|---:|
| 2020–21 | 1,346,496 | 354,541 | 26.3 |
| 2021–22 | 1,601,155 | 527,132 | 32.9 |
| 2022–23 | 1,609,117 | 539,256 | 33.5 |
| 2023–24 | 1,254,287 | 778,205 | 62.0 |
| 2024–25 | 1,397,956 | 1,159,228 | 82.9 |

The method caveats stated in Section I apply: generation is an
EPR-model estimate, and the post-FY2022–23 change partly reflects the
reporting regime.

### B. Laptop specifications

The device dataset comprises 992 laptops listed for sale in India as
of December 2025, scraped from Smartprix and released under a CC0
licence [16] `[VERIFY licence and attribution requirements]`. It
contains 27 columns covering brand, model, category, price in INR,
rating, CPU brand/family/series/model and core counts, RAM, storage,
display size and resolution, GPU, operating system, and warranty.
Median listed price is ₹67,990. Category counts are General (390),
Gaming (258), Thin & Light (207), Business (78), and Convertible
(59). CPU brands are preserved as recorded — Intel (701), AMD (230),
Qualcomm (39), and Apple (22) — rather than being forced into a
single vendor's tier scheme. RAM type, recovered by matching against
the raw listings, retains the distinction between socketed and
soldered memory (DDR5: 281; DDR4: 271; LPDDR5X: 168; LPDDR5: 81;
LPDDR4X: 23; unknown: 159, i.e. 16.0% missing and flagged as such).
Storage is SSD in 925 listings and eMMC in 13 (54 unknown); GPU is
dedicated in 292, integrated in 692, and unknown in 8.

Two limitations of this dataset shape the whole study. First, these
are retail listings of *new* laptops, not end-of-life units: there is
no condition, age-at-disposal, or battery-health information. Second,
the dataset contains no weight, battery capacity (Wh), or casing
material. In the earlier implementation these quantities were
fabricated by formula and presented as data; here they are either
modelled transparently with cited anchors (board mass, Section IV-A)
or excluded.

### C. Metal prices and exchange rate

Metal prices are taken from the World Bank Commodity Price Data
(Pink Sheet), December 2026 update [14], a monthly series from
January 1960 to November 2026 (803 rows) under CC BY 4.0. We use the
latest month, November 2026: copper US$13,109 per metric tonne,
aluminium US$3,093/t, tin US$44,151/t, nickel US$15,646/t, zinc
US$3,735/t, lead US$1,837/t, gold US$3,821 per troy ounce, silver
US$47.4/oz, and platinum US$1,421/oz. Conversion uses
1 troy ounce = 31.1035 g and the FRED DEXINUS exchange rate [15] of
₹92.31 per US dollar (18 December 2026). Palladium is not included in
the Pink Sheet, and no freely accessible palladium price series was
obtained; palladium is therefore **excluded** from the value model,
which understates contained value, since palladium was the second
largest contributor in the 2017 valuation of Cui and Anderson [1].
[AUTHOR: If you obtain a dated, citable palladium price, add it here
and recompute; do not insert an unsourced price.]

### D. Composition coefficients

Table II summarises the composition ranges of Cui and Anderson [1]
used in the value model. Ranges, not point values, are propagated:
the low case uses the minimum fraction reported across studies, the
base case the paper's average, and the high case the maximum.

**TABLE II. WPCB composition ranges (Cui & Anderson [1], six studies)**

| Element | Unit | Range | Average (base) |
|---|---|---|---|
| Cu | wt% | 13.8–30.6 | 21.5 |
| Sn | wt% | 0.69–7.36 | 4.09 |
| Ni | wt% | 0.0024–1.65 | 0.85 |
| Zn | wt% | 0.04–2.6 | 1.34 |
| Pb | wt% | 0.39–6.70 | 2.77 |
| Au | ppm | 130–238 | 191 |
| Ag | ppm | 450–704 | 618 |
| Pd | ppm | 27–220 | 124 (excluded: no price) |

Iron (0.66–15.21 wt%, average 4.53 wt%) is excluded from the value
model because no corresponding price series was included; resin,
bromine, and glass fibre carry no metal value in this model.

---

## IV. Methodology

### A. Board-mass model

Contained value scales linearly with board mass, yet board mass is
not present in the laptop dataset. We therefore model total
circuit-board mass per laptop, anchored to published manufacturer
environmental reports. Apple reports "circuit boards" mass (all
boards in the machine) for several models: 51 g for the 12-inch
MacBook (2015), 79 g for the 13-inch MacBook Pro (2019), 100 g for
the 11-inch MacBook Air (2015), 115 g for the 13-inch MacBook Air,
133 g for the 15-inch MacBook Pro with dedicated GPU (2017), 200 g
for the 15-inch Retina MacBook Pro with dedicated GPU (2013), 216 g
for the 17-inch MacBook Pro (2011), and 250 g for the 15-inch
MacBook Pro (2009) [10] `[VERIFY each report]`. Modern
integrated-graphics boards thus fall near 50–115 g at 11–13 inches,
while dedicated-GPU, larger, or older machines reach roughly
130–250 g. The era effect is large — a 15-inch dedicated-GPU board
set fell from 250 g in 2009 to 133 g in 2017 — and the anchors are
mostly 2013–2019 Apple machines, which we state as a limitation. As
a cross-check, PCBs at 3–6% of device weight [7] `[VERIFY]` imply
54–108 g for a 1.8 kg laptop, consistent with the anchors.

Estimated base board mass for laptop *i* is

```
base_g = (85 + 18 × (display_inch − 13))
         × GPU factor      (dedicated: 1.45, else 1.00)
         × category factor (Thin & Light / Convertible: 0.90,
                            Gaming: 1.10, Business / General: 1.00)
low_g  = 0.60 × base_g
high_g = 1.60 × base_g
```

The 13-inch integrated base of 85 g sits inside the 51–115 g anchor
range; 15-inch integrated gives 121 g and 15-inch dedicated-GPU about
176 g, inside the 133–200 g dedicated-GPU anchor range. The slope of
18 g per inch and the GPU/category factors are judgement assumptions,
not fitted coefficients, because no public dataset of board mass
versus specifications exists. The low/high factors (0.6×/1.6×) span
the anchor spread at fixed size. Eight listings with missing GPU
flag are treated as integrated and flagged. This model differentiates
laptops, but the differentiation reflects our assumptions: any
correlation between estimated value and specifications is built in by
construction, not discovered from data.

### B. Contained-metal value model

For each laptop, contained-metal value is

```
value = Σ_elements  board_mass × element_fraction × dated_price
```

evaluated at low/base/high combinations of board mass and
composition. Recovery is set to 100%, so the result is a **gross
upper bound** on contained value, before recovery losses, grade
discounts, and collection and processing costs. It is not a recycler
payout and must not be reported as one. No random noise is added
anywhere in the pipeline.

Battery value is treated separately. The dataset has no battery
capacity, so a category scenario is used (Thin & Light 60 Wh,
Convertible 55 Wh, Business 55 Wh, General 50 Wh, Gaming 85 Wh;
4.8 g/Wh). Using Argonne BatPaC material intensities for NMC622
chemistry [17] `[VERIFY]` (nickel 0.52 kg/kWh, copper foil
0.32 kg/kWh, aluminium foil 0.14 kg/kWh), a partial battery value
covering nickel, copper, and aluminium only is computed and reported
as a separate column. It is excluded from the headline total because
per-model cathode chemistry is unknown and cobalt/lithium prices are
not in our price extract; including it would pretend to knowledge we
do not have. Display and casing values are likewise excluded for
lack of sourced composition; display size serves only as a
board-mass proxy.

### C. Machine-learning surrogate

We train machine-learning models to approximate the base-case value
formula from laptop specifications. The purpose is narrow: a fast
surrogate for what-if evaluation and a check of which assumption
inputs drive the estimate. High surrogate accuracy does **not**
validate the value model against real scrap prices, because the
target is the formula itself.

Features are the specification fields of Section III-B. To avoid
near-duplicate leakage — the same model family appearing in both
train and test partitions — we use a grouped split by brand and
model family (373 groups; 788 training and 204 test rows, with zero
group overlap), and all preprocessing is fit on the training
partition only inside a pipeline. Models compared are a mean
baseline, Linear Regression, Random Forest, and Gradient Boosting;
the direct formula is reported as an oracle with zero error by
construction. Metrics are mean absolute error (MAE), root mean square
error (RMSE), and R² against the formula output. Permutation
importance is used to identify the dominant inputs.
[AUTHOR: Record the exact hyperparameters, random seeds, and library
versions you used, and confirm you can rerun `src/05_ml_surrogate.py`
and reproduce Table IV.]

### D. Multi-criteria recycling recommendation

Route recommendation is formulated as multi-criteria scoring, not as
a fixed lookup and not as machine learning. For each component
(whole laptop, PCB, battery, display, storage/RAM) and each route
(reuse/refurbishment, mechanical separation, hydrometallurgy,
pyrometallurgy), we assign scores from 0 to 1 (higher is better) on
four criteria: recovery/value retention, greenhouse-gas benefit, low
cost, and low hazard. Recovery and ordering anchors come from the
literature of Section II-B–C [4][5][6][11][12][13] `[VERIFY]`; for
example, pyrometallurgy and hydrometallurgy recovery ranges of
85–98% and 80–95% respectively [4], and reuse greenhouse-gas
benefits of roughly 31% [13] to 39–50% per year of use [11].
Mechanical-separation scores and per-component adjustments (such as
lithium loss and hazard for battery pyrometallurgy) are labelled
ordinal assumptions, because no per-component plant data were
available; in practice mechanical separation is a pre-treatment step
before hydrometallurgy or pyrometallurgy, not a final precious-metal
route. Cost and hazard scores convert qualitative literature
orderings (high/moderate/low) to numbers and are decision aids, not
measured rupees per kilogram or emission factors.

Base criterion weights are recovery 0.35, greenhouse-gas benefit
0.25, low cost 0.20, and low hazard 0.20 — an explicit judgement.
We therefore sweep each weight over {0.1, 0.2, 0.3, 0.4, 0.5} (with
the remaining weights rescaled in the implementation
`[AUTHOR: verify and describe the exact rescaling in
src/06_recycling_recommendation.py]`) and report how often the top
route changes. Reuse is gated on functional and battery-safety
testing, and storage reuse requires data wiping. Because condition
and age are absent from the dataset, the output is a default
hierarchy by category, not per-unit triage.

---

## V. Results

### A. Contained-metal value per kilogram of PCB

At November 2026 prices, contained-metal value per kilogram of PCB
is ₹1,733 (low composition), ₹2,701 (base), and ₹3,512 (high). The
base figure corresponds to roughly US$29,264 per tonne at
₹92.31/US$, compared with the US$15,231 per tonne reported by Cui and
Anderson at December 2017 prices *including* palladium [1]; the
increase is consistent with gold prices having risen roughly
threefold since 2017, and our figure would be higher still if
palladium were included. Gold dominates: ₹2,166 of the ₹2,701 base
value per kilogram (about 80%), followed by copper (₹260), tin
(₹167), and silver (₹87), with nickel, zinc, and lead contributing
the small remainder (Fig. 3). Despite being present at only about
191 ppm in the base composition, gold therefore determines the
economics of laptop PCB recovery at current prices, and any estimate
that does not state its gold price and date is not comparable with
ours.

### B. Contained-metal value per laptop

Modelled base board mass across the 992 laptops has mean 137 g and
median 121 g (range 49–279 g). Base-case contained-metal value has
mean ₹369, median ₹327, 10th percentile ₹251, 90th percentile ₹600,
and range ₹132–₹754 (Fig. 2). The low case (low mass × low
composition) has mean ₹142 and median ₹127; the high case has mean
₹767 and median ₹681. The median base value is about 0.54% of the
median listed retail price — a reminder that contained PCB metal
value is a small fraction of device price, and that most of a used
laptop's worth, where it exists, lies in reuse rather than material
recovery.

By category, median base value is highest for Gaming laptops (₹521,
n = 258), followed by General (₹327, n = 390), Thin & Light (₹294,
n = 207), Business (₹278, n = 78), and Convertible (₹251, n = 59),
reflecting larger displays and dedicated GPUs in the mass model.
Median value for dedicated-GPU laptops (₹521) exceeds that for
integrated-GPU laptops (₹294) for the same reason. These differences
are consequences of the assumption model of Section IV-A and should
be read as such. The separate partial battery value (nickel, copper,
aluminium only) has mean ₹73 and median ₹65; adding it to the
headline total would raise the mean by 19.8%, but we do not do so,
for the reasons given in Section IV-B.

### C. Sensitivity analysis

Table III and Fig. 4 summarise one-factor sensitivity of the mean
base value (₹369). Board mass dominates: scaling mass by 0.6×/1.6×
changes mean value by −40.0%/+60.0% (₹221/₹590). Composition range is
second: low/high composition changes mean value by −35.8%/+30.0%
(₹237/₹479). A ±20% change in the gold price changes value by
∓/±16.0% (₹310/₹428), consistent with gold's roughly 80% share.
Removing the dedicated-GPU mass factor reduces mean value by 13.7%
(₹318), while removing the category factor changes it by only −1.3%
(₹364). The practical implication is that the two quantities we
cannot observe in the dataset — actual board mass and actual board
composition — matter far more than any modelling refinement. Future
data collection should therefore prioritise weighing real boards and
obtaining recycler quotes over more elaborate algorithms.
[AUTHOR: Add your own interpretation of which sensitivity result
surprised you most, and why.]

**TABLE III. Sensitivity of mean base-case value (₹369)**

| Factor varied | Mean value (₹) | Change (%) |
|---|---:|---:|
| Board mass 0.6× | 221 | −40.0 |
| Board mass 1.6× | 590 | +60.0 |
| Composition low | 237 | −35.8 |
| Composition high | 479 | +30.0 |
| Gold price −20% | 310 | −16.0 |
| Gold price +20% | 428 | +16.0 |
| No GPU mass factor | 318 | −13.7 |
| No category factor | 364 | −1.3 |
| Including partial battery value | 442 | +19.8 |

### D. Machine-learning surrogate

Table IV reports surrogate fidelity on the grouped test partition.
The mean baseline achieves MAE ₹97.7 (RMSE ₹115.6, R² −0.0648).
Linear Regression achieves MAE ₹5.6 (RMSE ₹8.1, R² 0.9948), Random
Forest MAE ₹0.6 (RMSE ₹3.0, R² 0.9993), and Gradient Boosting
MAE ₹0.3 (RMSE ₹0.6, R² approximately 1.0000), against the direct
formula oracle at MAE ₹0 by construction (Fig. 5). Permutation
importance is dominated by GPU type, display size, and device
category — precisely the inputs of the board-mass assumption model.
This confirms that the surrogate has learned the assumption function,
including its circularity; it provides no evidence about real
recycler payouts. Its legitimate uses are fast what-if evaluation
when prices or coefficients change, and readiness to retrain if
genuine teardown or buy-back ground truth is collected. Reporting
these R² values as scrap-valuation accuracy would repeat the central
flaw of formula-target studies, and we explicitly do not do so.

**TABLE IV. ML surrogate fidelity vs. the transparent formula (grouped test split)**

| Model | MAE (₹) | RMSE (₹) | R² |
|---|---:|---:|---:|
| Mean baseline | 97.7 | 115.6 | −0.0648 |
| Linear Regression | 5.6 | 8.1 | 0.9948 |
| Random Forest | 0.6 | 3.0 | 0.9993 |
| Gradient Boosting | 0.3 | 0.6 | ≈1.0000 |
| Direct formula (oracle) | 0.0 | 0.0 | 1.0000 |

### E. Recycling-route recommendation

Under the base weights (recovery 0.35, GHG benefit 0.25, low cost
0.20, low hazard 0.20), reuse/refurbishment ranks first for every
component: whole laptop (weighted score 0.887), storage/RAM (0.867),
display (0.820), battery (0.697), and PCB (0.690) (Fig. 6). For PCBs
that cannot be reused, mechanical separation (0.630) and
hydrometallurgy (0.620) score closely, with mechanical separation
understood as pre-treatment and hydrometallurgy as the final
precious-metal recovery route; pyrometallurgy scores lowest (0.527)
under these weights because of its cost, emissions, and hazard
scores despite high recovery. For batteries that cannot be reused,
hydrometallurgy (0.600) is the recommended final route.

Across the weight sweep, reuse/refurbishment remains the top route
for the whole laptop, battery, display, and storage/RAM in every
scenario tested. For PCBs, reuse remains top in most scenarios but
flips to hydrometallurgy when the recovery weight is raised to 0.5,
and to mechanical separation when the cost weight is raised to 0.4
or 0.5. We therefore claim a stable *hierarchy* — reuse first,
hydrometallurgy as final route for PCBs and batteries, mechanical
separation as pre-treatment — under the stated weights, and not a
uniquely optimal route independent of values and local conditions.
Table V summarises the recommendation by laptop category; it is the
same hierarchy for all categories, because condition data that would
differentiate individual units are absent.

**TABLE V. Category recommendations (all categories: reuse first)**

| Category | n | Median PCB value (₹) | Median price (₹) | First route | PCB final route if not reused |
|---|---:|---:|---:|---|---|
| Business | 78 | 278 | 63,495 | Reuse/refurbish | Hydrometallurgy |
| Convertible | 59 | 251 | 107,900 | Reuse/refurbish | Hydrometallurgy |
| Gaming | 258 | 521 | 90,095 | Reuse/refurbish | Hydrometallurgy |
| General | 390 | 327 | 51,945 | Reuse/refurbish | Hydrometallurgy |
| Thin & Light | 207 | 294 | 59,990 | Reuse/refurbish | Hydrometallurgy |

Mechanical separation is recommended as PCB pre-treatment in all
categories, and hydrometallurgy as the battery route if the battery
cannot be reused, subject to safety testing.

---

## VI. Discussion

The headline estimate — a median of roughly ₹327 of contained PCB
metal per laptop, as a gross upper bound — is far below both retail
prices (median ₹67,990) and the values reported in formula-target
studies. That gap is expected and informative. Contained value
assumes 100% recovery of every priced element; real recovery is
lower and route-dependent [4][5] `[VERIFY]`. Recyclers additionally
apply grade discounts and deduct collection, sorting, dismantling,
and processing costs, and they price boards by grade rather than by
assayed composition. Published sorted-board payout rates cited by Cui
and Anderson ranged from US$0.3 to US$20 per kilogram depending on
board grade in November 2017 [1], and informal Indian PCB scrap
quotes of roughly ₹100–200 per kilogram have been noted in our
project documentation `[AUTHOR: source this figure properly with a
dated, citable quote or remove it]`, against contained value of
about ₹2,701 per kilogram at November 2026 prices. The distance
between contained value and payout is not an error to be hidden; it
is where recovery technology, formalisation, and EPR policy operate,
and quantifying it with real buy-back quotes is the most valuable
next measurement.

The dominance of gold (about 80% of contained value) has two
consequences. First, contained-value estimates are highly sensitive
to the gold price and must always be dated: a ±20% gold-price move
changes our estimate by ±16%. Second, processes and policies that
improve precious-metal recovery, or that divert boards from informal
processing where gold recovery is poor and hazards are high, have
leverage disproportionate to the mass involved. Palladium, excluded
here for lack of a price series, was the second largest value
contributor in 2017 [1]; including it would raise estimates and
should be a priority.

For practice, the results support a reuse-first triage: because
material value is only a few hundred rupees while reuse preserves
both device value and the greenhouse-gas benefits reported in the
literature [11][13] `[VERIFY]`, functional testing and refurbishment
should precede dismantling wherever safety permits, with
hydrometallurgy reserved for boards and batteries that cannot be
reused and mechanical separation used as pre-treatment. For EPR
implementation in India, transparent contained-value estimates of
this kind can inform, but cannot by themselves set, producer
responsibility fees or recycler payments; those require measured
recovery, cost, and payout data.

[AUTHOR: Write the discussion of Indian policy/practice implications
in your own words, citing the E-Waste (Management) Rules, 2022 and
any CPCB guidance you have personally read. Do not extrapolate
India-wide monetary totals from these 992 retail listings.]

What would validate or refute this framework is clear: (i) weighed
boards from 20–30 real end-of-life laptops with recorded
specifications, allowing the mass-model factors to be fitted with
residuals instead of assumed; (ii) dated recycler buy-back quotes by
board grade in the study region; (iii) a citable palladium price
series; and (iv) condition and age data enabling per-unit triage.
Until then, the estimate should be used as an interval-valued
planning figure with stated assumptions, not as a price.

---

## VII. Limitations

This study has substantial limitations, which we state explicitly.

1. **No ground-truth payout data.** No public dataset of actual
   recycler payouts for end-of-life laptops in India was found. The
   reported values are model-based contained-metal estimates at 100%
   recovery — gross upper bounds, not payouts, and not validated
   against realised prices.
2. **Board mass is modelled, not measured.** The mass model is
   anchored to manufacturer environmental reports, mostly Apple
   machines from 2013–2019 [10] `[VERIFY]`, with judgement factors
   for display size, dedicated GPU, and category. Indian-market 2025
   Windows laptops may differ systematically. Sensitivity analysis
   shows this assumption dominates the result.
3. **Composition ranges are generic.** The Cui and Anderson ranges
   [1] aggregate mixed waste-PCB studies, not laptop-specific assays,
   and the palladium range rests on only two studies. Laptop-specific
   values reported elsewhere [7] `[VERIFY]` fall inside these ranges,
   but board-level variation remains large.
4. **Excluded components and elements.** Palladium (no price
   series), iron (no price included), display, and casing are
   excluded; battery value is partial (nickel, copper, aluminium
   only, assumed NMC622 chemistry) and reported separately. Total
   device material value is therefore understated in some respects
   and, through the 100% recovery assumption, overstated in others;
   the net direction for any individual unit is unknown.
5. **Retail listings, not end-of-life units.** The 992 laptops are
   new devices listed for sale in 2025. End-of-life devices will be
   older, with different board designs, and their condition — the
   primary determinant of reuse feasibility — is unobserved.
6. **Machine learning is a surrogate.** The ML models approximate
   our own formula; their metrics measure fidelity to that formula,
   not accuracy against the real world. Correlations between
   estimated value and specifications are built in by construction.
7. **Route scores are decision aids.** Multi-criteria scores convert
   qualitative literature orderings into numbers using judgement
   weights. They are not measured plant costs, emission factors, or
   recovery rates for any specific Indian facility, and the
   environmental ordering of routes can reverse with electricity mix
   [6] `[VERIFY]`. No greenhouse-gas saving is quantified from these
   scores.
8. **National statistics are model estimates.** CPCB generation
   figures derive from EPR-portal sales data and assumed product
   lives, and the series contains a reporting-regime change in
   April 2023 [2]. They are used for context only; no India-wide
   monetary total is extrapolated from the laptop sample.

[AUTHOR: Add any further limitation you are aware of, and confirm
you can explain each limitation above if questioned.]

---

## VIII. Conclusion and Future Work

We have presented a transparent framework for estimating the
contained-metal value of laptop PCBs in India and for recommending
recycling routes under explicit criteria. On 992 laptops listed in
India in 2025, median base-case contained value is approximately
₹327 per laptop (mean ₹369; low/high interval means ₹142/₹767), as a
gross upper bound at November 2026 prices with palladium excluded.
Gold contributes about 80% of contained value. Board-mass and
composition assumptions dominate uncertainty, which identifies where
measurement effort should go. Machine learning serves as a faithful
surrogate for the transparent formula (Gradient Boosting MAE ₹0.3
against the formula) and as nothing more. Under stated weights,
reuse/refurbishment ranks first for the whole laptop and all
components, with hydrometallurgy as the final route for non-reusable
PCBs and batteries and mechanical separation as pre-treatment; the
hierarchy is stable across most weight variations.

Future work, in priority order, is: (1) collect weighed board masses
and specifications for real end-of-life laptops and fit the mass
model with residuals; (2) obtain dated recycler buy-back quotes by
board grade to measure the contained-value-to-payout gap; (3) add a
citable palladium price series and laptop-specific composition data;
(4) incorporate condition and age for per-unit triage; and (5) extend
the framework beyond laptops to other EPR-notified categories.
[AUTHOR: Close in your own words, including what you personally will
do next.]

---

## Acknowledgment

[AUTHOR: Thank your guide, institution, and anyone who provided data
or facilities. Disclose AI assistance here or in the venue's
designated section, per the target venue's rules.]

---

## References

> References marked `[VERIFY]` are taken from project documentation
> and must be checked against the original publication (authors,
> title, venue, year, pages, DOI) before submission. Do not submit
> any reference you have not personally verified.

[1] H. Cui and C. Anderson, "Hydrometallurgical Treatment of Waste
Printed Circuit Boards: Bromine Leaching," *Metals*, vol. 10, no. 4,
art. 462, 2020, doi: 10.3390/met10040462.

[2] Ministry of Environment, Forest and Climate Change, Government of
India, answers in Parliament reporting CPCB e-waste data: Rajya Sabha
Unstarred Question 525, 4 Dec. 2025; Lok Sabha Unstarred Question
2571, 9 Mar. 2026. [AUTHOR: Add stable URLs and access dates.]

[3] International Telecommunication Union and United Nations
Institute for Training and Research, *The Global E-waste Monitor
2024*. `[VERIFY: publisher details, year, and the 62 billion kg /
22.3% figures against the report.]`

[4] [AUTHOR: Full author list and title], *RSC Sustainability*,
vol. 3, pp. 2434–2454, 2025, doi: 10.1039/D5SU00049A. `[VERIFY]`

[5] [AUTHOR: Full author list and title], *Journal of Cleaner
Production*, vol. 435, art. 140458, 2024. `[VERIFY]`

[6] [AUTHOR: Full author list and title], *Waste Management*, 2024,
life-cycle assessment of copper/gold recovery from waste PCBs.
`[VERIFY: volume, pages/article number, DOI.]`

[7] Priya and Hait, 2017, WEEE PCB characterisation (IIT Patna),
citing Das et al. 2009 and Li et al. 2004 for PCB mass fraction of
3–6%. `[VERIFY: full citation for all three works.]`

[8] Chan et al., "Disassembly bill-of-materials database,"
*Scientific Data*, 2020. `[VERIFY: title, volume, article number,
DOI; data DOI 10.6084/m9.figshare.12513695.]`

[9] Oguchi et al., *Waste Management*, vol. 31, pp. 2150–2160, 2011,
material composition of end-of-life laptops. `[VERIFY: title and
authors.]`

[10] Apple Inc., Product Environmental Reports for MacBook models
(2009–2019), circuit-board, battery, and display masses.
[AUTHOR: List each report used, with URL and access date; verify
every mass in Section IV-A.]

[11] André et al., *Waste Management*, vol. 88, 2019, second-hand
laptop environmental impact. `[VERIFY: title, pages, DOI.]`

[12] Williams and Sasaki, IEEE International Symposium on
Electronics and the Environment (ISEE), 2003, resell/upgrade energy
savings. `[VERIFY: title, pages, DOI.]`

[13] Fraunhofer UMSICHT / Interzero, study on reuse greenhouse-gas
savings, reported 2025. `[VERIFY: obtain the primary report, not
only press coverage; confirm the ~31% figure and its basis.]`

[14] World Bank, *Commodity Price Data (Pink Sheet)*, December 2026
update. [AUTHOR: Add URL and access date; attribute under CC BY 4.0.]

[15] Federal Reserve Bank of St. Louis, FRED series DEXINUS
(Indian rupees to one U.S. dollar). [AUTHOR: Add URL and access
date.]

[16] India laptops specifications dataset, 2025 (CC0), 992 listings
scraped from Smartprix. [AUTHOR: Add dataset author, repository URL,
and licence statement exactly as published; verify CC0 terms.]

[17] Argonne National Laboratory, BatPaC battery material
intensities (NMC622). `[VERIFY: cite the BatPaC version/report
directly, not a secondary summary.]`

---

## Appendix: Reproducibility

[AUTHOR: State the repository URL, the exact scripts that produce
each table and figure (`src/02_feature_parsing.py` through
`src/07_figures.py`), software versions, and confirm a clean rerun
reproduces every number in this draft. Figures: Fig. 1 CPCB series;
Fig. 2 value distribution by category; Fig. 3 metal contribution per
kg PCB; Fig. 4 sensitivity tornado; Fig. 5 ML surrogate MAE;
Fig. 6 route-score heatmap — all in `results/figures/`, each carrying
its caveats in-title.]

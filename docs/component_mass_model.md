# Component mass model (Module 4) — sourced ranges + labelled assumptions

Problem: Module 3 used one PCB-mass scenario (0.20/0.35/0.50 kg) for every
laptop, so per-laptop value was constant and ML on specs would be
meaningless. This module differentiates by display size, dedicated GPU
and category. **The differentiation is a transparent assumption model
anchored to published teardowns — it is NOT measured board mass, and any
correlation with specs is built in by construction, not discovered.**
ML trained on this target would learn the assumption function; it only
becomes meaningful if validated against real teardown/recycler data
(see Limitations).

## 1. Sourced anchors

### 1.1 Circuit-board mass (manufacturer environmental reports)
Apple publishes component masses ("Material Use") per model — the best
public anchor found. "Circuit boards" = all boards in the machine.

| Model (year) | Display | Circuit boards | Battery | Display assy | Battery Wh |
|---|---|---|---|---|---|
| MacBook 12" (2015) | 12" | 51 g | 193 g | 152 g | 39.7 |
| MacBook Pro 13" (2019) | 13" | 79 g | 227 g | 186 g | — |
| MacBook Air 11" (2015) | 11" | 100 g | 230 g | 145 g | 38 |
| MacBook Air 13" (2013/17) | 13" | 115 g | 305 g | 195 g | 54 |
| MacBook Pro 15" TB3 (2017, dGPU) | 15" | 133 g | 345 g | 253 g | — |
| MacBook white 13" (2009) | 13" | 162 g | 355 g | 300 g | — |
| MacBook Pro 15" Retina (2013, dGPU) | 15" | 200 g | 455 g | 125 g panel +165 g glass | — |
| MacBook Pro 17" (2011, dGPU) | 17" | 216 g | 595 g | 560 g | 95 |
| MacBook Pro 15" (2009, dGPU) | 15" | 250 g | 440 g | 420 g | 73 |

Sources: Apple Product Environmental Reports —
13" Pro 2019 https://www.apple.com/sg/environment/pdf/products/notebooks/13-inch_MacBookPro_PER_may2019.pdf ·
13" Air 2017 https://www.apple.com/environment/pdf/products/notebooks/13-inch_MacBookAir_PER_June2019.pdf ·
11" Air 2015 https://www.apple.com/sg/environment/pdf/products/notebooks/11inch_MacBookAir_PER_march2015.pdf ·
15" Pro TB3 2017 https://www.apple.com/sg/environment/pdf/products/notebooks/15-inch_MacBookPro_w_Thunderbolt3_PER_June2017.pdf ·
15" Retina 2013 https://www.apple.com/sg/environment/pdf/products/archive/2013/15inch_macbookpro_retina_per_feb2013.pdf ·
17" Pro 2011 http://images.apple.com/environment/reports/docs/MacBook-Pro-17-inch-Environmental-Report-Feb2011.pdf ·
15" Pro 2009 https://3mzfvky--s-ia--t-20090804080239.www.archivedweb.net/3mzfvky-http:/images.apple.com/environment/resources/pdf/MacBook-Pro-15-inch-2.53GHz-Environmental-Report.pdf ·
13" white 2009 https://www.apple.com/environment/pdf/products/archive/2009/MacBook-White_Environmental_Report_20091020.pdf
(12" figures via secondary summary of Apple report; treat as weaker.)

Readings:
- Modern integrated-graphics boards: **~50–115 g** at 11–13".
- Dedicated-GPU / larger / older machines: **~130–250 g**.
- Era effect is large (integration shrinks boards: 15" dGPU 250 g in
  2009 → 133 g in 2017). Anchors are mostly 2013–2019 Apple; 2025
  Windows laptops vary more (soldered vs socketed RAM, dual SSD slots).
- **Module 3's 200–500 g assumption was too high**; base 350 g exceeds
  every anchor except none. Module 4 revises mass down ~3×.

### 1.2 PCB mass fraction of whole device
- PCBs constitute **3–6% of total EEE weight** (Das et al. 2009; Li et
  al. 2004, cited in Priya & Hait, IIT Patna, 2017 WEEE PCB
  characterisation). For a 1.8 kg laptop → 54–108 g; 2.5 kg gaming →
  75–150 g. Consistent with §1.1.
- Disassembly BOM database (95 products): Chan et al., *Sci Data* 2020,
  https://www.nature.com/articles/s41597-020-0573-9 (data:
  10.6084/m9.figshare.12513695) — method reference; laptop rows not
  extracted here.
- Oguchi et al. 2011 (Waste Management 31:2150–2160): material
  composition of 130 end-of-life laptops (ferrous 23.2%, aluminium
  3.1%, …) — whole-device fractions, not board mass.

### 1.3 Total laptop mass by size/category (cross-check only)
HP typical ranges (Oct 2026, via secondary guides): 13–13.5" 1.0–1.4 kg;
14" 1.1–1.6 kg; 15.6" 1.6–2.0 kg; 16" 1.6–2.5 kg; 17–17.3" 2.0–2.9 kg;
18" ≥2.7 kg. Gaming 15–16" typically 2.0–2.7 kg, thin-and-light
13–14" 1.1–1.6 kg. Dell LCA reports (2025–26) list product weights
1.54 kg (14"), 1.85–2.48 kg (14–15.6"), 2.9 kg (16") — note Dell's
"product weight" appears to include adapter/packaging in some reports,
so use only as an upper cross-check.
https://www.shamimtechreview.com/laptop-weight-and-portability-explained/ ·
https://www.delltechnologies.com/assetlink/doc/en-us/dell-pro-essential-14-pv14265-pcf-report-dl2hlb-original.pdf

### 1.4 Battery mass / capacity
- Apple anchors: 38 Wh→230 g, 39.7→193 g, 54→305 g, 73→440 g,
  95→595 g (≈4.9–6.3 g/Wh, older packs). Modern packs ≈4.6 g/Wh
  (e.g. 52.6 Wh ≈ 238–248 g, teardown-reported).
- Typical capacities: thin-and-light 50–70 Wh, mainstream 40–60 Wh,
  gaming 70–99 Wh (100 Wh airline limit). Dataset has **no Wh column**,
  so per-laptop battery mass can only be a category scenario.
- Battery contained metals (Argonne BatPaC, per kWh, NMC622):
  Ni 0.52 kg, Co 0.17, Li 0.10, Cu foil 0.32, Al foil 0.14
  (NMC811: Ni 0.63, Co 0.08; LFP: no Ni/Co). Laptop cathode chemistry
  (LCO vs NMC vs NCA) is unknown per model, and Co/Li prices are not
  in our Pink Sheet extract. → Battery value is computed only as a
  **separate partial estimate (Ni+Cu+Al, NMC622 basis)** and excluded
  from the headline total; including it would understate Co/Li value
  and pretend chemistry is known.
  https://criticalore.com/blog/lithium-ion-battery-materials

### 1.5 Display / storage mass
Display assembly 145 g (11") → 186–195 g (13") → 253 g (15") →
560 g (17", 2011) from §1.1 — roughly ∝ screen area. SSD 13–15 g
(Apple). No sourced display material-value composition in hand
(glass/Al/ITO-indium), so display value is **excluded**; display size
is used only as a board-mass proxy. RAM SODIMM / SSD small boards are
inside the §1.1 "circuit boards" total for soldered designs and a
minor omission (≈5–15 g) for socketed designs — inside uncertainty band.

## 2. Model (assumption, labelled)

Estimated total circuit-board mass for laptop *i*:

```
base_g = (85 + 18 × (display_inch − 13))          # g, integrated, General
         × GPU factor      (dedicated: 1.45, else 1.0)
         × category factor (Thin & Light/Convertible: 0.90,
                            Gaming: 1.10, Business/General: 1.00)
low_g  = 0.60 × base_g
high_g = 1.60 × base_g
```

Calibration: 13" integrated base 85 g sits inside Apple 51–115 g;
15" integrated 121 g, 15" dGPU ≈176 g (Apple dGPU 133–200 g);
17" dGPU ≈253 g (Apple 216 g, older/larger). Slope 18 g/inch and the
GPU/category factors are **judgement assumptions**, not fitted
coefficients — no dataset of board mass vs specs exists publicly.
Low/high factors (0.6×/1.6×) span the anchor spread at fixed size
(51–115 g at ~13" ≈ factor 2.3) and the 3–6% mass-fraction range.
Missing GPU flag (8 rows): treated as integrated, flagged in output.

Value (as Module 3): mass × element fraction range (Cui & Anderson
2020) × dated price (Pink Sheet latest) × FX. Low = low mass × low
composition; base = base × base; high = high × high. Pd still excluded
(no price), recovery = 100% upper bound. No random noise anywhere.

Battery scenario (separate column): Wh by category
(Thin & Light 60, Convertible 55, Business 55, General 50, Gaming 85)
× 4.8 g/Wh; partial metal value Ni+Cu+Al at NMC622 kg/kWh × Pink
Sheet prices. **Not added to headline total.**

## 3. Limitations / what would make this real
1. Board mass is modelled, not measured. Variation across laptops
   reflects our assumptions; R² of ML on this target would measure
   how well ML recovers the formula — circular, same flaw as the old
   paper, unless framed honestly as a surrogate/approximation study.
2. Anchors are Apple-heavy and 2009–2019; Indian-market 2025 Windows
   laptops (plastic chassis, socketed RAM, HDD bays) may differ.
3. Composition ranges are generic WPCB, not laptop-board-specific
   assays (Priya & Hait laptop PCB: Cu 20.6–22.6 wt%, Au 194–223 ppm,
   Ag ~633–636 ppm — inside Cui & Anderson ranges, good sign).
4. Gross contained value ≠ recycler payout (recovery <100%, grade
   discounts, processing/collection cost; Indian PCB scrap quotes
   ₹100–200/kg vs contained ≈₹2,700/kg at Nov-2026 prices — the gap
   itself is a finding to discuss, not hide).
5. Fix path: weigh 20–30 real end-of-life laptop boards (college
   e-waste drive / recycler visit), regress mass on specs, replace
   assumption factors with fitted values + residuals. That dataset
   would be genuinely novel for the paper.

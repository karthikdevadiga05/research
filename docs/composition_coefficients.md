# PCB composition coefficients (literature-sourced)

Source: Cui, H.; Anderson, C. "Hydrometallurgical Treatment of Waste
Printed Circuit Boards: Bromine Leaching." *Metals* 2020, *10*, 462.
DOI: 10.3390/met10040462. Licence CC BY 4.0.
PDF: https://mdpi-res.com/d_attachment/metals/metals-10-00462/article_deploy/metals-10-00462.pdf

General PCB make-up (paper, p.1): ~30–40% metals, ~30% organic resin,
~30% refractory oxides (mainly glass fibre). Composition varies with
design, age, application — therefore use RANGES, not point values,
and propagate uncertainty.

## Table 1 of the paper — WPCB composition across six studies
(Vasile 2008, Hino 2009, Birloaga 2013, Yang 2009, Oishi 2007,
Behnamfard 2013). Range = min–max across studies reporting the element;
Average = paper's average column.

| Element | Unit | Range across studies | Paper average |
|---|---|---|---|
| Cu | wt% | 13.8 – 30.6 | 21.5 |
| Fe | wt% | 0.66 – 15.21 | 4.53 |
| Sn | wt% | 0.69 – 7.36 | 4.09 |
| Ni | wt% | 0.0024 – 1.65 | 0.85 |
| Zn | wt% | 0.04 – 2.6 | 1.34 |
| Pb | wt% | 0.39 – 6.70 | 2.77 |
| Au | ppm | 130 – 238 | 191 |
| Ag | ppm | 450 – 704 | 618 |
| Pd | ppm | 27 – 220 | 124 |
| C (resin) | wt% | 18.1 – 24.7 | 21.4 |
| Br | wt% | 4.94 – 5.07 | 5.01 |
| Glass fibre | wt% | 37.6 (one study) | 37.6 |

Per-study values (for the paper's table / sensitivity):
Cu: 13.8, 14.6, 30.6, 25.1, 26, 19.2 · Au ppm: –, 205, 238, –, –, 130
Ag ppm: –, 450, 688, –, 630, 704 · Pd ppm: –, 220, –, –, –, 27

Note Pd range is very wide (27–220 ppm, only 2 studies) — largest
relative uncertainty; sensitivity analysis must show this.

## Cross-checks inside the same paper
- Authors' own shredded WPCB sample: Cu most abundant metal,
  Fe 6.3%, Sn 3.8%, Zn 3.3%; Ag 513 ppm, Au 145 ppm, Pd 20 ppm.
  (Pd below Table-1 range — board-type dependence.)
- Table 2 market value at 1 Dec 2017 prices, average composition:
  Au $7,927 + Pd $4,030 + Cu $1,505 + Sn $818 + Fe $429 + Ag $334 +
  Ni $94 + Pb $55 + Zn $40 = **$15,231 per tonne of WPCBs**.
  Useful as a sanity baseline; recompute with current Pink Sheet
  prices (data/raw/metal_prices_worldbank_monthly.csv) — Au/Ag/Cu
  prices are far higher in 2026, Pd price still to source.
- Sorted-board payout rates (Nov 2017, cited there): $0.3–$20/kg
  depending on board grade (low-grade → cell-phone boards).
  Laptop motherboards are mid/high grade. Dated — cite as historical
  range only, seek current recycler quotes for validation.

## How to use (rebuild rules)
1. Value = Σ (component mass × element fraction range × dated price
   × recovery-rate range). Report interval, not single number.
2. Recovery rates need their own cited source per process
   (hydro/pyro/mechanical) — not yet collected; Module 3 task.
3. PCB mass per laptop is NOT in the laptop dataset — needs cited
   teardown literature or explicit assumption + sensitivity.
   Never present assumed mass/composition as measured data.
4. Au dominates value despite ppm levels; Cu second. Battery,
   display, casing need separate composition sources (not PCB table).

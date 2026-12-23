# Data sources — Module 1 acquisition (23 Dec 2026)

All files in `data/raw/` as downloaded/extracted. Nothing here is
ground-truth scrap/recycler payout data — that public dataset does not
exist (stated as a limitation in the paper). Value estimation will be
composition (literature) × dated metal prices, with uncertainty.

## 1. India laptop specifications 2025
- Files: `laptops_india_2025_cleaned.csv` (992 rows × 27 cols),
  `laptops_india_2025_raw.csv` (1,011 rows × 11 cols, pre-cleaning)
- Source page: https://www.abhinavflac.dev/projects/laptops-specs-india
- Repo: https://github.com/abhinavflac/laptops-specs-dataset
  (`data/processed/laptops_cleaned.csv`, `data/raw/laptops_raw.csv`)
- Kaggle mirror: https://www.kaggle.com/datasets/githubmasterin/laptops-cleaned-dataset
- Content: laptops sold in India as of Dec 2025, scraped from Smartprix;
  brand/model/category/price (INR)/rating, CPU brand/family/series/model/
  cores, RAM, storage, display size+resolution, GPU, OS, warranty.
- Licence (checked 23 Dec 2026, repo commit
  79f2b96d4382598eb31f230e278b01a18b117176, created 15 Jan 2026):
  README badge and License section state **CC0 (Public Domain)** for
  "the data and code"; Kaggle mirror also labelled CC0. However the
  repo root `LICENSE` file is the **MIT License**, which GitHub
  detects and displays. These conflict. Exact version used here is
  the 992-row cleaned CSV as downloaded 23 Dec 2026 from that repo.
  To comply with both, we attribute the author, retain this notice,
  and do not claim the dataset as our own; anyone redistributing
  should include the MIT notice until the author clarifies.
- Verified locally: cleaned 992×27, raw 1011×11.
- Limitation: retail listings of new laptops, not end-of-life units;
  no weight, battery Wh, casing material, condition, or age — these
  must NOT be fabricated silently (previous implementation's flaw).
  Any such assumption needs a cited source + sensitivity analysis.

## 2. Metal prices (monthly, nominal USD)
- File: `metal_prices_worldbank_monthly.csv` (803 rows, 1960M01–2026M11)
  extracted from `CMO-Historical-Data-Monthly.xlsx` (kept alongside).
- Source: World Bank Commodity Price Data (Pink Sheet), updated
  02 Dec 2026, https://www.worldbank.org/en/research/commodity-markets
  file: https://thedocs.worldbank.org/en/doc/74e8be41ceb20fa0da750cda2f6b9e4e-0050012026/related/CMO-Historical-Data-Monthly.xlsx
- Licence: CC BY 4.0 (World Bank Open Data terms) — attribute.
- Series/units: Aluminum, Copper, Lead, Tin, Nickel, Zinc in $/metric
  tonne; Gold, Platinum, Silver in $/troy ounce.
- Latest (2026M11): Cu $13,109/mt, Al $3,093/mt, Sn $44,151/mt,
  Ni $15,646/mt, Zn $3,735/mt, Pb $1,837/mt, Au $3,821/oz,
  Ag $47.4/oz, Pt $1,421/oz.
- **Palladium is NOT in the Pink Sheet.** Pd price still needed
  (Kaggle requires auth; stooq.com CSV endpoint returned a JS
  browser-verification page on 23 Dec 2026 — blocked for scripts).
  Options: manual Kaggle download by author, or cite a dated Pd
  price from a published source. Do not invent.
- Conversion: 1 troy oz = 31.1035 g.
- USD/INR: `usd_inr_fred_daily.csv` (14,079 rows, 1973-01-02–2026-12-18)
  FRED series DEXINUS, https://fred.stlouisfed.org/series/DEXINUS
  (latest 92.31 INR/USD, 18 Dec 2026). FRED terms: cite source.

## 3. CPCB India e-waste generation/recycling
- File: `cpcb_ewaste_india.csv` (FY2020-21 to FY2024-25 + provisional
  FY2025-26-so-far row, clearly flagged)
- Sources (MoEFCC answers in Parliament, CPCB data):
  - Rajya Sabha Unstarred Q.525, 04.12.2025:
    https://sansad.in/getFile/annex/269/AU525_93snO8.pdf?source=pqars
  - Lok Sabha Unstarred Q.2571, 09.03.2026:
    https://sansad.in/getFile/loksabhaquestions/annex/187/AU2571_TNlSvy.pdf?source=pqals
- Figures (MT generated / recycled): 2020-21 13,46,496/3,54,541;
  2021-22 16,01,155/5,27,132; 2022-23 16,09,117/5,39,256;
  2023-24 12,54,287/7,78,205; 2024-25 13,97,956/11,59,228.
- Method caveat (must state in paper): generation is estimated from
  producer sales data on the EPR portal × average product life for
  106 notified EEE categories (E-Waste (Management) Rules, 2022).
  The 2023-24 dip and recycling-share jump partly reflect the new
  EPR-portal reporting regime from 1 Apr 2023, not only physical
  change. Recycled in a year ≠ share of that year's generation
  physically recycled (EPR targets lag sales years).
- Licence: Government of India parliamentary document; cite source.

## 4. PCB composition coefficients
- See `docs/composition_coefficients.md`.
- Source: Cui & Anderson, Metals 2020, 10, 462 (CC BY 4.0, MDPI),
  Table 1 (six studies) + Table 2 (2017 market-value check).

## Blockers / gaps
- Kaggle datasets (precious metals, India laptops ~5k) need Kaggle
  auth — not downloaded; author can fetch manually if wanted.
- stooq.com daily CSV blocked by JS verification (23 Dec 2026).
- Palladium price series: open item (above).
- No public ground-truth recycler payout dataset found — core
  limitation; validation must be against literature teardown values
  and/or collected buy-back quotes.

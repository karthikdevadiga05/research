"""Module 2: correct feature parsing for India laptops 2025.

Rules (rebuild): preserve real CPU brands (Intel/AMD/Apple/Qualcomm-
Snapdragon; MediaTek would be preserved if present - none in this
dataset), keep LPDDR distinct from DDR, unknown stays NaN with missing
flags, NO fabricated weight/casing/battery-Wh/age. RAM/storage type
recovered from raw file by exact model-prefix + price match; ambiguous
matches stay NaN.
"""
import re
import pandas as pd
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
clean = pd.read_csv(ROOT / "data/raw/laptops_india_2025_cleaned.csv")
raw = pd.read_csv(ROOT / "data/raw/laptops_india_2025_raw.csv",
                  encoding="utf-8-sig")
raw["price_n"] = (raw["price"].astype(str)
                  .str.replace(r"[^\d]", "", regex=True).astype(float))

def recover(row, col):
    cand = raw[(raw.price_n == row.price) &
               (raw.model.str.startswith(str(row.model)))]
    vals = cand[col].dropna().unique()
    return vals[0] if len(vals) == 1 else None

clean["ram_raw"] = clean.apply(lambda r: recover(r, "ram"), axis=1)
clean["storage_raw"] = clean.apply(lambda r: recover(r, "storage"), axis=1)

def ram_type(s):
    if not isinstance(s, str):
        return None
    m = re.search(r"(LP)?DDR[345]X?", s, re.I)
    return m.group(0).upper() if m else None

def storage_type(s):
    if not isinstance(s, str):
        return None
    for t in ("eMMC", "SSD", "HDD"):
        if t.lower() in s.lower():
            return t
    return None

# Snapdragon is Qualcomm's brand; keep both facts, don't force to Intel.
clean["cpu_brand_norm"] = clean["cpu_brand"].replace(
    {"Snapdragon": "Qualcomm"})
clean["ram_type"] = clean["ram_raw"].map(ram_type)
clean["storage_type"] = clean["storage_raw"].map(storage_type)
clean["gpu_dedicated"] = clean["gpu_type"].map(
    {"Dedicated": 1, "Integrated": 0})

cols = ["brand", "model", "device_category", "price", "rating",
        "cpu_brand_norm", "cpu_family", "cpu_series", "cpu_model",
        "cpu_core_count", "cpu_thread_count", "ram_gb", "ram_type",
        "storage_gb", "storage_type", "display_size_inch",
        "display_width_px", "display_height_px", "gpu_brand",
        "gpu_series", "gpu_model", "gpu_vram_gb", "gpu_type",
        "gpu_dedicated", "os_name", "warranty_years"]
df = clean[cols].rename(columns={"cpu_brand_norm": "cpu_brand",
                                 "price": "price_inr"})
for c in ["ram_type", "storage_type", "gpu_type", "gpu_vram_gb"]:
    df[c + "_missing"] = df[c].isna().astype(int)

before = len(df)
df = df.drop_duplicates(subset=["model", "price_inr", "ram_gb",
                                "storage_gb"]).reset_index(drop=True)
out = ROOT / "data/processed/laptops_features.csv"
out.parent.mkdir(parents=True, exist_ok=True)
df.to_csv(out, index=False)

print(f"rows in={before} out={len(df)} duplicates removed={before-len(df)}")
print("CPU brand counts:\n", df.cpu_brand.value_counts(dropna=False))
print("RAM type:\n", df.ram_type.value_counts(dropna=False))
print("Storage type:\n", df.storage_type.value_counts(dropna=False))
print("GPU type:\n", df.gpu_type.value_counts(dropna=False))
print("Missing %:\n", (df.isna().mean() * 100).round(1).loc[lambda s: s > 0])
print("price_inr median", df.price_inr.median(),
      "range", df.price_inr.min(), df.price_inr.max())
print("saved", out)

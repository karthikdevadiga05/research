"""Run Modules 02-07 in order from repo root: python run_all.py"""
import subprocess, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent
MODULES = ["02_feature_parsing.py","03_value_model.py","04_component_value.py",
           "05_ml_surrogate.py","06_recycling_recommendation.py","07_figures.py"]
for m in MODULES:
    print(f"\n=== src/{m} ===", flush=True)
    subprocess.run([sys.executable, str(ROOT/"src"/m)], cwd=ROOT, check=True)
print("\nAll modules completed. Outputs: data/processed/, results/tables/, results/figures/")

# %% ml\01_build_features.py  (final version)
# One row per customer. Features use ONLY rows before the cutoff;
# the churn label uses rows on/after it.
import os
import numpy as np
import pandas as pd
from pathlib import Path

ROOT = Path(r"D:\Projects\e-commerce-customer-analytics")
CUTOFF = pd.Timestamp("2011-06-09")
OUT_NAME = "customer_features.csv"

df = pd.read_csv(ROOT / "data" / "online_retail_cleaned.csv",
                 dtype={"Invoice": str, "StockCode": str})
assert len(df) == 1_027_070, len(df)
df["InvoiceDate"] = pd.to_datetime(df["InvoiceDate"])
df = df[df["Customer ID"].notna()].copy()
df["Customer ID"] = df["Customer ID"].astype(int)
df["is_cancel"] = df["Invoice"].str.startswith("C")
df["is_prod"] = df["is_product"].astype(str).str.lower() == "true"

# LABEL source: any non-cancelled row on/after the cutoff = still active
active_after = set(df.loc[(df["InvoiceDate"] >= CUTOFF) & ~df["is_cancel"], "Customer ID"])

# FEATURE source: rows strictly before the cutoff
pre = df[df["InvoiceDate"] < CUTOFF].copy()
assert pre["InvoiceDate"].max() < CUTOFF, "feature rows leak past the cutoff!"

# population: customers with a non-cancelled product purchase before the cutoff
buy = pre[~pre["is_cancel"] & pre["is_prod"]].copy()
buy["rev"] = buy["Quantity"] * buy["Price"]
g = buy.groupby("Customer ID")

feat = pd.DataFrame({
    "last_purchase": g["InvoiceDate"].max(),
    "first_purchase": g["InvoiceDate"].min(),
    "frequency": g["Invoice"].nunique(),
    "monetary": g["rev"].sum(),
    "n_products": g["StockCode"].nunique(),
    "n_items": g["Quantity"].sum(),
})
feat["recency_days"] = (CUTOFF - feat["last_purchase"]).dt.days
feat["tenure_days"] = (CUTOFF - feat["first_purchase"]).dt.days
feat["avg_order_value"] = feat["monetary"] / feat["frequency"]

cancels = pre[pre["is_cancel"]].groupby("Customer ID")["Invoice"].nunique()
feat["cancelled_orders"] = cancels.reindex(feat.index).fillna(0).astype(int)

feat["churned"] = (~feat.index.isin(active_after)).astype(int)
feat = feat.drop(columns=["last_purchase", "first_purchase"])

# ---- checks against verified numbers ----
print("customers:", len(feat), "(expected 4,941)")
print("churned:", feat["churned"].sum(), f"= {feat['churned'].mean()*100:.1f}% (expected 2,361 = 47.8%)")
bands = pd.cut(feat["frequency"], [0, 1, 3, 7, np.inf], labels=["1", "2-3", "4-7", "8+"])
print((feat.groupby(bands, observed=True)["churned"].mean() * 100).round(1).to_dict(),
      "(expected 73.5 / 53.8 / 33.9 / 10.5)")
assert len(feat) == 4941 and feat["churned"].sum() == 2361

# ---- write via temp file + rename (safe against a power cut) ----
out_dir = ROOT / "ml"
out_dir.mkdir(exist_ok=True)
tmp = out_dir / (OUT_NAME + ".tmp")
feat.to_csv(tmp)
os.replace(tmp, out_dir / OUT_NAME)
print("written:", out_dir / OUT_NAME)
# %%

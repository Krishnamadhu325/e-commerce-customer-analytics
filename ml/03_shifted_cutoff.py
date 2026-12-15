# %% ml\03_shifted_cutoff.py  (final version)
# Same churn model at an earlier cutoff (2011-03-09) as a stability check.
# All shifted customers are also in the original table: NOT independent validation.
import os
import numpy as np
import pandas as pd
from pathlib import Path
from sklearn.model_selection import train_test_split, StratifiedKFold, cross_val_score
from sklearn.metrics import roc_auc_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import FunctionTransformer, StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier

ROOT = Path(r"D:\Projects\e-commerce-customer-analytics")
ML = ROOT / "ml"
ORIG_NAME = "customer_features.csv"
SHIFT_NAME = "customer_features_shift.csv"

# %% Part 1: features at a shifted cutoff
df = pd.read_csv(ROOT / "data" / "online_retail_cleaned.csv",
                 dtype={"Invoice": str, "StockCode": str})
assert len(df) == 1027070
df["InvoiceDate"] = pd.to_datetime(df["InvoiceDate"])
df = df[df["Customer ID"].notna()].copy()
df["Customer ID"] = df["Customer ID"].astype(int)
df["is_cancel"] = df["Invoice"].str.startswith("C")
df["is_prod"] = df["is_product"].astype(str).str.lower() == "true"

def build(cutoff, label_end):
    cutoff, label_end = pd.Timestamp(cutoff), pd.Timestamp(label_end)
    win = df[(df["InvoiceDate"] >= cutoff) & (df["InvoiceDate"] < label_end) & ~df["is_cancel"]]
    active_after = set(win["Customer ID"])
    pre = df[df["InvoiceDate"] < cutoff]
    assert pre["InvoiceDate"].max() < cutoff, "feature rows leak past the cutoff!"
    buy = pre[~pre["is_cancel"] & pre["is_prod"]].copy()
    buy["rev"] = buy["Quantity"] * buy["Price"]
    g = buy.groupby("Customer ID")
    feat = pd.DataFrame({
        "last_purchase": g["InvoiceDate"].max(), "first_purchase": g["InvoiceDate"].min(),
        "frequency": g["Invoice"].nunique(), "monetary": g["rev"].sum(),
        "n_products": g["StockCode"].nunique(), "n_items": g["Quantity"].sum(),
    })
    feat["recency_days"] = (cutoff - feat["last_purchase"]).dt.days
    feat["tenure_days"] = (cutoff - feat["first_purchase"]).dt.days
    feat["avg_order_value"] = feat["monetary"] / feat["frequency"]
    canc = pre[pre["is_cancel"]].groupby("Customer ID")["Invoice"].nunique()
    feat["cancelled_orders"] = canc.reindex(feat.index).fillna(0).astype(int)
    feat["churned"] = (~feat.index.isin(active_after)).astype(int)
    return feat.drop(columns=["last_purchase", "first_purchase"])

# method check: original cutoff must reproduce the saved table
orig = build("2011-06-09", "2011-12-10")          # data ends 2011-12-09, so this covers all of it
saved = pd.read_csv(ML / ORIG_NAME, index_col="Customer ID")
pd.testing.assert_frame_equal(orig.sort_index(), saved.sort_index(), check_dtype=False)
print("method check passed: original table reproduced,", len(orig), "customers,", orig["churned"].sum(), "churned")

# shifted table: cutoff 2011-03-09, label window 2011-03-09 to 2011-09-09 (6 months)
shift = build("2011-03-09", "2011-09-09")
print("shifted customers:", len(shift), "| churned:", shift["churned"].sum(),
      f"= {shift['churned'].mean()*100:.1f}%")
bands = pd.cut(shift["frequency"], [0, 1, 3, 7, np.inf], labels=["1", "2-3", "4-7", "8+"])
print((shift.groupby(bands, observed=True)["churned"].mean() * 100).round(1).to_dict())
print("customers in both tables:", len(set(shift.index) & set(orig.index)))
print("median recency by outcome:", shift.groupby("churned")["recency_days"].median().to_dict())

out = ML / SHIFT_NAME
tmp = out.with_suffix(".tmp")
shift.to_csv(tmp)
os.replace(tmp, out)
print("written:", out.name, out.stat().st_size, "bytes")

# %% Part 2: same models on the original and the shifted table
def run(label, path, n_rows, n_churned):
    d = pd.read_csv(path, index_col="Customer ID")
    assert d.shape[0] == n_rows and d["churned"].sum() == n_churned and d.index.is_unique
    X, y = d.drop(columns="churned"), d["churned"]
    Xtr, Xte, ytr, yte = train_test_split(X, y, test_size=0.25, stratify=y, random_state=42)
    cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
    logit = make_pipeline(FunctionTransformer(np.log1p), StandardScaler(), LogisticRegression(max_iter=1000))
    rf = RandomForestClassifier(n_estimators=300, max_depth=6, min_samples_leaf=20, random_state=42, n_jobs=-1)
    print(f"=== {label}: train {len(Xtr)}, test {len(Xte)}, test base churn {yte.mean()*100:.1f}% ===")
    print(f"recency-only AUC train {roc_auc_score(ytr, Xtr['recency_days']):.3f} test {roc_auc_score(yte, Xte['recency_days']):.3f}")
    scores = {"recency_only": Xte["recency_days"]}
    for name, m in [("logistic", logit), ("forest", rf)]:
        cvs = cross_val_score(m, Xtr, ytr, cv=cv, scoring="roc_auc")
        m.fit(Xtr, ytr)
        p = pd.Series(m.predict_proba(Xte)[:, 1], index=Xte.index)
        scores[name] = p
        print(f"{name:9s} CV AUC {cvs.mean():.3f} +/- {cvs.std():.3f} | test AUC {roc_auc_score(yte, p):.3f}")
    n = len(yte)
    for name, s in scores.items():
        parts = []
        for lab, frac, top in [("top10", .10, True), ("top20", .20, True), ("bottom10", .10, False)]:
            k = int(round(n * frac))
            inn = s.rank(method="first", ascending=not top) <= k
            r = yte[inn].mean()
            parts.append(f"{lab} {r*100:.1f} (+/-{1.96*(r*(1-r)/k)**0.5*100:.1f})")
        print(f"{name:12s}", " | ".join(parts))

run("ORIGINAL cutoff 2011-06-09", ML / ORIG_NAME, 4941, 2361)
run("SHIFTED cutoff 2011-03-09", ML / SHIFT_NAME, 4559, 2445)
# %%

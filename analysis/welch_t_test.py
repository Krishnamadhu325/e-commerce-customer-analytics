"""UK vs non-UK customer revenue comparison (observational).

Reads the exported result CSVs in ../sql and prints, for three scenarios
(A all customers, B without 4 named high-revenue customers whose selection
rule was not documented, C without the top 4 customers by revenue):
means, medians, geometric means, Welch t-test, Mann-Whitney U, Welch t-test
on log revenue, and the revenue share of the top 25% / top 20% of customers.
Also prints revenue by quartile.

Revenue = gross (Quantity x Price over non-cancelled product rows, returns
not netted). Region = country with the most line items for that customer.
Run from anywhere:  python analysis/welch_t_test.py
"""
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

SQL_DIR = Path(__file__).resolve().parent.parent / "sql"
OLD4 = [14646, 14156, 14911, 16446]  # selection rule not documented

region = pd.read_csv(SQL_DIR / "customer_revenue_region.csv")
no_out = pd.read_csv(SQL_DIR / "revenue_by_region_no_outliers.csv")
quart = pd.read_csv(SQL_DIR / "customer_revenue_quartiles.csv")

# --- integrity checks: the three files must agree with each other ---
assert len(region) == 5853 and region["customer_id"].is_unique
assert len(no_out) == 5849 and len(quart) == 5853
assert set(no_out["customer_id"]) == set(region["customer_id"]) - set(OLD4)
chk = no_out.merge(region, on="customer_id", suffixes=("_n", "_r"))
assert (chk["region_n"] == chk["region_r"]).all()
assert np.allclose(chk["total_revenue_n"], chk["total_revenue_r"])

TOP4 = region.nlargest(4, "total_revenue")["customer_id"].tolist()
print("Top 4 by revenue:", TOP4)

cols = ["customer_id", "total_revenue", "region"]
scenarios = [
    ("A. all customers", region[cols]),
    ("B. without the 4 old ids", no_out[cols]),
    ("C. without the top 4 by revenue", region.loc[~region["customer_id"].isin(TOP4), cols]),
]


def pareto(d):
    rev = d.loc[d["total_revenue"] > 0, "total_revenue"].sort_values(ascending=False)
    total = rev.sum()
    parts = []
    for share in (0.25, 0.20):
        k = round(share * len(rev))
        parts.append(f"top {int(share * 100)}% (k={k:,}) {rev.iloc[:k].sum() / total * 100:.1f}%")
    return f"Pareto n={len(rev):,}: " + " | ".join(parts)


def describe(label, d):
    uk = d.loc[d["region"] == "UK", "total_revenue"]
    non = d.loc[d["region"] == "Non-UK", "total_revenue"]
    uk_pos, non_pos = uk[uk > 0], non[non > 0]  # log needs revenue > 0
    gm_uk = np.exp(np.log(uk_pos).mean())
    gm_non = np.exp(np.log(non_pos).mean())
    p_welch = stats.ttest_ind(uk, non, equal_var=False).pvalue
    p_mw = stats.mannwhitneyu(uk, non, alternative="two-sided").pvalue
    p_log = stats.ttest_ind(np.log(uk_pos), np.log(non_pos), equal_var=False).pvalue
    print(f"\n=== {label} ===")
    print(f"UK     n={len(uk):,} mean={uk.mean():,.2f} median={uk.median():,.2f} geo={gm_uk:,.2f}")
    print(f"Non-UK n={len(non):,} mean={non.mean():,.2f} median={non.median():,.2f} geo={gm_non:,.2f}")
    print(f"p: Welch {p_welch:.4f} | Mann-Whitney {p_mw:.2e} | Welch on log {p_log:.2e}")
    print(f"Non-UK/UK ratio: median {non.median() / uk.median():.3f} | geo mean {gm_non / gm_uk:.3f}")
    print(pareto(d))


for label, d in scenarios:
    describe(label, d)

q = quart.merge(region[["customer_id", "total_revenue"]], on="customer_id")
assert len(q) == len(quart) == len(region)
qs = q.groupby("revenue_quartile")["total_revenue"].agg(["count", "sum"])
qs["share_%"] = qs["sum"] / qs["sum"].sum() * 100
print("\n=== Revenue by quartile (1 = top) ===")
print(qs.round({"sum": 0, "share_%": 1}).to_string())
print(f"Total {qs['sum'].sum():,.2f}")
print("\nNote: Welch and Mann-Whitney include the 1 customer with 0 revenue (id 13256, UK); log tests drop it.")
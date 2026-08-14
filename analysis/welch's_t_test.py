import pandas as pd
from scipy import stats

# --- Version 1: full dataset (original result) ---
df_full = pd.read_csv("customer_revenue_region.csv")

uk_full = df_full[df_full["region"] == "UK"]["total_revenue"]
non_uk_full = df_full[df_full["region"] == "Non-UK"]["total_revenue"]

t_full, p_full = stats.ttest_ind(uk_full, non_uk_full, equal_var=False)

print("=== WITH outliers (original) ===")
print(f"UK: n={len(uk_full)}, mean=£{uk_full.mean():.2f}")
print(f"Non-UK: n={len(non_uk_full)}, mean=£{non_uk_full.mean():.2f}")
print(f"t={t_full:.3f}, p={p_full:.4f}")

# --- Version 2: outliers excluded ---
df_clean = pd.read_csv("revenue_by_region_no_outliers.csv")

uk_clean = df_clean[df_clean["region"] == "UK"]["total_revenue"]
non_uk_clean = df_clean[df_clean["region"] == "Non-UK"]["total_revenue"]

t_clean, p_clean = stats.ttest_ind(uk_clean, non_uk_clean, equal_var=False)

print("\n=== WITHOUT outliers (14646, 14156, 14911, 16446) ===")
print(f"UK: n={len(uk_clean)}, mean=£{uk_clean.mean():.2f}")
print(f"Non-UK: n={len(non_uk_clean)}, mean=£{non_uk_clean.mean():.2f}")
print(f"t={t_clean:.3f}, p={p_clean:.4f}")
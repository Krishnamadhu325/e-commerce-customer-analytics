# %% ml\02_train_models.py  (final version)
# Split, recency-only baseline, logistic vs random forest, top/bottom-risk groups.
import numpy as np
import pandas as pd
from pathlib import Path
from sklearn.model_selection import train_test_split, StratifiedKFold, cross_val_score
from sklearn.metrics import roc_auc_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import FunctionTransformer, StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier

ML = Path(r"D:\Projects\e-commerce-customer-analytics\ml")
IN_NAME = "customer_features.csv"

df = pd.read_csv(ML / IN_NAME, index_col="Customer ID")
assert df.shape[0] == 4941 and df["churned"].sum() == 2361
assert df.index.is_unique

X = df.drop(columns="churned")
y = df["churned"]
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.25, stratify=y, random_state=42)
print("train:", X_train.shape, f"churn {y_train.mean()*100:.1f}% | test:", X_test.shape,
      f"churn {y_test.mean()*100:.1f}%")
assert not (set(X_train.index) & set(X_test.index))

# %% Recency-only baseline (no fitting): score = days since last purchase
auc_rec_train = roc_auc_score(y_train, X_train["recency_days"])
auc_rec_test = roc_auc_score(y_test, X_test["recency_days"])
print(f"recency-only AUC  train {auc_rec_train:.3f}  test {auc_rec_test:.3f}")
med = X_train.groupby(y_train)["recency_days"].median()
print("median recency (train) - active:", med[0], " churned:", med[1])

# %% Models, cross-validation on TRAIN only
cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
logit = make_pipeline(FunctionTransformer(np.log1p), StandardScaler(),
                      LogisticRegression(max_iter=1000))
rf = RandomForestClassifier(n_estimators=300, max_depth=6, min_samples_leaf=20,
                            random_state=42, n_jobs=-1)
models = {"logistic": logit, "forest": rf}
for name, m in models.items():
    s = cross_val_score(m, X_train, y_train, cv=cv, scoring="roc_auc")
    print(f"CV AUC {name:9s} {s.mean():.3f} +/- {s.std():.3f}")

# %% One test score each (fit on train, score on test)
for name, m in models.items():
    m.fit(X_train, y_train)
    print(f"test AUC {name:9s} {roc_auc_score(y_test, m.predict_proba(X_test)[:, 1]):.3f}")
coefs = pd.Series(logit[-1].coef_[0], index=X_train.columns).sort_values()
print("standardized logistic coefs (association only):", coefs.round(2).to_dict())

# %% Churn rate in the top/bottom-risk groups (test set only)
scores = pd.DataFrame({
    "logistic": logit.predict_proba(X_test)[:, 1],
    "forest": rf.predict_proba(X_test)[:, 1],
    "recency_only": X_test["recency_days"],
}, index=X_test.index)
n = len(y_test)
print(f"test customers {n}, base churn rate {y_test.mean()*100:.1f}%")

def group_rate(score, frac, top=True):
    k = int(round(n * frac))
    rank = score.rank(method="first", ascending=not top)   # 1 = riskiest if top
    rate = y_test[rank <= k].mean()
    return k, rate, 1.96 * (rate * (1 - rate) / k) ** 0.5

for name in scores.columns:
    parts = []
    for label, frac, top in [("top10", 0.10, True), ("top20", 0.20, True), ("bottom10", 0.10, False)]:
        k, rate, m = group_rate(scores[name], frac, top)
        parts.append(f"{label} n={k} {rate*100:.1f}% (+/-{m*100:.1f})")
    print(f"{name:12s}", " | ".join(parts))
# %%

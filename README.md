# E-Commerce Customer Analytics & Retention Insights

Analysis of the UCI Online Retail II dataset: raw transaction data cleaned in Python (pandas), analysed with SQL (originally in BigQuery; corrected figures recomputed locally in DuckDB), compared statistically, and extended with a small machine-learning churn-risk model (scikit-learn). The results are summarised in a [Tableau Public dashboard](https://public.tableau.com/app/profile/krishna.k.m5047/viz/E-CommerceCustomerAnalyticsDashboardUCIOnlineRetailII/CustomerAnalyticsDashboard), built on the corrected data.

This is a portfolio project on public data. Everything below is an observation from this dataset; none of it has been tested with or validated by a business.

## Questions explored

Transaction history of a UK-based online retailer (1 Dec 2009 - 9 Dec 2011). Which customers account for most of the revenue? How many customers stop buying? Does revenue per customer differ between UK and non-UK customers? How well does past purchase behaviour rank which customers stop buying? The data is observational, so the findings are associations, not causes.

## Data Source

[UCI Machine Learning Repository - Online Retail II](https://archive.ics.uci.edu/dataset/502/online+retail+ii): 1,067,371 raw transaction line items across two sheets (2009-2010: 525,461 rows; 2010-2011: 541,910 rows), 8 columns (Invoice, StockCode, Description, Quantity, InvoiceDate, Price, Customer ID, Country). The raw file is not stored in this repository (`data/` is git-ignored).

## Tech Stack

- **Python / pandas** - data cleaning, feature building
- **SQL** - cohort retention, customer revenue and quartiles, churn labels, region assignment. The original queries ran in BigQuery (`PARTITION BY`, `RANK()`, `NTILE()`, `ROW_NUMBER()`, `NOT EXISTS`, `DATE_DIFF`). After the cleaning corrections described below, the tables that changed were regenerated locally in DuckDB and the unchanged ones were checked to be identical (see `sql/README.md`). Corrected figures are not BigQuery results.
- **Python / SciPy** - Welch's t-test, Mann-Whitney U test and Welch's test on log revenue for the UK vs non-UK comparison
- **scikit-learn** - logistic regression and random forest churn-risk models (`ml/`)
- **Tableau Public** - dashboard on the corrected data: KPI tiles, monthly revenue trend, revenue-quartile Pareto chart, cohort retention heatmap, top-10 countries chart

## Methodology

1. **Data cleaning** (`02_data_cleaning.ipynb`): raw 1,067,371 rows become 1,027,070 cleaned rows (40,301 removed) through eight rules:
   1. Exact duplicate rows within each sheet removed (12,133 rows: 6,865 + 5,268).
   2. Rows sharing Invoice and StockCode but with different quantities were checked and kept, treated as separate lines of the same order (removes nothing).
   3. Rows with no Customer ID and price <= 0 (write-off type entries) removed (6,125 rows).
   4. Non-product codes (for example postage) flagged, not removed.
   5. One bad-debt row (StockCode B) removed.
   6. Cancelled invoices (Invoice starting with C) flagged, not removed.
   7. Test rows (TEST001, TEST002) removed (16 rows).
   8. Cross-sheet overlap: 970 invoices (22,026 rows) appear in both sheets, identical in every column except the sheet name, dated 2010-12-01 08:26 to 2010-12-09 20:01. The 2009-2010 copies were removed and the 2010-2011 copies kept (22,026 rows).
   An earlier version of the cleaned file kept both copies, so those rows were counted twice. This was found during a leakage check on the project; all figures in this README were recomputed on the corrected file.
2. **Cohort retention**: a customer's cohort is the month of their first non-cancelled product purchase; retention in month N means at least one non-cancelled product purchase in the calendar month N months after the cohort month.
3. **Customer revenue and quartiles**: gross revenue per customer (Quantity x Price over non-cancelled product rows; returns are not netted), ranked and split into quartiles with `NTILE(4)`. Quartile 1 is the top quartile.
4. **Churn label**: a customer is labelled churned if they have no non-cancelled order of any item on or after 2011-06-09 00:00 (the data ends 2011-12-09).
5. **UK vs non-UK comparison**: revenue per customer compared with Welch's t-test, Mann-Whitney U and Welch's test on log revenue, with and without a few very high-revenue customers. A customer's region follows the country with the most line items for that customer (13 customers have more than one country, none tied at the top). This is observational data, not an experiment.
6. **Churn-risk model** (`ml/`): see Machine learning below.
7. **Dashboard**: see Dashboard below.

Customers without a Customer ID cannot be linked across purchases: 229,201 of the 1,027,070 cleaned rows (22.3%) have none, so customer-level work uses the other 797,869 rows (5,940 customers).

## Key Findings

All figures below are observations in this dataset after the corrections above.

- **Revenue concentration:** the top revenue quartile (1,464 of 5,853 customers with gross product revenue) accounts for 81.5% of identified-customer gross revenue (£13.92M of £17.07M). The four quartiles hold 81.5% / 12.0% / 4.8% / 1.6%. Excluding the very high-revenue customers listed under Limitations, the top-25% share is 80.1% or 79.5%, depending on the exclusion used.
- **Churn:** 2,446 of 5,940 customers (41.2%) have no non-cancelled order on or after 2011-06-09. This percentage is lower than the rate among customers who had already bought, because the 5,940 include customers outside the modelled group, among them 911 whose first purchase came after that date. Among the 4,941 customers with a non-cancelled product purchase before 2011-06-09, 2,361 (47.8%) have no order on or after it.
- **Churn and order count:** among those 4,941 customers, the churned share was 73.5% for customers with 1 order before the cutoff, 53.8% for 2-3 orders, 33.9% for 4-7 orders and 10.5% for 8 or more. With a cutoff of 2011-03-09 the same pattern appears: 77.8% / 60.4% / 37.4% / 14.0%. This is an association in this dataset, not a cause.
- **UK vs non-UK revenue per customer:** non-UK customers had higher revenue per customer in this dataset. The median was £1,139.82 for 518 non-UK customers versus £829.41 for 5,335 UK customers (about 37% higher). Rank-based and log-scale tests give p < 0.001 in all three scenarios below. The comparison of means is borderline and sensitive to a few very high-revenue customers:

| Scenario | UK n / median | Non-UK n / median | Welch t-test (means) p | Mann-Whitney p | Welch on log revenue p |
|---|---|---|---|---|---|
| All customers | 5,335 / £829.41 | 518 / £1,139.82 | 0.0440 | 2.42e-08 | 1.13e-08 |
| Without 4 named high-revenue customers | 5,334 / £829.11 | 515 / £1,136.90 | 0.1185 | 7.21e-08 | 5.25e-08 |
| Without top 4 by revenue | 5,334 / £829.11 | 515 / £1,136.90 | 0.0682 | 7.21e-08 | 5.14e-08 |

  The mean revenue was £2,678.31 (UK) vs £5,366.43 (non-UK) with all customers. The log-scale test drops one customer with exactly zero gross revenue.
- **Retention:** retention here means a purchase in that calendar month. For the same Jan-Jun 2010 cohorts, the share active rose from about 20% (Jul-Aug 2010) to 28.0% (Oct 2010) and fell to 12.7% in Dec 2010. The pooled months-since-first-purchase chart mixes this calendar pattern with cohort composition (the Dec 2009 cohort is unusually large and has 35.0% month-1 retention, versus 21.5% for the Jan 2010 cohort), so the month 11-12 uptick in the pooled chart should not be read as a customer-age effect. The cause of the December 2010 drop was not tested, and only one holiday season is observed for these cohorts.

## Machine learning: churn-risk ranking (`ml/`)

**What was tested.** Among 4,941 customers who had bought before 2011-06-09, I predicted who would place no non-cancelled order from that date to the end of the data (2,361 customers, 47.8%). All features come from before that date. Eight features: recency_days, frequency (distinct non-cancelled invoices with at least one product line), monetary (gross revenue), tenure_days (days since first purchase in the dataset), n_products, n_items, avg_order_value, cancelled_orders. Revenue quartiles are not used as features because they include revenue after the cutoff. Train/test split: 75% / 25% by customer, stratified, random_state 42 (3,705 / 1,236 customers). AUC measures how well a score ranks churned above non-churned customers (0.5 = no better than chance, 1.0 = perfect ranking).

**What I found.** Days since last purchase alone ranks customers fairly well (test AUC 0.770). Logistic regression and a random forest on the eight features reach 0.804 and 0.812, a gain of about 0.03-0.04. Among the 124 test customers ranked riskiest (top 10%), 86-90% churned versus 47.8% overall, and the three methods are indistinguishable there. The fuller models differ at the low-risk end: 5-8% churned in their lowest-risk 10%, versus 21% for recency-only. The rate of churned customers within a risk group is shown, not a claim about what a business should do.

| Cutoff 2011-06-09 (test base rate 47.8%) | Recency only | Logistic | Random forest |
|---|---|---|---|
| Test AUC | 0.770 | 0.804 | 0.812 |
| 5-fold CV AUC (train) | not fitted | 0.800 +/- 0.013 | 0.803 +/- 0.010 |
| Churn rate, top 10% (n = 124) | 88.7% | 89.5% | 86.3% |
| Churn rate, top 20% (n = 247) | 85.0% | 83.4% | 82.6% |
| Churn rate, lowest-risk 10% | 21.0% | 8.1% | 4.8% |

**Shifted cutoff (stability check).** Repeating the steps with a cutoff of 2011-03-09 (label window 2011-03-09 to 2011-09-09; 4,559 customers, 2,445 churned = 53.6%; train 3,419 / test 1,140):

| Cutoff 2011-03-09 (test base rate 53.6%) | Recency only | Logistic | Random forest |
|---|---|---|---|
| Test AUC | 0.752 | 0.792 | 0.790 |
| 5-fold CV AUC (train) | not fitted | 0.793 +/- 0.019 | 0.796 +/- 0.017 |
| Churn rate, top 10% | 90.4% | 84.2% | 86.0% |
| Churn rate, top 20% | 82.0% | 82.9% | 83.3% |
| Churn rate, lowest-risk 10% | 24.6% | 5.3% | 3.5% |

**Limits.**
- One train/test split per cutoff; the margins on the churn rates are roughly +/-3 to +/-8 points (a rough normal approximation).
- The two cutoffs share customers (all 4,559 customers in the shifted table are also in the original one), so this is a stability check, not independent validation.
- Logistic regression and the random forest tie in cross-validation (0.800 vs 0.803 at the first cutoff), so I treat logistic regression as the main model and the forest as a comparison; the model was not chosen on test AUC. The test AUC order flips between the two cutoffs.
- Recency alone is as good as the fuller models in the top 10%; the models differ mainly in the lowest-risk 10%.
- The base rates differ between the cutoffs (47.8% vs 53.6%); the reason was not tested.
- Individual coefficients are not interpreted, because the features overlap (for example monetary roughly equals frequency times average order value). These are associations, not causes.

## Dashboard

[Interactive version on Tableau Public](https://public.tableau.com/app/profile/krishna.k.m5047/viz/E-CommerceCustomerAnalyticsDashboardUCIOnlineRetailII/CustomerAnalyticsDashboard). The dashboard was rebuilt on the corrected data (cleaned file with the eight rules above, plus the exported tables in `sql/`). The cleaned file is git-ignored, so the workbook cannot be rebuilt from this repository alone.

![Dashboard top: KPI tiles, notes, monthly revenue, revenue quartiles](images/dashboard_top.png)

![Dashboard bottom: cohort retention heatmap and top 10 countries](images/dashboard_bottom.png)

**Two revenue bases are used, and each chart says which.**
- *Gross revenue including guest checkouts* (non-cancelled product rows, returns not netted): the revenue tile (£19,643,862, of which £2,575,279 has no Customer ID), the monthly trend and the countries chart.
- *Identified customers only* (£17,068,583): the revenue-quartile chart.

**What each part shows (observations in this dataset):**
- **Tiles:** 39,519 orders (distinct invoices with at least one product line, cancelled invoices excluded); 3,494 active customers (at least one non-cancelled order on or after 2011-06-09); churn 41.2% (2,446 of 5,940 customers, including 911 whose first purchase came after that date). The 47.8% in Key Findings uses a different base, the 4,941 customers who had bought before the cutoff.
- **Monthly revenue:** the two highest months are Nov 2010 (£1,429,701) and Nov 2011 (£1,452,116). Dec 2011 is a partial month (data to 9 Dec). No cause was tested.
- **Revenue quartiles:** quartile 1 (1,464 of 5,853 customers) accounts for £13,915,673, or 81.5% of identified-customer revenue; the dashed line marks an 80% reference line.
- **Cohort retention heatmap:** 25 monthly cohorts (Dec 2009 to Dec 2011). Colours are capped at 50%, because month 0 is 100% by definition. The Dec 2009 cohort (951 customers) is left-censored and the Dec 2011 cohort is partial.
- **Top 10 countries:** the UK accounts for £16,801,019, or 85.5% of gross revenue; the next country, EIRE, accounts for £623,414.

## Limitations & Caveats

- **Dec 2011 is a partial month** (data through 9 Dec only).
- **The Dec 2009 cohort is left-censored:** it has 951 customers versus 368 in Jan 2010 and 375 in Feb 2010 (441 in Mar 2010), most likely because it includes customers who bought before the data begins. The Dec 2011 cohort (28 customers) is partial.
- **Customers without a Customer ID are excluded from customer-level results:** 22.3% of cleaned rows, and 13.1% of gross product revenue (£2,575,279 of £19,643,862, non-cancelled product rows). In addition, 87 of the 5,940 customers have only cancelled or non-product rows, so they have no gross revenue and are not in the quartile and region files.
- **Four customers are excluded in one comparison:** customers 14646, 14156, 14911 and 16446 (ranks 2, 3, 4 and 8 by revenue). The rule used to select them was not documented. A reproducible check is shown next to it: excluding the top 4 customers by revenue (18102, 14646, 14156, 14911).
- **Revenue is gross:** returns are not netted against revenue.
- **The UK vs non-UK comparison is observational**, and the mean-based result depends on a few very high-revenue customers (see Key Findings).
- **Whole-period revenue quartiles are not predictors of churn:** they include revenue earned after the churn cutoff.
- **Original vs corrected figures:** the original figures were computed in BigQuery; the corrected figures were recomputed locally in DuckDB and pandas.

## Repository Structure

```
├── 01_eda.py                  # exploration of the raw sheets (before cleaning)
├── 02_data_cleaning.ipynb     # cleaning pipeline (8 rules); writes data/online_retail_cleaned.csv
├── sql/                       # exported result tables (CSV) + README with provenance
├── analysis/
│   └── welch_t_test.py        # UK vs non-UK tests (reads the sql/ CSVs)
├── ml/
│   ├── 01_build_features.py   # customer feature table at cutoff 2011-06-09
│   ├── 02_train_models.py     # recency-only baseline, logistic regression, random forest
│   ├── 03_shifted_cutoff.py   # same steps at cutoff 2011-03-09 (stability check)
│   ├── customer_features.csv
│   └── customer_features_shift.csv
├── images/
│   ├── dashboard_top.png      # Tableau Public dashboard: KPIs, monthly revenue, revenue quartiles
│   └── dashboard_bottom.png   # Tableau Public dashboard: cohort retention heatmap, top 10 countries
├── data/                      # git-ignored: raw xlsx, cleaned csv, local exports
└── README.md
```

## Author

Krishna K M - [GitHub](https://github.com/Krishnamadhu325)

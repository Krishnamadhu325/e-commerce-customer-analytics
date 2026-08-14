# E-Commerce Customer Analytics & Retention Insights

End-to-end analytics project on the UCI Online Retail II dataset — raw transactional data cleaned and modeled in Python/BigQuery SQL, tested statistically, and visualized in Tableau Public.

## Problem

A UK-based online retailer (Nov 2009 – Dec 2011 transaction history) has no structured view of customer retention, lifetime value, or churn. The business needs to know: which customers drive revenue, how fast customers churn, and whether international customers behave differently from UK customers — so retention and acquisition spend can be prioritized.

## Data Source

[UCI Machine Learning Repository — Online Retail II](https://archive.ics.uci.edu/dataset/502/online+retail+ii): ~1.05M raw transaction line items across two sheets (2009-2010, 2010-2011), 8 columns (Invoice, StockCode, Description, Quantity, InvoiceDate, Price, Customer ID, Country).

## Tech Stack

- **Python / Pandas** — data cleaning and inventory
- **Google BigQuery (SQL)** — cohort retention, LTV, churn, revenue modeling (window functions: `PARTITION BY`, `LAG()`, `RANK()`, `NTILE()`, `NOT EXISTS`)
- **Python / SciPy** — Welch's t-test for the UK vs. non-UK revenue comparison
- **Tableau Public** — dashboard

## Methodology

1. **Data cleaning** — deduplicated exact-match rows, dropped internal stock write-off and bad-debt entries, flagged (not dropped) non-product codes like postage/discounts, removed internal QA test rows. Final cleaned dataset: 1,049,096 rows.
2. **Cohort retention** — customers grouped by month of first purchase, tracked month-over-month against active status via `DATE_DIFF`.
3. **LTV & Pareto analysis** — customers ranked and split into revenue quartiles via `NTILE(4)`.
4. **Churn** — customers with no non-cancelled order in the 6 months prior to the dataset's last transaction (2011-12-09) flagged as churned.
5. **Quasi-A/B test** — Welch's t-test comparing revenue per customer, UK vs. non-UK, with a documented outlier-sensitivity check (this is observational data, not a randomized experiment, and is reported as such).
6. **Dashboard** — built in Tableau Public from the cleaned dataset plus BigQuery query exports (cohort/LTV/churn tables).

## Key Findings

- **Revenue concentration:** the top revenue quartile of customers (~1,485 customers) drives **81.6%** of total revenue (£14.18M of £17.38M identified-customer revenue).
- **Churn:** **41.2%** of customers (2,446 of 5,940) had no purchase in the 6 months before the dataset's last recorded transaction.
- **UK vs. non-UK spend:** a Welch's t-test found non-UK customers spend significantly more on average (p = 0.044) — but this result is driven almost entirely by 4 high-order wholesale-pattern accounts. Excluding them, the difference is not statistically significant (p = 0.123). Both results are reported for transparency rather than cherry-picking the significant one.
- **Retention:** cohorts show an uptick in retention around months 11–12 post-acquisition, consistent with a holiday-season repeat-purchase effect.

## Dashboard

![Dashboard overview](images/dashboard-overview.png)
![Cohort retention & top countries](images/dashboard-cohort-countries.png)

*Total Revenue includes guest checkouts; customer-level metrics (LTV, Churn, Retention) are scoped to identified customers only — see Limitations.*

## Limitations & Caveats

- **Dec 2011 is a partial month** (data through Dec 9 only) — visible as an annotated point on the revenue trend, not filtered out.
- **Dec 2009 cohort is left-censored** — it's disproportionately large (951 customers vs. ~368-375 in the following months) because it absorbs every identified customer's first qualifying purchase (product, non-cancelled, with a Customer ID) from the start of the dataset. Note this differs slightly from the revenue trend, which begins in Nov 2009 and includes guest and non-product revenue not counted toward cohort assignment — so Nov 2009 shows revenue on the trend chart but has few customers meeting the cohort criteria.
- **~13% of product revenue has no Customer ID** (guest/unidentified checkouts) and is structurally excluded from all customer-level metrics (LTV, cohort retention, churn) — included only in the headline Total Revenue figure.
- **The UK vs. non-UK test is observational**, not a randomized experiment, and its significance is sensitive to 4 outlier wholesale-pattern accounts (see Key Findings).
- Two additional wholesale-pattern outliers (customers 16446, 14911) inflate the LTV Pareto concentration somewhat; not excluded from the headline stat, but noted here for transparency.

## Repository Structure

```
├── 01_eda.py                        # exploratory data inventory
├── 02_data_cleaning.ipby            # cleaning pipeline (Pandas)
├── sql/                             # BigQuery SQL: cohorts, LTV, churn, revenue
├── analysis/                        # Welch's t-test (UK vs non-UK)
├── data/                            # cleaned CSV + BigQuery export CSVs
├── images/                          # dashboard screenshots
└── README.md
```

## Author

Krishna K M — [GitHub](https://github.com/Krishnamadhu325)

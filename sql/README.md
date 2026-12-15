# sql/ - exported result tables

This folder holds five CSV result tables, not SQL scripts. They are the inputs for the Tableau dashboard (being rebuilt) and for `analysis/welch_t_test.py`.

## How the numbers were produced

- The original analysis ran in BigQuery. The original queries were not saved as `.sql` files, so none are included here.
- After the cleaning rules were corrected (see the main README), the tables were checked and, where they changed, regenerated locally in DuckDB on `data/online_retail_cleaned.csv`. Those corrected figures were recomputed in DuckDB, not in BigQuery.
- Status labels: **recovered** = the original query text was found in my earlier work and reproduced the old CSV with 0 mismatches in DuckDB (sorted-set comparison). **reconstructed** = the exact text of the export step was not found, so it was rebuilt and validated against the old CSV with 0 mismatches; it is not claimed as the original.
- Changes needed to run BigQuery SQL in DuckDB: backticks to double quotes, project path dropped, TIMESTAMP and DATE/DATE_TRUNC syntax, DATE_DIFF argument order, Customer ID read as an integer, Invoice read as text.

## Files

| File | Rows | Columns | Status | Notes |
|---|---|---|---|---|
| `customer_churn_status.csv` | 5,940 | customer_id, churn_status | recovered | Original BigQuery export. 2,446 Churned, 3,494 Active. Same query on the corrected data gives identical rows, so the file is unchanged. |
| `retention_summary.csv` | 325 | cohort_month, months_since_acquisition, cohort_size, active_customers, retention_pct | recovered | Original BigQuery export, unchanged on the corrected data (identical rows). |
| `customer_revenue_region.csv` | 5,853 | customer_id, total_revenue, region | recovered | Regenerated in DuckDB on the corrected data with the recovered query. |
| `customer_revenue_quartiles.csv` | 5,853 | customer_id, revenue_quartile | reconstructed | Regenerated in DuckDB on the corrected data. Quartile 1 is the top revenue quartile; sizes 1,464 / 1,463 / 1,463 / 1,463. |
| `revenue_by_region_no_outliers.csv` | 5,849 | customer_id, total_revenue, country, region | reconstructed | Regenerated in DuckDB on the corrected data. Excludes customers 14646, 14156, 14911 and 16446; the rule used to select these four was not documented. |

## Definitions

- **Churn**: no non-cancelled order of any item on or after 2011-06-09 00:00. The 5,940 customers include 911 whose first purchase was after that date; they are Active by construction.
- **Revenue**: gross, Quantity x Price over non-cancelled product rows. Returns are not netted.
- **Region**: UK or Non-UK, from the country with the most line items for that customer. 13 customers have more than one country; none is tied at the top.
- **Cohort and retention**: cohort = month of a customer's first non-cancelled product purchase; retention = a non-cancelled product purchase in that calendar month. December 2011 is a partial month (data ends 2011-12-09).
- **87 customers** appear in the churn file but not in the revenue files, because they have only cancelled or non-product rows (no gross revenue).

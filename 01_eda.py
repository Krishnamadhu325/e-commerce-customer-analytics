import pandas as pd
path = r"D:\Projects\e-commerce-customer-analytics\online_retail_II.xlsx"
df_2009 = pd.read_excel(path, sheet_name="Year 2009-2010")
df_2010 = pd.read_excel(path, sheet_name="Year 2010-2011")

print(df_2009.shape)
print(df_2010.shape)
print(df_2009.dtypes)

print("For Year 2009-2010:")
df_2009.head()
print("Columns in Year 2009-2010 but not in Year 2010-2011:", set(df_2009.columns) - set(df_2010.columns))
print("Columns in Year 2010-2011 but not in Year 2009-2010:", set(df_2010.columns) - set(df_2009.columns))

# Fully duplicate rows (every column identical)
df_2009.duplicated().sum()

print("Fully duplicate rows:", df_2009.duplicated().sum())
print("Duplicate rows (Invoice, StockCode):", df_2009.duplicated(subset=["Invoice", "StockCode"]).sum())

# Negative quantity not flagged as cancellation (worth knowing if this exists)
neg_qty_not_cancelled = df_2009[(df_2009["Quantity"] < 0) & (~df_2009["Invoice"].astype(str).str.startswith("C"))]
print("Negative quantities not flagged as cancellations(len):", len(neg_qty_not_cancelled))
print("Negative quantities not flagged as cancellations:", neg_qty_not_cancelled.head(20))
print("Zero or negative price:", (df_2009["Price"] <= 0).sum(), ", Length:", len(neg_qty_not_cancelled))

print("Invoice Date range:", df_2009["InvoiceDate"].min(), df_2009["InvoiceDate"].max())
print("Invoice Date dtype:", df_2009["InvoiceDate"].dtype)
print("Null Customer IDs:", df_2009["Customer ID"].isnull().sum())
print("Percentage of null Customer IDs:", df_2009["Customer ID"].isnull().mean() * 100)  # percentage
cancelled_2009 = df_2009[df_2009["Invoice"].astype(str).str.startswith("C")]
print("Cancelled Invoices:", len(cancelled_2009), len(cancelled_2009)/len(df_2009)*100)
print("Zero or negative price invoices:", df_2009[df_2009["Price"] <= 0].head(20))
print("Negative price invoices:", (df_2009["Price"] < 0).sum())
print(df_2009[df_2009["Price"] < 0])

print("What are ALL the distinct first-characters of Invoice? (you've only checked for 'C' so far):")
print(df_2009["Invoice"].astype(str).str[0].value_counts())

# Zero-price rows split by whether quantity is positive or negative
zero_price = df_2009[df_2009["Price"] == 0]
print("Zero-price rows split by quantity:")
print(zero_price["Quantity"].apply(lambda x: "positive" if x > 0 else "negative").value_counts())

# Of the positive-quantity zero-price rows, how many have a real Customer ID vs null?
zero_price_pos_qty = zero_price[zero_price["Quantity"] > 0]
print("Positive-quantity zero-price rows with null Customer IDs:")
print(zero_price_pos_qty["Customer ID"].isnull().value_counts())

# Are there non-product StockCodes hiding in the data? (POST, DOT, BANK CHARGES, M, etc.)
print("Non-product StockCodes:")
print(df_2009[df_2009["StockCode"].astype(str).str.len() <= 3]["StockCode"].value_counts())

print("For Year 2010-2011:")
df_2010.head()

print("Columns in Year 2009-2010 but not in Year 2010-2011:", set(df_2009.columns) - set(df_2010.columns))
print("Columns in Year 2010-2011 but not in Year 2009-2010:", set(df_2010.columns) - set(df_2009.columns))

# Fully duplicate rows (every column identical)
df_2010.duplicated().sum()

print("Fully duplicate rows:", df_2010.duplicated().sum())
print("Duplicate rows (Invoice, StockCode):", df_2010.duplicated(subset=["Invoice", "StockCode"]).sum())

# Negative quantity not flagged as cancellation (worth knowing if this exists)
neg_qty_not_cancelled = df_2010[(df_2010["Quantity"] < 0) & (~df_2010["Invoice"].astype(str).str.startswith("C"))]
print("Negative quantities not flagged as cancellations(len):", len(neg_qty_not_cancelled))
print("Negative quantities not flagged as cancellations:", neg_qty_not_cancelled.head(20))
print("Zero or negative price:", (df_2010["Price"] <= 0).sum(), ", Length:", len(neg_qty_not_cancelled))

print("Invoice Date range:", df_2010["InvoiceDate"].min(), df_2010["InvoiceDate"].max())
print("Invoice Date dtype:", df_2010["InvoiceDate"].dtype)
print("Null Customer IDs:", df_2010["Customer ID"].isnull().sum())
print("Percentage of null Customer IDs:", df_2010["Customer ID"].isnull().mean() * 100)  # percentage
cancelled_2010 = df_2010[df_2010["Invoice"].astype(str).str.startswith("C")]
print("Cancelled Invoices:", len(cancelled_2010), len(cancelled_2010)/len(df_2010)*100)
print("Zero or negative price invoices:", df_2010[df_2010["Price"] <= 0].head(20))
print("Negative price invoices:", (df_2010["Price"] < 0).sum())
print(df_2010[df_2010["Price"] < 0])

print("What are ALL the distinct first-characters of Invoice? (you've only checked for 'C' so far):")
print(df_2010["Invoice"].astype(str).str[0].value_counts())

# Zero-price rows split by whether quantity is positive or negative
zero_price = df_2010[df_2010["Price"] == 0]
print("Zero-price rows split by quantity:")
print(zero_price["Quantity"].apply(lambda x: "positive" if x > 0 else "negative").value_counts())

# Of the positive-quantity zero-price rows, how many have a real Customer ID vs null?
zero_price_pos_qty = zero_price[zero_price["Quantity"] > 0]
print("Positive-quantity zero-price rows with null Customer IDs:")
print(zero_price_pos_qty["Customer ID"].isnull().value_counts())

# Are there non-product StockCodes hiding in the data? (POST, DOT, BANK CHARGES, M, etc.)
print("Non-product StockCodes:")
print(df_2010[df_2010["StockCode"].astype(str).str.len() <= 3]["StockCode"].value_counts())

dupes = df_2009[df_2009.duplicated(subset=["Invoice", "StockCode"], keep=False)].sort_values(["Invoice", "StockCode"])
print("Why duplicates exist in 2009:", dupes.head(20))

dupes = df_2010[df_2010.duplicated(subset=["Invoice", "StockCode"], keep=False)].sort_values(["Invoice", "StockCode"])
print("Why duplicates exist in 2010:", dupes.head(20))

full_dupes = df_2009[df_2009.duplicated(keep=False)].sort_values(["Invoice", "StockCode"])
print("Full duplicates in 2009:", full_dupes.head(20))
print("Count of full duplicates in 2009:", len(full_dupes))

full_dupes = df_2010[df_2010.duplicated(keep=False)].sort_values(["Invoice", "StockCode"])
print("Full duplicates in 2010:", full_dupes.head(20))
print("Count of full duplicates in 2010:", len(full_dupes))
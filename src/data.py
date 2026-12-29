import pandas as pd

# codes that are fees, not real products
NOT_PRODUCTS = {"POST", "DOT", "M", "C2", "BANK CHARGES"}


def load_file(file):
    """Read a CSV or Excel file (all sheets)."""
    if file.name.lower().endswith(".csv"):
        return pd.read_csv(file, sep=None, engine="python", encoding_errors="replace")
    sheets = pd.read_excel(file, sheet_name=None)
    return pd.concat(sheets.values(), ignore_index=True)


def guess_column(columns, keywords):
    """Return the position of the first column whose name matches a keyword."""
    for word in keywords:
        for i, col in enumerate(columns):
            if word in str(col).lower():
                return i
    return 0


def clean(df, date_col, product_col, qty_col):
    df = df.drop_duplicates()
    data = df[[date_col, product_col, qty_col]].copy()
    data.columns = ["date", "product", "quantity"]
    data["date"] = pd.to_datetime(data["date"], errors="coerce")
    data["quantity"] = pd.to_numeric(data["quantity"], errors="coerce")
    data = data.dropna()
    data["product"] = data["product"].astype(str)
    data = data[data["quantity"] > 0]  # removes returns and cancellations
    return data[~data["product"].isin(NOT_PRODUCTS)]


def weekly_sales(data, product):
    """Weekly total for one product. Weeks without sales are 0."""
    last_date = data["date"].max().normalize()
    one = data[data["product"] == product]
    weekly = one.set_index("date")["quantity"].resample("W-SUN").sum()
    end = data["date"].max().to_period("W-SUN").end_time.normalize()
    weekly = weekly.reindex(pd.date_range(weekly.index.min(), end, freq="W-SUN"), fill_value=0)
    if last_date < end:  # the last week is incomplete
        weekly = weekly.iloc[:-1]
    return weekly

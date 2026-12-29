import pandas as pd
import streamlit as st

from src.data import load_file, guess_column, clean, weekly_sales
from src.forecast import compare_models, forecast

st.set_page_config(page_title="SmartStock", page_icon="📈", layout="wide")
st.markdown("""<style>
.stApp {background:#f5f4fd; color:#1f1b4d}
[data-testid="stSidebar"] {background:#211c52}
[data-testid="stSidebar"] * {color:white}
.banner {background:#ddd8ff; border-radius:16px; padding:28px; margin-bottom:16px}
.card {border-radius:14px; padding:18px; color:#1f1b4d}
.card b {font-size:28px; display:block}
</style>""", unsafe_allow_html=True)


def card(column, title, value, color):
    column.markdown(f'<div class="card" style="background:{color}">{title}<b>{value}</b></div>',
                    unsafe_allow_html=True)


def quality_report(df, date_col, product_col, qty_col):
    qty = pd.to_numeric(df[qty_col], errors="coerce")
    dates = pd.to_datetime(df[date_col], errors="coerce")
    checks = {
        "Total rows": len(df),
        "Columns": df.shape[1],
        "Products": df[product_col].nunique(),
        "Missing values (selected columns)": int(df[[date_col, product_col, qty_col]].isna().sum().sum()),
        "Duplicate rows": int(df.duplicated().sum()),
        "Invalid dates": int((dates.isna() & df[date_col].notna()).sum()),
        "Returns or zero quantity": int((qty <= 0).sum()),
    }
    return pd.DataFrame({"Check": list(checks), "Result": list(checks.values())})


def trend(series):
    """Compare the last 4 weeks with the 4 weeks before."""
    last, before = series.iloc[-4:].sum(), series.iloc[-8:-4].sum()
    if last > before * 1.1:
        return "Increasing"
    if last < before * 0.9:
        return "Decreasing"
    return "Stable"


st.sidebar.title("📈 SmartStock")
page = st.sidebar.radio("Menu", ["Dashboard", "Upload Data", "Forecasting"])
data = st.session_state.get("data")  # kept while changing pages

if page == "Upload Data":
    st.header("Upload Data")
    file = st.file_uploader("Sales file", type=["csv", "xlsx"])
    if file:
        df = st.cache_data(load_file)(file)
        st.dataframe(df.head())
        cols = list(df.columns)
        date_col = st.selectbox("Date column", cols, guess_column(cols, ["date"]))
        product_col = st.selectbox("Product column", cols,
                                   guess_column(cols, ["stockcode", "product", "item", "sku"]))
        qty_col = st.selectbox("Quantity column", cols,
                               guess_column(cols, ["quantity", "qty", "units", "sales"]))
        if st.button("Load data", type="primary"):
            if len({date_col, product_col, qty_col}) < 3:
                st.error("Choose three different columns.")
            else:
                result = clean(df, date_col, product_col, qty_col)
                if result.empty:
                    st.error("No valid rows. Check the selected columns.")
                else:
                    st.session_state["data"] = result
                    st.session_state["report"] = quality_report(df, date_col, product_col, qty_col)
                    st.success("Data loaded successfully! Open Dashboard or Forecasting.")

    if "report" in st.session_state:
        st.subheader("Data Quality Report")
        st.dataframe(st.session_state["report"], hide_index=True)

elif data is None:
    st.markdown('<div class="banner"><h1>Welcome to SmartStock!</h1>'
                'Your smart solution for sales forecasting.</div>', unsafe_allow_html=True)
    st.info("Start with the Upload Data page.")

elif page == "Dashboard":
    st.markdown('<div class="banner"><h1>Welcome to SmartStock!</h1>'
                'Your smart solution for sales forecasting.</div>', unsafe_allow_html=True)
    c1, c2, c3, c4 = st.columns(4)
    card(c1, "Units sold", f"{data['quantity'].sum():,.0f}", "#ece7ff")
    card(c2, "Products", f"{data['product'].nunique():,}", "#dff5ea")
    card(c3, "Period", f"{data['date'].min():%Y} - {data['date'].max():%Y}", "#e3edff")
    card(c4, "Forecast", "4 Weeks", "#ffeddc")

    left, right = st.columns([2, 1])
    left.subheader("Weekly sales (all products)")
    total = data.set_index("date")["quantity"].resample("W-SUN").sum()
    left.line_chart(total, color="#5b3fd6")
    right.subheader("Top products")
    top = data.groupby("product")["quantity"].sum().nlargest(5)
    for name, value in top.items():
        right.progress(float(value / top.iloc[0]), text=f"{name}: {value:,.0f}")

else:
    st.header("Forecasting")
    products = data.groupby("product")["quantity"].sum().sort_values(ascending=False).index
    product = st.selectbox("Product", products)
    series = weekly_sales(data, product)
    if len(series) < 20:
        st.warning("At least 20 weeks of history are needed.")
    else:
        scores = compare_models(series)
        best = scores.loc[0, "model"]
        prediction = forecast(series, best)
        st.success(f"Best model: {best}")
        st.info(f"Sales trend: {trend(series)}")
        st.line_chart(pd.DataFrame({"history": series, "forecast": prediction}))
        st.dataframe(prediction)
        st.dataframe(scores)

    st.subheader("All products")
    if st.button("Forecast all products", type="primary"):
        rows = []
        bar = st.progress(0.0)
        for i, name in enumerate(products):
            s = weekly_sales(data, name)
            if len(s) >= 20:
                best_name = compare_models(s).loc[0, "model"]
                p = forecast(s, best_name)
                row = {"product": name, "model": best_name}
                row.update({str(d.date()): v for d, v in p.items()})
                row["total_4_weeks"] = p.sum()
                row["trend"] = trend(s)
                rows.append(row)
            bar.progress((i + 1) / len(products))
        result = pd.DataFrame(rows)
        if result.empty:
            st.warning("No product has at least 20 weeks of history.")
        else:
            # demand level is relative to the other products
            rank = result["total_4_weeks"].rank(pct=True)
            result["demand"] = "Low"
            result.loc[rank > 1/3, "demand"] = "Medium"
            result.loc[rank > 2/3, "demand"] = "High"
            st.dataframe(result)
            st.download_button("Download CSV", result.to_csv(index=False),
                               "forecast_all.csv", "text/csv")
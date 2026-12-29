# SmartStock

SmartStock is a web application built with **Streamlit** for weekly product sales forecasting and basic demand analysis.

## Features

- **Upload Data**: Upload CSV or Excel (`.xlsx`, all sheets) sales files with automatic column detection (`date`, `product`, `quantity`) and a **Data Quality Report** (missing values, duplicates, invalid dates, returns/zero quantities).
- **Dashboard**: Summary metrics (total units sold, number of products, period, forecast horizon), overall weekly sales chart, and top 5 products.
- **Forecasting**:
  - Compares 3 forecasting models per product on the last 4 weeks using **MAE** and **RMSE**:
    - **Moving Average** (4-week average)
    - **Exponential Smoothing** (Holt-Winters with damped additive trend)
    - **Random Forest Regressor** (recursive forecasting with 4 weekly lags)
  - Automatically selects the model with the lowest MAE and predicts the next **4 weeks**.
  - Detects recent sales trend (**Increasing**, **Decreasing**, or **Stable**).
  - Supports forecasting all eligible products (≥ 20 weeks of history), assigning relative demand levels (**Low**, **Medium**, **High**), and exporting results as `forecast_all.csv`.

## Dataset

The dataset is not included in this repository due to its file size. You can download it from Kaggle:

- **Online Retail II (UCI)**: https://www.kaggle.com/datasets/mashlyn/online-retail-ii-uci

## Project Structure

```text
SmartStock/
├── app.py                  # Streamlit application (GUI)
├── src/
│   ├── __init__.py
│   ├── data.py             # File loading, cleaning, and weekly aggregation
│   └── forecast.py         # Forecasting models, evaluation, and prediction
├── notebooks/
│   └── Untitled.ipynb      # Exploratory notebook and model testing
├── requirements.txt        # Python dependencies
├── README.md
└── .gitignore
```

## How to Run Locally

1. Install the required packages:
   ```bash
   pip install -r requirements.txt
   ```
2. Launch the Streamlit app:
   ```bash
   streamlit run app.py
   ```
3. Open the **Upload Data** page in the app and upload the downloaded dataset (CSV or XLSX).

## Report

The PDF report describing the algorithms and graphical user interfaces is included in this repository.

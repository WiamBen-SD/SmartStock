# SmartStock

A Streamlit web application for weekly sales forecasting. Upload a CSV or Excel sales file and estimate the quantity of each product over the next four weeks.

**Author:** Wiam Benmazouz

## Features

- Upload CSV or Excel files and choose the date, product and quantity columns
- Data Quality Report: missing values, duplicates, invalid dates and returns
- Dashboard: units sold, number of products, weekly sales and top 5 products
- Comparison of three models using MAE and RMSE, with automatic selection by lowest MAE
- Four-week forecast for one product or all products
- Sales trend (Increasing, Decreasing, Stable) and demand level (Low, Medium, High)
- CSV download of all forecasts

## Models

- Moving Average (last 4 weeks)
- Exponential Smoothing (damped trend)
- Random Forest (4 previous weeks as inputs)

## How to Run

```bash
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

Open **Upload Data**, choose your file and click **Load data**.

## Dataset

[Online Retail II (UCI)](https://www.kaggle.com/datasets/mashlyn/online-retail-ii-uci). The data files are not included in this repository.

## Project Structure

```text
SmartStock/
├── app.py                  # user interface
├── src/
│   ├── __init__.py
│   ├── data.py             # loading, cleaning, weekly aggregation
│   └── forecast.py         # models, evaluation, forecast
├── notebooks/
│   └── exploration.ipynb   # data exploration and model testing
├── requirements.txt
├── SmartStock_Report.pdf
├── README.md
└── .gitignore
```

## Limitations

- A product needs at least 20 weeks of history
- Holidays, seasons and promotions are not modelled
- Models are tested on a single 4-week period
- Forecasting all products is slow on large files

## Report

See [report.pdf](SmartStock_Report.pdf).

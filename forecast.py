import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from statsmodels.tsa.holtwinters import ExponentialSmoothing

HORIZON = 4  # weeks to forecast
LAGS = 4     # past weeks used by Random Forest


def moving_average(history, horizon):
    return np.repeat(history[-4:].mean(), horizon)


def exponential_smoothing(history, horizon):
    model = ExponentialSmoothing(history, trend="add", damped_trend=True,
                                 initialization_method="estimated").fit()
    return model.forecast(horizon)


def random_forest(history, horizon):
    X = [history[i - LAGS:i] for i in range(LAGS, len(history))]
    y = history[LAGS:]
    model = RandomForestRegressor(n_estimators=100, random_state=42).fit(X, y)
    values = list(history)
    for _ in range(horizon):  # each prediction feeds the next one
        values.append(model.predict([values[-LAGS:]])[0])
    return np.array(values[-horizon:])


MODELS = {
    "Moving Average": moving_average,
    "Exponential Smoothing": exponential_smoothing,
    "Random Forest": random_forest,
}


def compare_models(series):
    """Train on the past, test on the last 4 weeks."""
    values = series.to_numpy(dtype=float)
    train, test = values[:-HORIZON], values[-HORIZON:]
    rows = []
    for name, model in MODELS.items():
        error = test - model(train, HORIZON)
        rows.append({"model": name,
                     "MAE": np.abs(error).mean(),
                     "RMSE": np.sqrt((error ** 2).mean())})
    return pd.DataFrame(rows).sort_values("MAE").reset_index(drop=True)


def forecast(series, model_name):
    values = series.to_numpy(dtype=float)
    result = MODELS[model_name](values, HORIZON).clip(min=0)  # no negative sales
    dates = pd.date_range(series.index[-1], periods=HORIZON + 1, freq="W-SUN")[1:]
    return pd.Series(result.round(), index=dates, name="forecast")

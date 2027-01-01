"""R14: forecast models. Each takes a training Series and a horizon, returns a Series."""
import pandas as pd
from statsmodels.tsa.statespace.sarimax import SARIMAX

SEASONAL_PERIOD = {"ED": 168, "ICU": 7}  # one week: 168 hours for ED, 7 days for ICU
FREQ = {"ED": "h", "ICU": "D"}           # one row = 1 hour for ED, 1 day for ICU


def arima_forecast(train: pd.Series, horizon: int, unit: str) -> pd.Series:
    """Seasonal ARIMA. Needs a time index; returns `horizon` future values, never below 0."""
    train = train.asfreq(FREQ[unit])
    model = SARIMAX(
        train,
        order=(1, 0, 1),
        seasonal_order=(1, 0, 0, SEASONAL_PERIOD[unit]),
        enforce_stationarity=False,
        enforce_invertibility=False,
    )
    result = model.fit(disp=False)
    return result.forecast(steps=horizon).clip(lower=0)
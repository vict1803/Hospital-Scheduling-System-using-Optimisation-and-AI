"""R14: forecast and compare against the seasonal-naive baseline."""
import pandas as pd
HOLDOUT_FRACTION = 0.2  # final 20% used for the baseline comparison

def seasonal_naive(series: pd.Series, unit: str) -> pd.Series:
    """Simple baseline forecast. ED: same hour 168h earlier. ICU: same weekday 7 days earlier."""
    lag = 168 if unit == "ED" else 7
    return series.shift(lag)

def mae(actual: pd.Series, predicted: pd.Series) -> float:
    both = pd.concat([actual, predicted], axis=1).dropna()
    return float((both.iloc[:, 0] - both.iloc[:, 1]).abs().mean())

def split_holdout(series: pd.Series):
    cut = int(len(series) * (1 - HOLDOUT_FRACTION))
    return series.iloc[:cut], series.iloc[cut:]

def train_model(train: pd.Series, unit: str):
    """TODO: your real model (e.g. Holt-Winters / gradient boosting)."""
    raise NotImplementedError

def run_forecast(series: pd.Series, unit: str, horizon: int) -> dict:
    """Return {'forecast': Series, 'model_mae': float, 'baseline_mae': float, 'beats_baseline': bool}."""
    raise NotImplementedError

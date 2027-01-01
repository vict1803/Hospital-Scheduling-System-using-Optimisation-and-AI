"""R14: read an uploaded ED/ICU CSV, validate it, clean it."""
import pandas as pd
MAX_FILL_GAP_HOURS = 24     # gaps <= 24h filled with zero, > 24h flagged
MIN_HISTORY_HOURS = 24 * 28  # TBC

class UploadError(ValueError):
    """Raised with a clear message the UI can show."""

ED_COLUMNS = ["timestamp", "arrivals"]
ICU_COLUMNS = ["date", "census"]

def _step(unit: str) -> pd.Timedelta:
    """One row = 1 hour for ED, 1 day for ICU."""
    return pd.Timedelta(hours = 1) if unit == "ED" else pd.Timedelta(days = 1)

def read_upload(file, unit: str) -> pd.DataFrame:
    """unit is 'ED' or 'ICU'. Reject wrong type, missing columns, non-numeric, negatives, empty.
    Returns a DataFrame with columns ['time', 'value']."""
    if unit not in ("ED", "ICU"):
        raise UploadError("Unit must be ED or ICU")
    cols = ED_COLUMNS if unit == "ED" else ICU_COLUMNS
    try:
        df = pd.read_csv(file)
    except Exception:
        raise UploadError("File is not a readable CSV")
    if df.empty:
        raise UploadError("File has no rows")
    if not set(cols.issubset(df.columns)):
        raise UploadError(f"Missing columns, expected {cols}")
    df = df[cols].copy()
    df.columns = ["time", "value"]
    try:
        df["time"] = pd.to_datetime(df["time"])
    except Exception:
        raise UploadError("Time column has invalid dates")
    df["value"] = pd.to_numeric(df["value"], errors = "coerce")
    if df["value"].isna().any():
        raise UploadError("Value column has non-numeric entries")
    if (df["value"] < 0).any():
        raise UploadError("Values cannot be negative")
    return df

def clean(df: pd.DataFrame, unit: str) -> tuple[pd.DataFrame, list[str]]:
    """Drop duplicates, fill gaps <= MAX_FILL_GAP_HOURS with zero, flag longer gaps.
    Returns (clean_df, warnings). Gaps longer than the limit stay empty (NaN)."""
    step = _step(unit)
    warnings = []

    before = len(df)
    df = df.drop_duplicates(subset="time", keep="first").sort_values("time")  # TBC: conflicting duplicates keep the first
    if len(df) < before:
        warnings.append(f"Removed {before - len(df)} duplicate rows")

    s = df.set_index("time")["value"]
    s = s.reindex(pd.date_range(s.index.min(), s.index.max(), freq=step))

    missing = s.isna()
    run_id = (~missing).cumsum()  # rows in the same missing stretch share one number
    limit = pd.Timedelta(hours=MAX_FILL_GAP_HOURS)
    for _, run in s[missing].groupby(run_id[missing]):
        length = len(run) * step
        if length <= limit:
            s.loc[run.index] = 0
        else:
            warnings.append(f"Gap of {length} starting {run.index[0]} was not filled")

    out = s.rename_axis("time").reset_index(name="value")
    return out, warnings

def check_history(df: pd.DataFrame, unit: str) -> None:
    """Raise UploadError if there is less than MIN_HISTORY_HOURS (TBC)."""
    span = df["time"].max() - df["time"].min() + _step(unit)
    if span < pd.Timedelta(hours=MIN_HISTORY_HOURS):
        raise UploadError(f"At least {MIN_HISTORY_HOURS} hours of history are required")

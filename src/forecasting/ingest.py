"""R14: read an uploaded ED/ICU CSV, validate it, clean it."""
import pandas as pd
MAX_FILL_GAP_HOURS = 24     # gaps <= 24h filled with zero, > 24h flagged
MIN_HISTORY_HOURS = 24 * 28  # TBC

class UploadError(ValueError):
    """Raised with a clear message the UI can show."""

ED_COLUMNS = ["timestamp", "arrivals"]
ICU_COLUMNS = ["date", "census"]

def read_upload(file, unit: str) -> pd.DataFrame:
    """unit is 'ED' or 'ICU'. Reject wrong type, missing columns, non-numeric, negatives, empty."""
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
    Returns (clean_df, warnings)."""
    raise NotImplementedError

def check_history(df: pd.DataFrame, unit: str) -> None:
    """Raise UploadError if there is less than MIN_HISTORY_HOURS (TBC)."""
    raise NotImplementedError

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
    raise NotImplementedError

def clean(df: pd.DataFrame, unit: str) -> tuple[pd.DataFrame, list[str]]:
    """Drop duplicates, fill gaps <= MAX_FILL_GAP_HOURS with zero, flag longer gaps.
    Returns (clean_df, warnings)."""
    raise NotImplementedError

def check_history(df: pd.DataFrame, unit: str) -> None:
    """Raise UploadError if there is less than MIN_HISTORY_HOURS (TBC)."""
    raise NotImplementedError

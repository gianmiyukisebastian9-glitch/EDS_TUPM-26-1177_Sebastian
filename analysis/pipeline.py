import os
import numpy as np
import pandas as pd

COLUMNS = ["center", "left", "right", "steering", "throttle", "brake", "speed"]


def load_data(path):
    """Stage 1: read the CSV and check it."""
    if not os.path.exists(path):
        raise FileNotFoundError(f"Data file not found: {path}")
    df = pd.read_csv(path, names=COLUMNS)
    if df.empty:
        raise ValueError("The data file is empty.")
    return df


def standardize(df):
    """Stage 2: convert numbers and build the timestamp."""
    df = df.copy()
    df["steering"] = pd.to_numeric(df["steering"], errors="coerce")
    df["speed"] = pd.to_numeric(df["speed"], errors="coerce")
    text = df["center"].str.extract(r"center_(\d{4}_\d{2}_\d{2}_\d{2}_\d{2}_\d{2}_\d+)")[0]
    df["time"] = pd.to_datetime(text, format="%Y_%m_%d_%H_%M_%S_%f", errors="coerce")
    df["elapsed_s"] = (df["time"] - df["time"].min()).dt.total_seconds()
    failures = {
        "steering": int(df["steering"].isna().sum()),
        "speed": int(df["speed"].isna().sum()),
        "time": int(df["time"].isna().sum()),
    }
    return df, failures


def filter_data(df, start_s=20, end_s=220):
    """Stage 3: keep only the drive between start_s and end_s seconds."""
    filtered = df[(df["elapsed_s"] >= start_s) & (df["elapsed_s"] <= end_s)].copy()
    if filtered.empty:
        raise ValueError("The filter removed all rows.")
    return filtered


def clean_data(df):
    """Stage 4: remove missing values, duplicates and invalid values."""
    summary = {"rows_before_cleaning": len(df)}
    df = df.dropna(subset=["steering", "speed", "elapsed_s"])
    summary["rows_after_dropping_missing"] = len(df)
    df = df.drop_duplicates(subset=["center", "steering", "speed"])
    summary["rows_after_dropping_duplicates"] = len(df)
    invalid = (df["speed"] < 0) | (df["steering"].abs() > 1)
    summary["invalid_rows_removed"] = int(invalid.sum())
    df = df[~invalid].copy()
    summary["final_rows"] = len(df)
    if len(df) < 3:
        raise ValueError("Not enough data left after cleaning.")
    return df, summary


def _pearson(x, y):
    """Pearson correlation, or None if a variable is constant."""
    if np.std(x) == 0 or np.std(y) == 0:
        return None
    return float(np.corrcoef(x, y)[0, 1])


def _describe(series):
    """Statistics for one variable (sample: ddof=1)."""
    x = series.to_numpy()
    q1, q3 = np.percentile(x, [25, 75])
    iqr = q3 - q1
    low, high = q1 - 1.5 * iqr, q3 + 1.5 * iqr
    return {
        "count": len(x),
        "mean": float(np.mean(x)),
        "median": float(np.median(x)),
        "std": float(np.std(x, ddof=1)),
        "variance": float(np.var(x, ddof=1)),
        "skewness": float(series.skew()),
        "range": float(np.max(x) - np.min(x)),
        "iqr": float(iqr),
        "outliers_iqr": int(((x < low) | (x > high)).sum()),
    }


def analyze(df):
    """Stage 5: statistics, correlation and left-vs-right comparison."""
    results = {
        "steering": _describe(df["steering"]),
        "speed": _describe(df["speed"]),
        "correlation_steering_speed": _pearson(df["steering"].to_numpy(), df["speed"].to_numpy()),
        "correlation_abs_steering_speed": _pearson(df["steering"].abs().to_numpy(), df["speed"].to_numpy()),
    }
    left = df[df["steering"] < 0]["speed"]
    right = df[df["steering"] > 0]["speed"]
    if len(left) < 2 or len(right) < 2:
        raise ValueError("Not enough observations in the left or right group.")
    results["group_left"] = _describe(left)
    results["group_right"] = _describe(right)
    return results
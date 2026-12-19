"""Vectorized numerical analysis using NumPy."""
from pathlib import Path
import numpy as np
import pandas as pd


def calculate_year_over_year_change(frame: pd.DataFrame, group_column: str, value_column: str) -> pd.DataFrame:
    """Return year-over-year absolute and percentage changes by group.

    NumPy arrays and boolean masks are used to calculate changes in one
    vectorized operation. A zero prior-year value yields NaN percentage change.
    """
    required = {"Year", group_column, value_column}
    missing = required - set(frame.columns)
    if missing:
        raise ValueError(f"Missing required columns: {sorted(missing)}")
    data = frame.sort_values([group_column, "Year"]).copy()
    previous = data.groupby(group_column)[value_column].shift(1).to_numpy(dtype=float)
    current = data[value_column].to_numpy(dtype=float)
    absolute = current - previous
    percent = np.full(current.shape, np.nan, dtype=float)
    valid = np.isfinite(previous) & (previous != 0) & np.isfinite(current)
    np.divide(absolute * 100.0, previous, out=percent, where=valid)
    data["Previous year value"] = previous
    data["Absolute change"] = np.where(np.isfinite(previous), absolute, np.nan)
    data["Percent change"] = percent
    return data


def run_numpy_analysis(practitioners: pd.DataFrame, hospitals: pd.DataFrame, output_dir: str | Path):
    """Export NumPy-derived year-over-year metrics for both resource series."""
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    p = (practitioners.groupby(["Year", "Medical Practitioners"], as_index=False)["Count"].sum()
         .rename(columns={"Medical Practitioners": "Group", "Count": "Value"}))
    h = (hospitals[hospitals.Type.isin(["Government", "Private"])]
         .groupby(["Year", "Type"], as_index=False)["Count"].sum()
         .rename(columns={"Type": "Group", "Count": "Value"}))
    p["Dataset"] = "Medical practitioners"
    h["Dataset"] = "Regulated hospitals"
    combined = pd.concat([p, h], ignore_index=True)
    result = calculate_year_over_year_change(combined, "Group", "Value")
    result.to_csv(output_dir / "numpy_year_over_year_changes.csv", index=False)
    return result

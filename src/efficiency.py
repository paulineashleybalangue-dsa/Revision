"""Reproducible timing comparison for vectorized and loop-based aggregation."""
from pathlib import Path
import time
import numpy as np
import pandas as pd


def benchmark_aggregation(repeats: int = 5, rows: int = 100_000, seed: int = 4153, output_dir=None):
    """Compare pandas/NumPy vectorized grouped sum with a Python loop baseline."""
    if repeats < 1 or rows < 1:
        raise ValueError("repeats and rows must be positive integers")
    rng = np.random.default_rng(seed)
    frame = pd.DataFrame({"group": rng.integers(0, 20, rows), "value": rng.integers(1, 1000, rows)})
    expected = frame.groupby("group")["value"].sum().sort_index()
    vector_times, loop_times = [], []
    for _ in range(repeats):
        start = time.perf_counter()
        actual = frame.groupby("group")["value"].sum().sort_index()
        vector_times.append(time.perf_counter() - start)
        start = time.perf_counter()
        totals = {}
        for group, value in zip(frame["group"].to_numpy(), frame["value"].to_numpy()):
            totals[group] = totals.get(group, 0) + value
        loop_result = pd.Series(totals).sort_index()
        loop_result.index.name = "group"
        loop_result.name = "value"
        loop_times.append(time.perf_counter() - start)
    pd.testing.assert_series_equal(actual, expected)
    pd.testing.assert_series_equal(loop_result, expected)
    result = pd.DataFrame([
        {"Method": "Vectorized pandas groupby", "Rows": rows, "Repeats": repeats,
         "Mean seconds": float(np.mean(vector_times)), "SD seconds": float(np.std(vector_times, ddof=1)) if repeats > 1 else 0.0},
        {"Method": "Python row loop", "Rows": rows, "Repeats": repeats,
         "Mean seconds": float(np.mean(loop_times)), "SD seconds": float(np.std(loop_times, ddof=1)) if repeats > 1 else 0.0},
    ])
    if output_dir is not None:
        path = Path(output_dir); path.mkdir(parents=True, exist_ok=True)
        result.to_csv(path / "efficiency_benchmark.csv", index=False)
    return result

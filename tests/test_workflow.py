"""Automated tests for core data workflow, edge cases, and generated outputs."""
from pathlib import Path
import subprocess
import sys
import pandas as pd
import pytest
from src.numerical import calculate_year_over_year_change
from src.integration import integrate
from src.acquisition import acquire
from src.efficiency import benchmark_aggregation
from src.viz import create_visualizations


def test_missing_acquisition_file_raises(tmp_path):
    """Missing source inputs must fail explicitly rather than silently continue."""
    raw = tmp_path / "raw"; raw.mkdir()
    with pytest.raises(FileNotFoundError, match="Required raw dataset"):
        acquire(raw, tmp_path / "acquired")


def test_numpy_yoy_calculation_and_zero_guard():
    """Vectorized percentage change should handle first rows and zero denominators."""
    frame = pd.DataFrame({"Year": [2020, 2021, 2022], "Type": ["Gov"]*3, "Count": [0, 10, 15]})
    result = calculate_year_over_year_change(frame, "Type", "Count")
    assert pd.isna(result.loc[0, "Percent change"])
    assert pd.isna(result.loc[1, "Percent change"])
    assert result.loc[2, "Percent change"] == 50.0


def test_numpy_rejects_missing_columns():
    """A malformed analysis frame must raise a clear schema error."""
    with pytest.raises(ValueError, match="Missing required columns"):
        calculate_year_over_year_change(pd.DataFrame({"Year": [2020]}), "Type", "Count")


def test_integration_joins_region_year_and_reports_unmatched(tmp_path):
    """Regional integration aligns distinct measures on normalized Region-Year keys."""
    p = pd.DataFrame({
        "Year": [2020, 2020, 2021],
        "Region": ["NCR", "NCR", "NCR"],
        "Count": [100, 20, 130],
    })
    h = pd.DataFrame({
        "Year": [2020, 2021, 2022],
        "Region": ["NCR - National Capital Region", "Cordillera Administrative Region", "NCR - National Capital Region"],
        "Type": ["Government", "Government", "Private"],
        "Count": [48, 50, 60],
    })
    _, _, merged = integrate(p, h, tmp_path)
    assert len(merged) == 4
    matched = merged.loc[merged["_merge"] == "both"]
    assert len(matched) == 1
    assert matched.iloc[0]["Government practitioner category counts (sum)"] == 120
    assert matched.iloc[0]["Government hospitals"] == 48
    checks = pd.read_csv(tmp_path / "integration_checks.csv")
    assert checks.loc[checks.Check == "Integration grain", "Value"].iloc[0] == "Region-Year"
    assert int(checks.loc[checks.Check == "Matched Region-Year keys", "Value"].iloc[0]) == 1


def test_integration_aggregates_professional_categories_before_join(tmp_path):
    """Multiple practitioner categories in a region-year become one join row."""
    p = pd.DataFrame({
        "Year": [2020, 2020, 2020],
        "Region": ["NCR", "NCR", "NCR"],
        "Count": [5, 6, 9],
    })
    h = pd.DataFrame({
        "Year": [2020, 2020],
        "Region": ["NCR - National Capital Region"] * 2,
        "Type": ["Government", "Private"],
        "Count": [2, 3],
    })
    _, _, merged = integrate(p, h, tmp_path)
    matched = merged.loc[merged["_merge"] == "both"]
    assert len(matched) == 1
    assert matched.iloc[0]["Government practitioner category counts (sum)"] == 20
    assert matched.iloc[0]["Government hospitals"] == 2
    assert matched.iloc[0]["Private hospitals"] == 3


def test_efficiency_benchmark_verifies_equal_results(tmp_path):
    """Both benchmark implementations must agree before timing is reported."""
    result = benchmark_aggregation(repeats=2, rows=1000, output_dir=tmp_path)
    assert set(result.Method) == {"Vectorized pandas groupby", "Python row loop"}
    assert (result["Mean seconds"] >= 0).all()
    assert (tmp_path / "efficiency_benchmark.csv").exists()


def test_complete_workflow():
    """The complete source-to-output workflow must finish with passing validation."""
    root = Path(__file__).resolve().parents[1]
    result = subprocess.run([sys.executable, str(root / "main.py")], cwd=root, capture_output=True, text=True)
    assert result.returncode == 0, result.stdout + result.stderr
    assert "Validation status: PASS" in result.stdout
    assert "WORKFLOW COMPLETED SUCCESSFULLY" in result.stdout
    assert (root / "outputs/integrated/integrated_annual_healthcare_resources.csv").exists()
    assert (root / "outputs/reports/numpy_year_over_year_changes.csv").exists()
    assert (root / "outputs/benchmarks/efficiency_benchmark.csv").exists()


def test_visualization_outputs(tmp_path):
    """All eight existing figures should be reproducibly generated."""
    practitioners = pd.DataFrame({"Year": [2020, 2021, 2020, 2021], "Medical Practitioners": ["Doctors", "Doctors", "Nurses", "Nurses"], "Region": ["NCR", "NCR", "CAR", "CAR"], "Count": [100, 120, 200, 230]})
    hospitals = pd.DataFrame({"Year": [2020, 2021]*4, "Type": ["Government"]*4+["Private"]*4, "Region": ["NCR", "NCR", "CAR", "CAR"]*2, "Count": [50,55,30,35,20,25,10,15]})
    pstats = pd.DataFrame({"Year": [2020,2021,2020,2021], "Medical Practitioners": ["Doctors","Doctors","Nurses","Nurses"], "Total": [100,120,200,230]})
    hstats = pd.DataFrame({"Year": [2020,2021,2020,2021], "Type": ["Government","Government","Private","Private"], "Total": [50,55,30,35]})
    regional = pd.DataFrame({"Year": [2021]*4, "Type": ["Government","Private"]*2, "Region": ["NCR","NCR","CAR","CAR"], "Count": [10,8,5,4]})
    summary = pd.DataFrame({"Sector": ["Government","Private"], "Percent change": [10.0,16.67]})
    files = create_visualizations(practitioners, hospitals, pstats, hstats, regional, summary, tmp_path)
    assert len(files) == 8
    assert all(Path(file).exists() and Path(file).stat().st_size > 0 for file in files)

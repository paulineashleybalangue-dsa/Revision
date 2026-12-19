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


def test_integration_joins_overlapping_years_and_reports_unmatched(tmp_path):
    """Annual integration should be one-to-one and disclose unmatched coverage."""
    p = pd.DataFrame({"Year": [2019, 2020, 2021], "Count": [100, 110, 120]})
    h = pd.DataFrame({"Year": [2020, 2020, 2021, 2021, 2022, 2022],
                      "Type": ["Government", "Private"]*3, "Count": [10, 5, 11, 6, 12, 7]})
    _, _, merged = integrate(p, h, tmp_path)
    assert merged.Year.tolist() == [2020, 2021]
    checks = pd.read_csv(tmp_path / "integration_checks.csv")
    assert "2019" in str(checks.loc[checks.Check == "Practitioner-only years", "Value"].iloc[0])
    assert "2022" in str(checks.loc[checks.Check == "Hospital-only years", "Value"].iloc[0])


def test_integration_rejects_duplicate_year_aggregation_key(tmp_path):
    """Input aggregation should still yield unique annual rows."""
    p = pd.DataFrame({"Year": [2020, 2020], "Count": [5, 6]})
    h = pd.DataFrame({"Year": [2020, 2020], "Type": ["Government", "Private"], "Count": [2, 3]})
    _, _, merged = integrate(p, h, tmp_path)
    assert len(merged) == 1 and merged.iloc[0]["Practitioner category counts (sum)"] == 11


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

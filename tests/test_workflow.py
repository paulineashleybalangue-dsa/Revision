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
from src.cleaning import _num, parse_practitioners, parse_hospitals
from src.validation import validate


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


# Invalid-data tests: malformed source values and structurally invalid records.

@pytest.mark.parametrize("value", ["abc", "12x", "1.2.3", "Infinity"])
def test_numeric_parser_rejects_non_numeric_values(value):
    """Non-numeric source cells must not be silently converted into counts."""
    with pytest.raises((ValueError, OverflowError)):
        _num(value)


@pytest.mark.parametrize("value", ["", "   ", "NA", "nan", "-", "—"])
def test_numeric_parser_treats_documented_blank_markers_as_missing(value):
    """Documented blank markers are represented as missing values."""
    assert _num(value) is None


def test_practitioner_parser_rejects_incomplete_regional_rows(tmp_path):
    """A practitioner row with fewer than 17 regional values must fail."""
    malformed = tmp_path / "practitioners.csv"
    # Year row followed by a recognized category and too few regional cells.
    pd.DataFrame([
        ["2020"],
        ["Doctors", "100", "", "1", "2", "3"],
    ]).to_csv(malformed, index=False, header=False)
    with pytest.raises(ValueError, match="Expected 17 regional values"):
        parse_practitioners(malformed)


def test_hospital_parser_rejects_non_numeric_count(tmp_path):
    """Invalid numeric values in recognized hospital rows must fail parsing."""
    malformed = tmp_path / "hospitals.csv"
    row = ["NCR - National Capital Region"] + ["10", "5", "5"] * 5
    row[1] = "not-a-number"
    pd.DataFrame([row]).to_csv(malformed, index=False, header=False)
    with pytest.raises(ValueError):
        parse_hospitals(malformed)


def test_validation_flags_negative_counts(tmp_path):
    """Negative counts must produce REVIEW rather than a passing report."""
    cleaned = Path(__file__).resolve().parents[1] / "data" / "cleaned"
    regions_p = [
        "NCR", "CAR", "Region I", "Region II", "Region III", "Region IV-A",
        "MIMAROPA", "Region V", "Region VI", "Region VII", "Region VIII",
        "Region IX", "Region X", "Region XI", "Region XII", "Caraga", "BARMM"
    ]
    regions_h = [
        "BARMM", "Cordillera Administrative Region", "MIMAROPA Region",
        "NCR - National Capital Region", "Region I - Ilocos Region",
        "Region II - Cagayan Valley", "Region III - Central Luzon",
        "Region IV-A CALABARZON", "Region IX - Zamboanga Peninsula",
        "Region V - Bicol Region", "Region VI - Western Visayas",
        "Region VII - Central Visayas", "Region VIII - Eastern Visayas",
        "Region X - Northern Mindanao", "Region XI - Davao Region",
        "Region XII - SOCCSKSARGEN", "Region XIII - Caraga"
    ]
    practitioners = pd.DataFrame([
        {"Year": year, "Medical Practitioners": category, "Region": region,
         "Count": (-1 if year == 2013 and category == "Doctors" and region == "NCR" else 1),
         "National Total": 17}
        for year in range(2013, 2024)
        for category in ["Doctors", "Dentists", "Nurses", "Midwives"]
        for region in regions_p
    ])
    hospitals = pd.DataFrame([
        {"Year": year, "Type": kind, "Region": region, "Count": count}
        for year in range(2020, 2025)
        for region in regions_h
        for kind, count in [("Total", 2), ("Government", 1), ("Private", 1)]
    ])
    result = validate(practitioners, hospitals, cleaned, tmp_path)
    assert result["status"] == "REVIEW"
    assert any("negative counts" in issue for issue in result["issues"])
    assert "Validation status: REVIEW" in (tmp_path / "validation_report.txt").read_text()


def test_validation_flags_incomplete_year_coverage(tmp_path):
    """Missing years in either dataset must be reported as a validation issue."""
    cleaned = Path(__file__).resolve().parents[1] / "data" / "cleaned"
    regions_p = [
        "NCR", "CAR", "Region I", "Region II", "Region III", "Region IV-A",
        "MIMAROPA", "Region V", "Region VI", "Region VII", "Region VIII",
        "Region IX", "Region X", "Region XI", "Region XII", "Caraga", "BARMM"
    ]
    regions_h = [
        "BARMM", "Cordillera Administrative Region", "MIMAROPA Region",
        "NCR - National Capital Region", "Region I - Ilocos Region",
        "Region II - Cagayan Valley", "Region III - Central Luzon",
        "Region IV-A CALABARZON", "Region IX - Zamboanga Peninsula",
        "Region V - Bicol Region", "Region VI - Western Visayas",
        "Region VII - Central Visayas", "Region VIII - Eastern Visayas",
        "Region X - Northern Mindanao", "Region XI - Davao Region",
        "Region XII - SOCCSKSARGEN", "Region XIII - Caraga"
    ]
    practitioners = pd.DataFrame([
        {"Year": year, "Medical Practitioners": category, "Region": region,
         "Count": 1, "National Total": 17}
        for year in range(2014, 2024)  # 2013 intentionally omitted
        for category in ["Doctors", "Dentists", "Nurses", "Midwives"]
        for region in regions_p
    ])
    hospitals = pd.DataFrame([
        {"Year": year, "Type": kind, "Region": region, "Count": count}
        for year in range(2020, 2025)
        for region in regions_h
        for kind, count in [("Total", 2), ("Government", 1), ("Private", 1)]
    ])
    result = validate(practitioners, hospitals, cleaned, tmp_path)
    assert result["status"] == "REVIEW"
    assert any("Practitioner year coverage" in issue for issue in result["issues"])

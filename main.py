
from pathlib import Path
import pandas as pd

from src.inspections import inspect_inputs
from src.acquisition import acquire
from src.cleaning import clean_raw_datasets
from src.validation import validate
from src.integration import integrate
from src.analysis import run_analysis
from src.viz import create_visualizations
from src.numerical import run_numpy_analysis
from src.efficiency import benchmark_aggregation
import logging


# Project directories
ROOT = Path(__file__).resolve().parent

RAW_DIR = ROOT / "data" / "raw"
CLEANED_DIR = ROOT / "data" / "cleaned"

ACQUIRED_DIR = ROOT / "outputs" / "acquired_raw"
INTEGRATED_DIR = ROOT / "outputs" / "integrated"
REPORT_DIR = ROOT / "outputs" / "reports"
VISUALIZATION_DIR = ROOT / "outputs" / "visualizations"


def configure_logging():
    """Configure consistent console and persistent file logging."""
    log_dir = ROOT / "logs"
    log_dir.mkdir(parents=True, exist_ok=True)
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
        handlers=[logging.FileHandler(log_dir / "workflow.log", encoding="utf-8"), logging.StreamHandler()],
        force=True,
    )


def main():
    """Run acquisition, inspection, cleaning, validation, integration and analysis."""
    configure_logging()
    logger = logging.getLogger(__name__)
    logger.info("Starting reproducible healthcare data workflow")
    print("\n========== DSA4153 GROUP 6 FINAL PROJECT ==========\n")

    # 1. Acquire raw datasets
    print("[1/7] Acquiring raw datasets...")
    acquire(RAW_DIR, ACQUIRED_DIR)
    print("Raw datasets acquired successfully.")

    # 2. Inspect acquired datasets
    print("\n[2/7] Inspecting datasets...")
    inspections = inspect_inputs(ACQUIRED_DIR)

    for item in inspections:
        print(
            f"{item['file']}: "
            f"{item['rows']} rows, "
            f"{item['columns']} columns, "
            f"{item['empty_cells']} empty cells"
        )

    # 3. Clean and normalize datasets
    print("\n[3/7] Cleaning datasets...")
    practitioners, hospitals = clean_raw_datasets(
        ACQUIRED_DIR,
        CLEANED_DIR
    )
    print(f"Practitioner records: {len(practitioners)}")
    print(f"Hospital records: {len(hospitals)}")

    # 4. Validate datasets
    print("\n[4/7] Validating datasets...")
    validation_result = validate(
        practitioners,
        hospitals,
        CLEANED_DIR,
        REPORT_DIR
    )

    print("Validation status:", validation_result["status"])

    for issue in validation_result["issues"]:
        print("REVIEW:", issue)

    if validation_result["status"] != "PASS":
        raise RuntimeError(
            "Validation requires review. "
            "Check outputs/reports/validation_report.txt "
            "before proceeding."
        )

    # 5. Integrate datasets
    print("\n[5/7] Integrating datasets...")
    integrate(practitioners, hospitals, INTEGRATED_DIR)
    print("Integration completed.")
    logger.info("Region-Year integration completed for the 2020–2023 overlap")

    # 6. Analyze datasets
    print("\n[6/7] Analyzing datasets...")
    practitioner_stats, hospital_stats, regional_stats = run_analysis(
        practitioners,
        hospitals,
        REPORT_DIR
    )
    print("Analysis completed.")
    numpy_results = run_numpy_analysis(practitioners, hospitals, REPORT_DIR)
    logger.info("NumPy year-over-year analysis generated: %s rows", len(numpy_results))
    benchmark = benchmark_aggregation(output_dir=ROOT / "outputs" / "benchmarks")
    logger.info("Efficiency benchmark completed and correctness verified")

    # Load the hospital sector change summary for visualization
    summary = pd.read_csv(
        REPORT_DIR / "hospital_sector_change_2020_2024.csv"
    )

    # 7. Generate visualizations
    print("\n[7/7] Generating visualizations...")
    visualization_files = create_visualizations(
        practitioners,
        hospitals,
        practitioner_stats,
        hospital_stats,
        regional_stats,
        summary,
        VISUALIZATION_DIR
    )

    for file in visualization_files:
        print("Generated:", file)

    logger.info("Workflow completed successfully")
    print("\n========== WORKFLOW COMPLETED SUCCESSFULLY ==========")


if __name__ == "__main__":
    try:
        main()
    except Exception:
        logging.getLogger(__name__).exception("Workflow failed")
        raise
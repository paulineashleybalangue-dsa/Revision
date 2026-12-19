# DSA4153 Group 6 — Philippine Healthcare Resources Analysis

**Project:** Philippine Healthcare Infrastructure and Medical Personnel Analysis  
**Study Group:** DSA4153 Group 6  
**Python:** 3.13.5 (tested in the packaging environment)  
**Purpose:** Reproducible Python workflow using PSA Tables 9.14 and 9.18.

## Project questions

1. How did government medical practitioner counts by professional category change across regions from 2013–2023?
2. How were regulated hospitals distributed between government and private sectors and across regions from 2020–2024?
3. What do the two datasets show when their annual aggregates are aligned over their shared 2020–2023 period?

## Data

- `data/raw/T9_14_raw.csv`: PSA Table 9.14, government medical practitioners by region, 2013–2023.
- `data/raw/T9_18_raw.csv`: PSA Table 9.18, regulated hospitals by type and region, 2020–2024.
- `data/cleaned/`: supplied cleaned reference tables and parser-generated long/wide outputs.

The exact official source landing/download URLs and original dates accessed were not included in the supplied project files. They are explicitly identified as items for the group to verify in `docs/DATA_DICTIONARY.md`; do not invent them. Review PSA usage and redistribution conditions before redistributing source data.

## What the revised workflow does

1. Copies raw CSVs into `outputs/acquired_raw/`.
2. Inspects raw structure and empty cells.
3. Parses and normalizes both datasets.
4. Validates expected columns/regions/years, nonnegative values, practitioner regional sums against reported national totals, hospital ownership totals, and differences against cleaned references.
5. Aggregates each source to annual totals and integrates the overlapping years (2020–2023) using `Year` as the shared key. The merge validates one-to-one annual cardinality and reports matched/unmatched years and row counts.
6. Generates descriptive tables, NumPy vectorized year-over-year changes, and an efficiency benchmark comparing vectorized aggregation with a Python-loop baseline. Both benchmark methods must produce identical results before timing is reported.
7. Produces eight Matplotlib figures and writes workflow logs.

**Interpretation caution:** Practitioner values are category counts. The integrated practitioner column is a sum across the four categories, not a verified count of unique people. The year-key merge aligns reporting periods only; practitioners and hospitals remain distinct measures and units. This descriptive analysis does not establish causation, healthcare quality, adequacy, or patient outcomes.

## Setup and execution

Use a clean Python 3.13 environment (the pinned versions below were used for this build):

```bash
python -m venv .venv
# Windows: .venv\\Scripts\\activate
# macOS/Linux: source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
python main.py
```

Run tests:

```bash
python -m pytest -v
```

Run the executed notebook in Jupyter:

```bash
jupyter notebook notebooks/healthcare_analysis.ipynb
```

The notebook HTML export is `notebooks/healthcare_analysis.html`. To regenerate it after changes:

```bash
jupyter nbconvert --to notebook --execute notebooks/healthcare_analysis.ipynb --output healthcare_analysis.executed.ipynb
jupyter nbconvert --to html notebooks/healthcare_analysis.executed.ipynb --output healthcare_analysis.html
```

## Main outputs

- `outputs/integrated/integrated_annual_healthcare_resources.csv` — year-joined annual table for 2020–2023.
- `outputs/integrated/integration_checks.csv` — join key, matched/unmatched year and row-count evidence.
- `outputs/reports/` — validation, analysis, and NumPy result tables.
- `outputs/benchmarks/efficiency_benchmark.csv` — input size, repetitions, mean time and sample standard deviation.
- `outputs/visualizations/` — eight PNG figures.
- `logs/workflow.log` — persistent run log.

## Folder guide

```text
src/                 reusable acquisition, cleaning, validation, integration, analysis, visualization,
                     NumPy computation and efficiency modules
data/raw/            original supplied source snapshots
data/cleaned/        cleaned reference and normalized parser outputs
notebooks/           executed analysis notebook and HTML export
tests/               automated tests
outputs/             generated tables, reports, benchmark and figures
docs/                revision plan, data dictionary, defect and collaboration records
```

## Reproducibility status and student completion items

The revised workflow was run successfully and the automated suite passed **8 tests** in the packaging environment. The test snapshot is `outputs/reports/test_results.md`.

Before submission, the group must still:

- Verify and insert exact PSA source URLs and original access dates.
- Add the actual repository URL and final commit hash (not present in the supplied ZIP).
- Have another member reproduce the project from a fresh environment and complete `docs/PEER_REPRODUCTION_RECORD.md`.
- Complete the review/contribution log and individual statements in `docs/COLLABORATION_LOG_TEMPLATE.md`.
- Review and truthfully complete `docs/ASSISTANCE_DISCLOSURE.md` under the course policy.
- Confirm all members can explain and defend their own code.

The ZIP cannot truthfully supply these group-specific records without the group's participation.

## Existing group roles (as supplied)

| Member | Assigned responsibility in original README |
|---|---|
| Balangue | Data acquisition and inspection |
| Fernandez | Data cleaning |
| Cubol | Data validation |
| Tilo | Data integration |
| Espiritu | Data analysis |
| Alano | Visualization and execution |

These are the original role assignments, not independently verified contribution/review evidence. See the collaboration template.

## Assistance disclosure

See `docs/ASSISTANCE_DISCLOSURE.md`. The group must ensure the final statement accurately reflects assistance actually used and complies with course/institution rules. This project package does not grant additional AI permission.

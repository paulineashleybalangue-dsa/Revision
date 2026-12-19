# Data Dictionary and Provenance Register

## Source inventory

| Source file | Table | Coverage in supplied file | Grain after parsing | Measures |
|---|---|---|---|---|
| `data/raw/T9_14_raw.csv` | PSA Table 9.14 | 2013–2023 | Year × practitioner category × region | Government medical practitioner counts |
| `data/raw/T9_18_raw.csv` | PSA Table 9.18 | 2020–2024 | Year × hospital type × region | Regulated hospital counts: total, government, private |

The raw CSVs included in the submitted archive are the preserved processing inputs. `data/cleaned/T9_14_cleaned.csv` and `T9_18_cleaned.csv` are retained as comparison/reference files; they do not overwrite the raw inputs.

## Normalized fields

| Field | Type | Meaning | Validation |
|---|---|---|---|
| `Year` | integer | Reporting year | T9.14: 2013–2023; T9.18: 2020–2024 |
| `Region` | string | Philippine region label as normalized by parser | 17 distinct regions expected per dataset |
| `Medical Practitioners` | category string | Doctors, Dentists, Nurses, or Midwives | Allowed source categories |
| `Type` | category string | Total, Government, or Private hospital category | Allowed source categories |
| `Count` | nullable integer | Reported count for the row's category/type and region | Nonnegative; missing values cause validation review |
| `National Total` | nullable integer | National practitioner total copied from T9.14 | Regional sum compared with reported total |

## Integrated regional-year file

`outputs/integrated/integrated_regional_year_healthcare_resources.csv` is the primary integrated output. It contains one row per `Region-Year` key in the common 2020–2023 period.

- `Year`: shared reporting-year key.
- `Region`: common region label after explicit normalization of equivalent labels between the two PSA tables.
- `Government practitioner category counts (sum)`: sum of Doctors, Dentists, Nurses, and Midwives counts for that region-year. This is a category-count sum, not a verified unique-person headcount.
- `Government hospitals`: regulated government hospital count for the region-year.
- `Private hospitals`: regulated private hospital count for the region-year.
- `_merge`: pandas merge indicator (`both`, `left_only`, or `right_only`) retained to make unmatched keys visible.

The join uses `Region + Year` after each source has been aggregated to one row per key. `validate="one_to_one"` checks cardinality. `outputs/integrated/integration_checks.csv` records the integration grain, source row counts, matched/unmatched keys, merged row count, and cardinality. In the supplied snapshots, 68 practitioner Region-Year rows and 68 hospital Region-Year rows produce 68 matched keys and no unmatched keys.

A separate `integrated_annual_healthcare_resources.csv` is also generated as a descriptive side-by-side annual summary. Neither integrated file treats people and facilities as equivalent measures or supports causal/adequacy claims.

## Provenance and access register — team completion required

| Item | Current evidence/status |
|---|---|
| Publisher | Philippine Statistics Authority (PSA), as identified by the project dataset/table descriptions |
| Table 9.14 title | Number of Government Medical Practitioners by Region: 2013 to 2023 |
| Table 9.18 title | Number of Regulated Hospitals by Type and by Region: 2020 to 2024 |
| Exact official landing/download URL | **VERIFY AND INSERT exact URL used by the team** |
| Original date accessed/downloaded | **NOT PRESENT in supplied project files; retrieve from team records** |
| File format | CSV snapshots included in `data/raw/` |
| Usage/redistribution conditions | Check the PSA source page and applicable terms before redistribution |
| Input version/date | Supplied raw snapshot; archive timestamp is not evidence of original download date |

Do not invent access dates or URLs. The group must verify them from its original download history or PSA source pages.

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

## Integrated annual file

`outputs/integrated/integrated_annual_healthcare_resources.csv` has one row per overlapping year (2020–2023):

- `Year`: shared integration key.
- `Practitioner category counts (sum)`: sum of all regional practitioner categories and regions for the year (see interpretation note below).
- `Government Hospitals`: government hospital count summed across regions.
- `Private Hospitals`: private hospital count summed across regions.

**Interpretation caution:** practitioner source rows are category-specific. The integrated practitioner annual field is a sum across categories; it is a combined category count, not a count of unique individual people. A person may appear in more than one professional category only if the source definitions permit overlap. Do not describe this as a unique workforce headcount without confirming the PSA definitions. The join aligns annual time points only; it does not make the units equivalent or establish causal relationships.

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

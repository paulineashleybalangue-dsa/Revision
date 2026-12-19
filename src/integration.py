"""Integration of annual healthcare indicators using their shared Year key."""
from pathlib import Path
import pandas as pd


def integrate(practitioners: pd.DataFrame, hospitals: pd.DataFrame, output_dir: str | Path):
    """Aggregate each source to year, then inner-join overlapping years.

    Practitioner counts and hospital counts remain separate measures; joining
    by Year aligns their time coverage and does not imply equivalent units.
    """
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    p = (practitioners.groupby("Year", as_index=False)["Count"].sum()
         .rename(columns={"Count": "Practitioner category counts (sum)"}))
    h = (hospitals[hospitals["Type"].isin(["Government", "Private"])]
         .groupby(["Year", "Type"], as_index=False)["Count"].sum()
         .pivot(index="Year", columns="Type", values="Count").reset_index())
    h.columns.name = None
    h = h.rename(columns={"Government": "Government Hospitals", "Private": "Private Hospitals"})
    p_years, h_years = set(p.Year.astype(int)), set(h.Year.astype(int))
    matched = sorted(p_years & h_years)
    unmatched_p, unmatched_h = sorted(p_years - h_years), sorted(h_years - p_years)
    merged = p.merge(h, on="Year", how="inner", validate="one_to_one", indicator=True)
    if len(merged) != len(matched) or not (merged["_merge"] == "both").all():
        raise AssertionError("Year integration row-count or match validation failed")
    merged = merged.drop(columns="_merge").sort_values("Year")
    p.to_csv(output_dir / "practitioner_annual_summary.csv", index=False)
    h.to_csv(output_dir / "hospital_annual_summary.csv", index=False)
    merged.to_csv(output_dir / "integrated_annual_healthcare_resources.csv", index=False)
    pd.DataFrame([
        {"Check": "Practitioner annual rows", "Value": len(p)},
        {"Check": "Hospital annual rows", "Value": len(h)},
        {"Check": "Integrated rows", "Value": len(merged)},
        {"Check": "Matched years", "Value": ", ".join(map(str, matched))},
        {"Check": "Practitioner-only years", "Value": ", ".join(map(str, unmatched_p)) or "None"},
        {"Check": "Hospital-only years", "Value": ", ".join(map(str, unmatched_h)) or "None"},
        {"Check": "Join cardinality", "Value": "one_to_one"},
    ]).to_csv(output_dir / "integration_checks.csv", index=False)
    pd.DataFrame([
        {"Dataset": "T9_14", "Measure": "Government medical practitioners", "Start year": 2013, "End year": 2023, "Unit": "Persons/count"},
        {"Dataset": "T9_18", "Measure": "Regulated hospitals by ownership type", "Start year": 2020, "End year": 2024, "Unit": "Hospitals/count"},
    ]).to_csv(output_dir / "integrated_data_catalog.csv", index=False)
    return p, h, merged

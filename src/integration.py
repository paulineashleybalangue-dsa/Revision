"""Integrate the two PSA datasets at their shared Region-Year grain.

The sources measure different things. Practitioner category counts and hospital
counts remain separate columns; integration only aligns their regional/year keys.
"""
from pathlib import Path
import pandas as pd

PRACTITIONER_REGION_MAP = {
    "NCR": "NCR - National Capital Region",
    "CAR": "Cordillera Administrative Region",
    "MIMAROPA": "MIMAROPA Region",
    "BARMM": "BARMM",
    "Region I": "Region I - Ilocos Region",
    "Region II": "Region II - Cagayan Valley",
    "Region III": "Region III - Central Luzon",
    "Region IV-A": "Region IV-A CALABARZON",
    "Region V": "Region V - Bicol Region",
    "Region VI": "Region VI - Western Visayas",
    "Region VII": "Region VII - Central Visayas",
    "Region VIII": "Region VIII - Eastern Visayas",
    "Region IX": "Region IX - Zamboanga Peninsula",
    "Region X": "Region X - Northern Mindanao",
    "Region XI": "Region XI - Davao Region",
    "Region XII": "Region XII - SOCCSKSARGEN",
    "Caraga": "Region XIII - Caraga",
}


def integrate(practitioners: pd.DataFrame, hospitals: pd.DataFrame, output_dir: str | Path):
    """Aggregate both sources by Region-Year and merge over 2020–2023.

    Returns practitioner annual summary, hospital annual summary, and the
    Region-Year merged frame. The regional join uses one-to-one validation.
    """
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    required_p = {"Year", "Region", "Count"}
    required_h = {"Year", "Region", "Type", "Count"}
    if not required_p.issubset(practitioners.columns):
        raise ValueError(f"Practitioner input missing columns: {sorted(required_p - set(practitioners.columns))}")
    if not required_h.issubset(hospitals.columns):
        raise ValueError(f"Hospital input missing columns: {sorted(required_h - set(hospitals.columns))}")

    p = practitioners.copy()
    h = hospitals[hospitals["Type"].isin(["Government", "Private"])].copy()
    p["Year"] = pd.to_numeric(p["Year"], errors="raise").astype(int)
    h["Year"] = pd.to_numeric(h["Year"], errors="raise").astype(int)
    p["Count"] = pd.to_numeric(p["Count"], errors="raise")
    h["Count"] = pd.to_numeric(h["Count"], errors="raise")

    # Normalize differing region labels before attempting a shared-key merge.
    p["Region_join"] = p["Region"].map(PRACTITIONER_REGION_MAP)
    if p["Region_join"].isna().any():
        unknown = sorted(p.loc[p["Region_join"].isna(), "Region"].astype(str).unique())
        raise ValueError(f"Unmapped practitioner region labels: {unknown}")

    p_regional = (p[p["Year"].between(2020, 2023)]
                  .groupby(["Year", "Region_join"], as_index=False)["Count"].sum()
                  .rename(columns={"Region_join": "Region", "Count": "Government practitioner category counts (sum)"}))
    h_regional = (h[h["Year"].between(2020, 2023)]
                  .groupby(["Year", "Region", "Type"], as_index=False)["Count"].sum()
                  .pivot(index=["Year", "Region"], columns="Type", values="Count")
                  .reset_index())
    h_regional.columns.name = None
    h_regional = h_regional.rename(columns={
        "Government": "Government hospitals",
        "Private": "Private hospitals",
    })

    key = ["Year", "Region"]
    if p_regional.duplicated(key).any() or h_regional.duplicated(key).any():
        raise AssertionError("Region-Year keys must be unique after aggregation")

    p_keys = set(map(tuple, p_regional[key].itertuples(index=False, name=None)))
    h_keys = set(map(tuple, h_regional[key].itertuples(index=False, name=None)))
    matched_keys = sorted(p_keys & h_keys)
    p_only = sorted(p_keys - h_keys)
    h_only = sorted(h_keys - p_keys)

    regional = p_regional.merge(
        h_regional, on=key, how="outer", validate="one_to_one",
        indicator=True
    ).sort_values(key)
    regional["_merge"] = regional["_merge"].astype(str)
    regional.to_csv(output_dir / "integrated_regional_year_healthcare_resources.csv", index=False)

    # Keep annual summaries as a separate descriptive view, as in the original project.
    practitioner_annual = (p.groupby("Year", as_index=False)["Count"].sum()
                           .rename(columns={"Count": "Practitioner category counts (sum)"}))
    hospital_annual = (h.groupby(["Year", "Type"], as_index=False)["Count"].sum()
                       .pivot(index="Year", columns="Type", values="Count").reset_index())
    hospital_annual.columns.name = None
    hospital_annual = hospital_annual.rename(columns={
        "Government": "Government Hospitals", "Private": "Private Hospitals"
    })
    annual = practitioner_annual.merge(hospital_annual, on="Year", how="inner", validate="one_to_one")
    annual.to_csv(output_dir / "integrated_annual_healthcare_resources.csv", index=False)
    practitioner_annual.to_csv(output_dir / "practitioner_annual_summary.csv", index=False)
    hospital_annual.to_csv(output_dir / "hospital_annual_summary.csv", index=False)

    check_rows = [
        {"Check": "Integration grain", "Value": "Region-Year"},
        {"Check": "Join keys", "Value": "Year + normalized Region"},
        {"Check": "Practitioner regional rows (2020-2023)", "Value": len(p_regional)},
        {"Check": "Hospital regional rows (2020-2023)", "Value": len(h_regional)},
        {"Check": "Matched Region-Year keys", "Value": len(matched_keys)},
        {"Check": "Practitioner-only Region-Year keys", "Value": len(p_only)},
        {"Check": "Hospital-only Region-Year keys", "Value": len(h_only)},
        {"Check": "Merged rows", "Value": len(regional)},
        {"Check": "Join cardinality", "Value": "one_to_one"},
        {"Check": "Annual overlap years", "Value": ", ".join(map(str, sorted(set(p.Year) & set(h.Year))))},
    ]
    pd.DataFrame(check_rows).to_csv(output_dir / "integration_checks.csv", index=False)
    pd.DataFrame([
        {"Dataset": "PSA Table 9.14", "Measure": "Government medical practitioners by category and region", "Start year": 2013, "End year": 2023, "Unit": "Reported practitioner category counts"},
        {"Dataset": "PSA Table 9.18", "Measure": "Regulated hospitals by region and ownership type", "Start year": 2020, "End year": 2024, "Unit": "Hospitals"},
    ]).to_csv(output_dir / "integrated_data_catalog.csv", index=False)
    return practitioner_annual, hospital_annual, regional

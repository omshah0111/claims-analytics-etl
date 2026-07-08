import pandas as pd

NUMERIC_FIELDS = [
    "Tot_Clms",
    "Tot_30day_Fills",
    "Tot_Day_Suply",
    "Tot_Drug_Cst",
    "Tot_Benes"
]

GE65_NUMERIC_FIELDS = [
    "GE65_Tot_Clms",
    "GE65_Tot_30day_Fills",
    "GE65_Tot_Drug_Cst",
    "GE65_Tot_Day_Suply"
]

def validate(df):
    print("Running validation...")
    flagged_rows = []
    clean_rows = []

    for _, row in df.iterrows():
        issues = []

        # Check 1: Missing NPI
        if not row["Prscrbr_NPI"] or pd.isna(row["Prscrbr_NPI"]):
            issues.append("Missing NPI")

        # Check 2a: GE65 claims suppressed
        if row["GE65_Sprsn_Flag"] in ("#", "*"):
            issues.append("GE65 claims suppressed - below 11 claim threshold")

        # Check 2b: GE65 beneficiaries suppressed
        if row["GE65_Bene_Sprsn_Flag"] in ("*", "#"):
            issues.append("GE65 beneficiaries suppressed - below 11 patient threshold")

        # Check 3a: Main numeric fields
        for field in NUMERIC_FIELDS:
            try:
                float(row[field])
            except (ValueError, TypeError):
                issues.append(f"{field} is non-numeric: '{row[field]}'")

        # Check 3b: GE65 numeric fields (only when not suppressed)
        if row["GE65_Sprsn_Flag"] not in ("#", "*"):
            for field in GE65_NUMERIC_FIELDS:
                try:
                    float(row[field])
                except (ValueError, TypeError):
                    issues.append(f"{field} is non-numeric: '{row[field]}'")

        # Check 3c: GE65 beneficiaries (only when not suppressed)
        if row["GE65_Bene_Sprsn_Flag"] not in ("*", "#"):
            try:
                float(row["GE65_Tot_Benes"])
            except (ValueError, TypeError):
                issues.append(f"GE65_Tot_Benes is non-numeric: '{row['GE65_Tot_Benes']}'")

        if issues:
            flagged = row.to_dict()
            flagged["failure_reason"] = " | ".join(issues)
            flagged_rows.append(flagged)
        else:
            clean_rows.append(row.to_dict())

    clean_df = pd.DataFrame(clean_rows)
    flagged_df = pd.DataFrame(flagged_rows)

    print(f"Clean records: {len(clean_df)}")
    print(f"Flagged records: {len(flagged_df)}")

    return clean_df, flagged_df

if __name__ == "__main__":
    from ingestion.fetch import fetch_prescriber_data
    df = fetch_prescriber_data()
    clean_df, flagged_df = validate(df)
    print("\nSample flagged rows:")
    print(flagged_df[["Prscrbr_NPI", "Brnd_Name", "failure_reason"]].head())
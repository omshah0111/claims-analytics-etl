import sqlite3
import pandas as pd

def run_sql_transforms(clean_df):
    print("Running SQL transforms...")

    conn = sqlite3.connect(":memory:")
    clean_df.to_sql("prescribers", conn, index=False, if_exists="replace")

    # Query 1: HCP ranking by total claims
    hcp_ranking = pd.read_sql_query("""
        SELECT
            Prscrbr_NPI,
            Prscrbr_Last_Org_Name,
            Prscrbr_First_Name,
            Prscrbr_City,
            Prscrbr_State_Abrvtn,
            Prscrbr_Type,
            SUM(CAST(Tot_Clms AS FLOAT)) AS Total_Claims,
            SUM(CAST(Tot_Benes AS FLOAT)) AS Total_Patients,
            SUM(CAST(Tot_Drug_Cst AS FLOAT)) AS Total_Drug_Cost,
            COUNT(DISTINCT Brnd_Name) AS Drugs_Prescribed
        FROM prescribers
        GROUP BY Prscrbr_NPI, Prscrbr_Last_Org_Name, Prscrbr_First_Name,
                 Prscrbr_City, Prscrbr_State_Abrvtn, Prscrbr_Type
        ORDER BY Total_Claims DESC
    """, conn)

    # Query 2: Top specialties by total claims
    specialty_breakdown = pd.read_sql_query("""
        SELECT
            Prscrbr_Type,
            COUNT(DISTINCT Prscrbr_NPI) AS Num_Prescribers,
            SUM(CAST(Tot_Clms AS FLOAT)) AS Total_Claims,
            SUM(CAST(Tot_Drug_Cst AS FLOAT)) AS Total_Drug_Cost,
            ROUND(SUM(CAST(Tot_Clms AS FLOAT)) / COUNT(DISTINCT Prscrbr_NPI), 1) AS Avg_Claims_Per_Prescriber
        FROM prescribers
        GROUP BY Prscrbr_Type
        ORDER BY Total_Claims DESC
    """, conn)

    # Query 3: State level concentration
    state_concentration = pd.read_sql_query("""
        SELECT
            Prscrbr_State_Abrvtn AS State,
            COUNT(DISTINCT Prscrbr_NPI) AS Num_Prescribers,
            SUM(CAST(Tot_Clms AS FLOAT)) AS Total_Claims,
            SUM(CAST(Tot_Drug_Cst AS FLOAT)) AS Total_Drug_Cost
        FROM prescribers
        GROUP BY Prscrbr_State_Abrvtn
        ORDER BY Total_Claims DESC
    """, conn)

    conn.close()

    print(f"HCP ranking: {len(hcp_ranking)} providers")
    print(f"Specialties: {len(specialty_breakdown)} types")
    print(f"States: {len(state_concentration)} states")

    return hcp_ranking, specialty_breakdown, state_concentration

if __name__ == "__main__":
    from ingestion.fetch import fetch_prescriber_data
    from validation.validate import validate

    df = fetch_prescriber_data()
    clean_df, flagged_df = validate(df)
    hcp_ranking, specialty_breakdown, state_concentration = run_sql_transforms(clean_df)

    print("\nTop 5 HCPs by total claims:")
    print(hcp_ranking[["Prscrbr_Last_Org_Name", "Prscrbr_Type", "Total_Claims"]].head())

    print("\nTop 5 specialties:")
    print(specialty_breakdown.head())

    print("\nTop 5 states:")
    print(state_concentration.head())
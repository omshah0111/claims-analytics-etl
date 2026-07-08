import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter
import pandas as pd

def generate_report(hcp_ranking, specialty_breakdown, state_concentration, flagged_df):
    print("Generating Excel report...")

    wb = openpyxl.Workbook()

    # ── Sheet 1: HCP Targeting List ──
    ws1 = wb.active
    ws1.title = "HCP Targeting List"
    _write_sheet(ws1, hcp_ranking, "HCP Targeting List — Ranked by Total Claims")

    # ── Sheet 2: Specialty Breakdown ──
    ws2 = wb.create_sheet("Specialty Breakdown")
    _write_sheet(ws2, specialty_breakdown, "Prescriber Volume by Specialty")

    # ── Sheet 3: State Concentration ──
    ws3 = wb.create_sheet("State Concentration")
    _write_sheet(ws3, state_concentration, "Claim Concentration by State")

    # ── Sheet 4: Flagged Exceptions ──
    ws4 = wb.create_sheet("Flagged Exceptions")
    _write_sheet(ws4, flagged_df, "Validation Exceptions")

    output_path = "reports/HCP_Targeting_Report.xlsx"
    wb.save(output_path)
    print(f"Report saved to {output_path}")
    return output_path

def _write_sheet(ws, df, title):
    # Title row
    ws.append([title])
    ws["A1"].font = Font(bold=True, size=13)
    ws.append([])

    # Header row
    headers = list(df.columns)
    ws.append(headers)
    header_row = ws.max_row

    header_fill = PatternFill(start_color="1F4E79", end_color="1F4E79", fill_type="solid")
    header_font = Font(bold=True, color="FFFFFF")

    for col_num, header in enumerate(headers, 1):
        cell = ws.cell(row=header_row, column=col_num)
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = Alignment(horizontal="center")

    # Data rows
    for _, row in df.iterrows():
        clean_row = []
        for val in row:
            if isinstance(val, str):
                val = val.encode('utf-8', errors='ignore').decode('utf-8')
            clean_row.append(val)
        ws.append(clean_row)

    # Auto width columns
    for col_num in range(1, len(headers) + 1):
        col_letter = get_column_letter(col_num)
        ws.column_dimensions[col_letter].width = 22

if __name__ == "__main__":
    from ingestion.fetch import fetch_prescriber_data
    from validation.validate import validate
    from transforms.sql_transform import run_sql_transforms

    df = fetch_prescriber_data()
    clean_df, flagged_df = validate(df)
    hcp_ranking, specialty_breakdown, state_concentration = run_sql_transforms(clean_df)
    generate_report(hcp_ranking, specialty_breakdown, state_concentration, flagged_df)
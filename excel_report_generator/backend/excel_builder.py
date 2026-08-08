import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
import pandas as pd
import io

class ExcelReportGenerator:
    """
    Generates a beautifully formatted, publication-ready multi-sheet 
    Excel workbook (.xlsx) using openpyxl.
    Sheets created:
    1. Executive Summary & KPIs
    2. Cleaned Data (with zebra striping & auto-filters)
    3. Dimensional Pivots
    4. Data Cleaning Audit Log
    """
    def __init__(self):
        # Color Palette - Modern Corporate Emerald & Deep Navy Theme
        self.NAVY_HEADER_FILL = PatternFill(start_color="1E293B", end_color="1E293B", fill_type="solid")
        self.EMERALD_ACCENT_FILL = PatternFill(start_color="0F766E", end_color="0F766E", fill_type="solid")
        self.CARD_HEADER_FILL = PatternFill(start_color="F1F5F9", end_color="F1F5F9", fill_type="solid")
        self.ZEBRA_LIGHT_FILL = PatternFill(start_color="F8FAFC", end_color="F8FAFC", fill_type="solid")
        
        self.WARN_FILL = PatternFill(start_color="FEF3C7", end_color="FEF3C7", fill_type="solid")
        self.SUCCESS_FILL = PatternFill(start_color="D1FAE5", end_color="D1FAE5", fill_type="solid")

        self.HEADER_FONT = Font(name="Calibri", size=11, bold=True, color="FFFFFF")
        self.TITLE_FONT = Font(name="Calibri", size=16, bold=True, color="FFFFFF")
        self.CARD_TITLE_FONT = Font(name="Calibri", size=10, bold=True, color="64748B")
        self.CARD_VALUE_FONT = Font(name="Calibri", size=18, bold=True, color="0F172A")
        self.BOLD_FONT = Font(name="Calibri", size=11, bold=True)
        self.REGULAR_FONT = Font(name="Calibri", size=11)

        self.THIN_BORDER = Border(
            left=Side(style='thin', color='E2E8F0'),
            right=Side(style='thin', color='E2E8F0'),
            top=Side(style='thin', color='E2E8F0'),
            bottom=Side(style='thin', color='E2E8F0')
        )
        self.HEADER_BORDER = Border(
            left=Side(style='thin', color='334155'),
            right=Side(style='thin', color='334155'),
            top=Side(style='thin', color='334155'),
            bottom=Side(style='medium', color='0F766E')
        )

    def generate_workbook(self, df: pd.DataFrame, kpi_data: dict, insights: dict, audit_log: list) -> io.BytesIO:
        wb = openpyxl.Workbook()
        
        # Sheet 1: Executive Summary
        ws_exec = wb.active
        ws_exec.title = "Executive Summary"
        self._build_executive_sheet(ws_exec, kpi_data, insights)

        # Sheet 2: Cleaned Data
        ws_data = wb.create_sheet(title="Cleaned Data")
        self._build_data_sheet(ws_data, df)

        # Sheet 3: Pivot Breakdown
        ws_pivot = wb.create_sheet(title="Pivot Breakdown")
        self._build_pivot_sheet(ws_pivot, kpi_data)

        # Sheet 4: Data Audit Log
        ws_audit = wb.create_sheet(title="Data Audit Log")
        self._build_audit_sheet(ws_audit, audit_log)

        output = io.BytesIO()
        wb.save(output)
        output.seek(0)
        return output

    def _build_executive_sheet(self, ws, kpi_data: dict, insights: dict):
        ws.views.sheetView[0].showGridLines = True

        # Title Banner
        ws.merge_cells("A1:G2")
        title_cell = ws["A1"]
        title_cell.value = f"  AUTOSHEET INTELLIGENCE — EXECUTIVE REPORT ({kpi_data.get('domain', 'General').upper()})"
        title_cell.font = self.TITLE_FONT
        title_cell.fill = self.NAVY_HEADER_FILL
        title_cell.alignment = Alignment(vertical="center", horizontal="left")

        # Executive Summary Box
        ws["A4"] = "EXECUTIVE SUMMARY NARRATIVE"
        ws["A4"].font = Font(name="Calibri", size=11, bold=True, color="0F766E")
        
        ws.merge_cells("A5:G6")
        summary_cell = ws["A5"]
        summary_cell.value = insights.get("executive_summary", "")
        summary_cell.font = self.REGULAR_FONT
        summary_cell.alignment = Alignment(wrap_text=True, vertical="top")

        # Summary KPI Cards (Row 8)
        ws["A8"] = "KEY PERFORMANCE INDICATORS (KPIs)"
        ws["A8"].font = Font(name="Calibri", size=11, bold=True, color="0F766E")

        cards = kpi_data.get("summary_cards", [])
        col_start = 1
        for i, card in enumerate(cards[:4]):
            col_letter = get_column_letter(col_start)
            next_col_letter = get_column_letter(col_start + 1)
            
            ws.merge_cells(f"{col_letter}9:{next_col_letter}9")
            ws.merge_cells(f"{col_letter}10:{next_col_letter}11")

            c_header = ws[f"{col_letter}9"]
            c_header.value = card.get("label", "").upper()
            c_header.font = self.CARD_TITLE_FONT
            c_header.fill = self.CARD_HEADER_FILL
            c_header.alignment = Alignment(horizontal="center", vertical="center")

            c_val = ws[f"{col_letter}10"]
            c_val.value = card.get("value", "N/A")
            c_val.font = self.CARD_VALUE_FONT
            c_val.alignment = Alignment(horizontal="center", vertical="center")

            for r in range(9, 12):
                for c in range(col_start, col_start + 2):
                    cell = ws.cell(row=r, column=c)
                    cell.border = self.THIN_BORDER

            col_start += 2

        # Highlights & Recommendations Section (Row 13)
        ws["A13"] = "KEY HIGHLIGHTS & ACHIEVEMENTS"
        ws["A13"].font = Font(name="Calibri", size=11, bold=True, color="0F766E")

        curr_row = 14
        for h in insights.get("highlights", []):
            ws.cell(row=curr_row, column=1, value="•").font = self.BOLD_FONT
            ws.merge_cells(start_row=curr_row, start_column=2, end_row=curr_row, end_column=7)
            cell = ws.cell(row=curr_row, column=2, value=h)
            cell.font = self.REGULAR_FONT
            curr_row += 1

        curr_row += 1
        ws.cell(row=curr_row, column=1, value="RISK ALERTS & ANOMALIES").font = Font(name="Calibri", size=11, bold=True, color="0F766E")
        curr_row += 1
        for r in insights.get("risk_alerts", []):
            ws.cell(row=curr_row, column=1, value="⚠️").font = self.BOLD_FONT
            ws.merge_cells(start_row=curr_row, start_column=2, end_row=curr_row, end_column=7)
            cell = ws.cell(row=curr_row, column=2, value=r)
            cell.font = self.REGULAR_FONT
            curr_row += 1

        # Adjust column widths for Executive sheet
        ws.column_dimensions['A'].width = 18
        ws.column_dimensions['B'].width = 25
        ws.column_dimensions['C'].width = 18
        ws.column_dimensions['D'].width = 25
        ws.column_dimensions['E'].width = 18
        ws.column_dimensions['F'].width = 25
        ws.column_dimensions['G'].width = 20

    def _build_data_sheet(self, ws, df: pd.DataFrame):
        ws.views.sheetView[0].showGridLines = True

        # Write Headers
        headers = [c.replace('_', ' ').title() for c in df.columns]
        for col_idx, header in enumerate(headers, start=1):
            cell = ws.cell(row=1, column=col_idx, value=header)
            cell.font = self.HEADER_FONT
            cell.fill = self.NAVY_HEADER_FILL
            cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
            cell.border = self.HEADER_BORDER

        # Write Data Rows
        for row_idx, row_data in enumerate(df.values, start=2):
            is_even = (row_idx % 2 == 0)
            fill = self.ZEBRA_LIGHT_FILL if is_even else PatternFill(fill_type=None)

            for col_idx, val in enumerate(row_data, start=1):
                cell = ws.cell(row=row_idx, column=col_idx, value=val)
                cell.font = self.REGULAR_FONT
                cell.fill = fill
                cell.border = self.THIN_BORDER

                # Formatting numeric / currency / date values
                if isinstance(val, (int, float)):
                    if "price" in df.columns[col_idx-1].lower() or "revenue" in df.columns[col_idx-1].lower() or "amount" in df.columns[col_idx-1].lower() or "salary" in df.columns[col_idx-1].lower() or "cost" in df.columns[col_idx-1].lower():
                        cell.number_format = '"$"#,##0.00'
                    elif isinstance(val, float):
                        cell.number_format = '#,##0.00'
                    else:
                        cell.number_format = '#,##0'

        # Apply Auto-Filter
        last_col_letter = get_column_letter(len(df.columns))
        ws.auto_filter.ref = f"A1:{last_col_letter}{len(df)+1}"

        # Adjust Column Widths dynamically
        for col in ws.columns:
            max_len = 0
            col_letter = get_column_letter(col[0].column)
            for cell in col:
                val_str = str(cell.value or '')
                if len(val_str) > max_len:
                    max_len = len(val_str)
            ws.column_dimensions[col_letter].width = max(max_len + 4, 14)

    def _build_pivot_sheet(self, ws, kpi_data: dict):
        ws.views.sheetView[0].showGridLines = True
        breakdowns = kpi_data.get("breakdowns", {})

        curr_row = 1
        for dim_key, bdata in breakdowns.items():
            ws.cell(row=curr_row, column=1, value=f"DIMENSIONAL BREAKDOWN: {bdata['dimension'].upper()}").font = Font(name="Calibri", size=12, bold=True, color="0F766E")
            curr_row += 1

            # Headers
            headers = [bdata['dimension'], "Total Value", "Record Count", "Market Share %"]
            for c_idx, h in enumerate(headers, start=1):
                cell = ws.cell(row=curr_row, column=c_idx, value=h)
                cell.font = self.HEADER_FONT
                cell.fill = self.EMERALD_ACCENT_FILL
                cell.alignment = Alignment(horizontal="center")
                cell.border = self.THIN_BORDER
            curr_row += 1

            # Data
            for item in bdata.get("items", []):
                ws.cell(row=curr_row, column=1, value=item["name"]).font = self.REGULAR_FONT
                
                c_val = ws.cell(row=curr_row, column=2, value=item["value"])
                c_val.font = self.REGULAR_FONT
                c_val.number_format = '"$"#,##0.00'

                c_cnt = ws.cell(row=curr_row, column=3, value=item["count"])
                c_cnt.font = self.REGULAR_FONT
                c_cnt.number_format = '#,##0'

                c_shr = ws.cell(row=curr_row, column=4, value=item["share_pct"] / 100.0)
                c_shr.font = self.REGULAR_FONT
                c_shr.number_format = '0.0%'

                for c in range(1, 5):
                    ws.cell(row=curr_row, column=c).border = self.THIN_BORDER
                curr_row += 1

            curr_row += 2

        # Auto column width
        ws.column_dimensions['A'].width = 30
        ws.column_dimensions['B'].width = 20
        ws.column_dimensions['C'].width = 16
        ws.column_dimensions['D'].width = 16

    def _build_audit_sheet(self, ws, audit_log: list):
        ws.views.sheetView[0].showGridLines = True

        headers = ["Timestamp", "Category", "Action Title", "Detailed Log Description", "Severity", "Affected Items"]
        for c_idx, h in enumerate(headers, start=1):
            cell = ws.cell(row=1, column=c_idx, value=h)
            cell.font = self.HEADER_FONT
            cell.fill = self.NAVY_HEADER_FILL
            cell.alignment = Alignment(horizontal="center")
            cell.border = self.HEADER_BORDER

        for row_idx, log in enumerate(audit_log, start=2):
            sev = log.get("severity", "info")
            fill = self.WARN_FILL if sev == "warning" else (self.SUCCESS_FILL if sev == "success" else None)

            ws.cell(row=row_idx, column=1, value=log.get("timestamp", "")).font = self.REGULAR_FONT
            ws.cell(row=row_idx, column=2, value=log.get("category", "")).font = self.BOLD_FONT
            ws.cell(row=row_idx, column=3, value=log.get("title", "")).font = self.BOLD_FONT
            ws.cell(row=row_idx, column=4, value=log.get("description", "")).font = self.REGULAR_FONT
            
            c_sev = ws.cell(row=row_idx, column=5, value=sev.upper())
            c_sev.font = self.BOLD_FONT
            if fill:
                c_sev.fill = fill

            ws.cell(row=row_idx, column=6, value=log.get("affected_count", 0)).font = self.REGULAR_FONT

            for c in range(1, 7):
                ws.cell(row=row_idx, column=c).border = self.THIN_BORDER

        ws.column_dimensions['A'].width = 20
        ws.column_dimensions['B'].width = 22
        ws.column_dimensions['C'].width = 26
        ws.column_dimensions['D'].width = 65
        ws.column_dimensions['E'].width = 14
        ws.column_dimensions['F'].width = 16

import calendar
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.cell.text import InlineFont
from openpyxl.cell.rich_text import TextBlock, CellRichText


def export_excel_grid(year, day_map, filename=None):
    if filename is None:
        filename = f"Hebrew_Calendar_{year}.xlsx"

    wb = openpyxl.Workbook()
    wb.remove(wb.active)
    cal = calendar.Calendar(firstweekday=6)

    thin_side = Side(style="thin", color="666666")
    cell_border = Border(left=thin_side, right=thin_side, top=thin_side, bottom=thin_side)
    header_fill = PatternFill(start_color="333333", end_color="333333", fill_type="solid")
    other_fill = PatternFill(start_color="D9D9D9", end_color="D9D9D9", fill_type="solid")

    bold_active = InlineFont(rFont="Calibri", sz=9, b=True, color="000000")
    reg_active = InlineFont(rFont="Calibri", sz=9, b=False, color="000000")
    bold_other = InlineFont(rFont="Calibri", sz=9, b=True, color="555555")
    reg_other = InlineFont(rFont="Calibri", sz=9, b=False, color="555555")

    days_header = ["SUNDAY", "MONDAY", "TUESDAY", "WEDNESDAY", "THURSDAY", "FRIDAY", "SABBATH"]

    for month in range(1, 13):
        ws = wb.create_sheet(title=calendar.month_name[month])
        ws.page_setup.orientation = ws.ORIENTATION_LANDSCAPE
        ws.page_setup.fitToWidth = 1
        ws.page_setup.fitToHeight = 1
        ws.sheet_properties.pageSetUpPr.fitToPage = True

        ws.merge_cells("A1:G1")
        ws["A1"] = f"{calendar.month_name[month].upper()} {year}"
        ws["A1"].font = Font(name="Calibri", size=24, bold=True)
        ws["A1"].alignment = Alignment(horizontal="center", vertical="center")
        ws.row_dimensions[1].height = 36

        ws.row_dimensions[2].height = 22
        for col_idx, day_name in enumerate(days_header, start=1):
            c = ws.cell(row=2, column=col_idx, value=day_name)
            c.font = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
            c.fill = header_fill
            c.alignment = Alignment(horizontal="center", vertical="center")
            c.border = cell_border

        weeks = cal.monthdatescalendar(year, month)
        for w_idx, week in enumerate(weeks, start=3):
            ws.row_dimensions[w_idx].height = 76
            for d_idx, d in enumerate(week, start=1):
                c = ws.cell(row=w_idx, column=d_idx)
                c.border = cell_border
                c.alignment = Alignment(horizontal="left", vertical="top", wrap_text=True)

                is_other = d.month != month
                b_font = bold_other if is_other else bold_active
                r_font = reg_other if is_other else reg_active
                if is_other:
                    c.fill = other_fill

                rec = day_map.get(d)
                if rec:
                    blocks = [TextBlock(r_font, rec["header_line"])]
                    for line in rec["bold_lines"]:
                        blocks.append(TextBlock(b_font, f"\n{line}"))
                    for line in rec["regular_lines"]:
                        blocks.append(TextBlock(r_font, f"\n{line}"))
                    for is_bold, line in rec["bottom_lines"]:
                        font_choice = b_font if is_bold else r_font
                        blocks.append(TextBlock(font_choice, f"\n{line}"))
                    c.value = CellRichText(blocks)
                else:
                    c.value = CellRichText([TextBlock(r_font, f"{d.strftime('%b')} {d.day}")])

        for col_letter in ["A", "B", "C", "D", "E", "F", "G"]:
            ws.column_dimensions[col_letter].width = 24

    wb.save(filename)
    print(f"Saved {filename}")

import csv
from pathlib import Path

from openpyxl import Workbook
from openpyxl.formatting.rule import CellIsRule
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter


ROOT = Path(__file__).resolve().parent
FOCUS_FILE = ROOT / "focus_delivery_minutes.csv"
CELLS_FILE = ROOT / "cluster_band_cells.csv"
OUTPUT_FILE = ROOT / "sla_statistics.xlsx"


def load_csv(path):
    with path.open(encoding="utf-8", newline="") as source:
        reader = csv.DictReader(source)
        return reader.fieldnames, list(reader)


def number_for(header, value):
    if header in {"order_id", "delivery_minutes", "delivered_orders",
                  "within_sla_orders", "rank_overall"}:
        return int(value)
    if header in {"compliance_pct", "avg_minutes"}:
        return float(value)
    return value


def add_raw_sheet(workbook, name, headers, rows):
    sheet = workbook.create_sheet(name)
    sheet.append(headers)
    for row in rows:
        sheet.append([number_for(header, row[header]) for header in headers])
    sheet.freeze_panes = "A2"
    sheet.auto_filter.ref = sheet.dimensions
    for cell in sheet[1]:
        cell.font = Font(bold=True, color="FFFFFF")
        cell.fill = PatternFill("solid", fgColor="243B53")
        cell.alignment = Alignment(horizontal="center")
    for column in sheet.columns:
        letter = get_column_letter(column[0].column)
        longest = max(len(str(cell.value or "")) for cell in column)
        sheet.column_dimensions[letter].width = min(max(longest + 2, 14), 34)
    return sheet


def main():
    focus_headers, focus_rows = load_csv(FOCUS_FILE)
    cells_headers, cells_rows = load_csv(CELLS_FILE)
    workbook = Workbook()
    workbook.remove(workbook.active)

    focus_sheet = add_raw_sheet(
        workbook, "Focus Minutes", focus_headers, focus_rows
    )
    cells_sheet = add_raw_sheet(workbook, "Cells", cells_headers, cells_rows)
    stats_sheet = workbook.create_sheet("Cell Stats")

    stats_headers = [
        "cell_label",
        "n",
        "mean",
        "median",
        "min",
        "max",
        "sd",
        "standard_error",
        "margin_of_error",
        "ci_low",
        "ci_high",
        "mean_minus_median",
        "p_within_10",
        "p_over_10",
        "p_strictly_under_10",
        "boundary_gap_pts",
        "Part B compliance_pct",
        "Matches Part B?",
    ]
    stats_sheet.append(stats_headers)

    focus_values = [
        (row["cluster"], row["band"], row["delivery_minutes"])
        for row in focus_rows
    ]
    blocks = {}
    for index, (cluster, band, _) in enumerate(focus_values, start=2):
        key = (cluster, band)
        if key not in blocks:
            blocks[key] = [index, index]
        blocks[key][1] = index

    target_cells = [
        ("Andheri - Evening", "Andheri", "Evening"),
        ("Whitefield - Lunch", "Whitefield", "Lunch"),
        ("Thane - Morning", "Thane", "Morning"),
    ]
    for row_number, (label, cluster, band) in enumerate(target_cells, start=2):
        first_row, last_row = blocks[(cluster, band)]
        block = f"'Focus Minutes'!$E${first_row}:$E${last_row}"
        formulas = [
            f"=COUNT({block})",
            f"=AVERAGE({block})",
            f"=MEDIAN({block})",
            f"=MIN({block})",
            f"=MAX({block})",
            f"=STDEV({block})",
            f"=G{row_number}/SQRT(B{row_number})",
            f"=1.96*H{row_number}",
            f"=C{row_number}-I{row_number}",
            f"=C{row_number}+I{row_number}",
            f"=C{row_number}-D{row_number}",
            f'=COUNTIF({block},"<=10")/COUNT({block})',
            f"=1-M{row_number}",
            f'=COUNTIF({block},"<10")/COUNT({block})',
            f"=(M{row_number}-O{row_number})*100",
            f'=XLOOKUP(A{row_number},Cells!$D$2:$D$25,Cells!$G$2:$G$25,"")',
            f'=IF(ROUND(M{row_number}*100,2)=Q{row_number},"Yes","No")',
        ]
        stats_sheet.append([label] + formulas)

    stats_sheet.freeze_panes = "A2"
    for cell in stats_sheet[1]:
        cell.font = Font(bold=True, color="FFFFFF")
        cell.fill = PatternFill("solid", fgColor="243B53")
        cell.alignment = Alignment(horizontal="center", wrap_text=True)
    for row in stats_sheet.iter_rows(min_row=2, max_row=4):
        for cell in row:
            cell.alignment = Alignment(vertical="center")
        for column in range(3, 13):
            row[column - 1].number_format = "0.00"
        for column in (13, 14, 15):
            row[column - 1].number_format = "0.0000"
        row[15].number_format = "0.00"
        row[16].number_format = "0.00"
    stats_sheet.column_dimensions["A"].width = 28
    for column in range(2, 19):
        stats_sheet.column_dimensions[get_column_letter(column)].width = 19
    stats_sheet.column_dimensions["R"].width = 18

    # Pivot snapshot: each cluster-band pair occurs once in the imported Cells data.
    stats_sheet["T1"] = "Compliance heat table (SUM of compliance_pct)"
    stats_sheet["T1"].font = Font(bold=True, size=12, color="243B53")
    stats_sheet["T2"] = "cluster"
    bands = ["Morning", "Lunch", "Afternoon", "Evening"]
    for index, band in enumerate(bands, start=21):
        stats_sheet.cell(row=2, column=index, value=band)
    stats_sheet["Y2"] = "Grand Total"
    clusters = sorted({row["cluster"] for row in cells_rows})
    cell_values = {
        (row["cluster"], row["band"]): float(row["compliance_pct"])
        for row in cells_rows
    }
    for row_number, cluster in enumerate(clusters, start=3):
        stats_sheet.cell(row=row_number, column=20, value=cluster)
        for column_number in range(21, 25):
            stats_sheet.cell(
                row=row_number,
                column=column_number,
                value=cell_values[(cluster, bands[column_number - 21])],
            )
            stats_sheet.cell(row=row_number, column=column_number).number_format = "0.00"
        stats_sheet.cell(
            row=row_number,
            column=25,
            value=sum(cell_values[(cluster, band)] for band in bands),
        ).number_format = "0.00"

    heat_header_fill = PatternFill("solid", fgColor="243B53")
    for row in (2,):
        for cell in stats_sheet[row][19:25]:
            cell.font = Font(bold=True, color="FFFFFF")
            cell.fill = heat_header_fill
    total_row = 3 + len(clusters)
    stats_sheet.cell(row=total_row, column=20, value="Grand Total")
    for column_number in range(21, 25):
        band = bands[column_number - 21]
        stats_sheet.cell(
            row=total_row,
            column=column_number,
            value=sum(cell_values[(cluster, band)] for cluster in clusters),
        ).number_format = "0.00"
    stats_sheet.cell(
        row=total_row,
        column=25,
        value=sum(cell_values.values()),
    ).number_format = "0.00"
    for cell in stats_sheet[total_row][19:25]:
        cell.font = Font(bold=True)
        cell.fill = PatternFill("solid", fgColor="D9EAD3")

    heat_range = "U3:X8"
    stats_sheet.conditional_formatting.add(
        heat_range,
        CellIsRule(
            operator="lessThan",
            formula=["60"],
            fill=PatternFill("solid", fgColor="F4CCCC"),
        ),
    )
    stats_sheet.conditional_formatting.add(
        heat_range,
        CellIsRule(
            operator="between",
            formula=["60", "79.999999"],
            fill=PatternFill("solid", fgColor="FFF2CC"),
        ),
    )
    stats_sheet["T11"] = "Cells below 60"
    stats_sheet["U11"] = '=COUNTIF(U3:X8,"<60")'
    stats_sheet["T12"] = "Cells below 80"
    stats_sheet["U12"] = '=COUNTIF(U3:X8,"<80")'
    stats_sheet.column_dimensions["T"].width = 37
    for column in range(21, 25):
        stats_sheet.column_dimensions[get_column_letter(column)].width = 16
    stats_sheet.column_dimensions["Y"].width = 18

    workbook.calculation.calcMode = "auto"
    workbook.calculation.fullCalcOnLoad = True
    workbook.calculation.forceFullCalc = True
    workbook.save(OUTPUT_FILE)
    print(f"Created {OUTPUT_FILE.name}")


if __name__ == "__main__":
    main()

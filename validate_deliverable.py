import csv
import hashlib
import sqlite3
import statistics
from pathlib import Path

from openpyxl import load_workbook


ROOT = Path(__file__).resolve().parent


def read_csv(name):
    with (ROOT / name).open(encoding="utf-8", newline="") as source:
        reader = csv.DictReader(source)
        return reader.fieldnames, list(reader)


def check(condition, message):
    if not condition:
        raise AssertionError(message)


def main():
    expected_hashes = {}
    for line in (ROOT / "data_artifact_hashes.sha256").read_text(
        encoding="utf-8"
    ).splitlines():
        expected, filename = line.split("  ", 1)
        expected_hashes[filename] = expected
    check(
        len(expected_hashes) == 6,
        "Data integrity manifest must cover the database and five exports",
    )
    for filename, expected in expected_hashes.items():
        actual = hashlib.sha256((ROOT / filename).read_bytes()).hexdigest()
        check(actual == expected, f"Immutable data artifact changed: {filename}")

    connection = sqlite3.connect(ROOT / "blinkit_sla.db")
    try:
        counts = {
            table: connection.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
            for table in ("dark_stores", "hour_bands", "orders")
        }
        check(counts == {"dark_stores": 13, "hour_bands": 17, "orders": 6000},
              f"Unexpected table counts: {counts}")
        statuses = dict(connection.execute(
            "SELECT status, COUNT(*) FROM orders GROUP BY status"
        ))
        check(statuses == {"Delivered": 5616, "Cancelled": 384},
              f"Unexpected status split: {statuses}")
        overall, strict = connection.execute(
            """
            SELECT
                ROUND(SUM(within_sla) * 100.0 / COUNT(delivery_minutes), 2),
                (SELECT ROUND(COUNT(*) * 100.0 /
                              (SELECT COUNT(delivery_minutes) FROM orders), 2)
                 FROM orders WHERE delivery_minutes < 10)
            FROM orders
            """
        ).fetchone()
        check((overall, strict) == (79.01, 57.75),
              f"Unexpected SLA boundary values: {(overall, strict)}")
        top_slow = [row[0] for row in connection.execute(
            """
            SELECT order_id FROM orders
            WHERE status = 'Delivered'
            ORDER BY delivery_minutes DESC, order_id ASC
            LIMIT 5
            """
        )]
        check(top_slow == [616, 762, 2565, 3337, 602],
              f"Unexpected slowest orders: {top_slow}")

        for filename in (
            "verify.sql",
            "01_foundations.sql",
            "02_aggregation_joins.sql",
            "03_segments.sql",
            "04_trend.sql",
        ):
            statement = ""
            for line in (ROOT / filename).read_text(encoding="utf-8").splitlines():
                statement += line + "\n"
                if sqlite3.complete_statement(statement):
                    if statement.strip():
                        connection.execute(statement).fetchall()
                    statement = ""
            check(not statement.strip(), f"Incomplete SQL statement in {filename}")
    finally:
        connection.close()

    schemas_and_counts = {
        "cluster_band_cells.csv": (
            ["city", "cluster", "band", "cell_label", "delivered_orders",
             "within_sla_orders", "compliance_pct", "avg_minutes",
             "rank_overall"], 24),
        "daily_compliance.csv": (
            ["order_date", "delivered_orders", "compliance_pct"], 28),
        "category_compliance.csv": (
            ["category", "delivered_orders", "compliance_pct"], 5),
        "kpi_summary.csv": (
            ["overall_compliance_pct", "first_7_days_pct", "last_7_days_pct"], 1),
        "focus_delivery_minutes.csv": (
            ["order_id", "city", "cluster", "band", "delivery_minutes"], 780),
    }
    results = {}
    for filename, (expected_headers, expected_count) in schemas_and_counts.items():
        headers, rows = read_csv(filename)
        check(headers == expected_headers, f"{filename} headers: {headers}")
        check(len(rows) == expected_count,
              f"{filename} has {len(rows)} rows, expected {expected_count}")
        results[filename] = rows

    cells = results["cluster_band_cells.csv"]
    check(
        [(row["cell_label"], row["compliance_pct"]) for row in cells[:3]]
        == [
            ("Whitefield - Lunch", "42.63"),
            ("Andheri - Evening", "48.49"),
            ("Koramangala - Evening", "59.54"),
        ],
        "Unexpected bottleneck cells",
    )
    kpi = results["kpi_summary.csv"][0]
    check(
        (kpi["overall_compliance_pct"], kpi["first_7_days_pct"],
         kpi["last_7_days_pct"]) == ("79.01", "80.97", "76.14"),
        f"Unexpected KPI summary: {kpi}",
    )
    daily = results["daily_compliance.csv"]
    check(
        (daily[0]["compliance_pct"], daily[-1]["compliance_pct"])
        == ("76.5", "73.91"),
        "Unexpected first/last daily compliance values",
    )
    focus = results["focus_delivery_minutes.csv"]
    focus_counts = {}
    for row in focus:
        key = (row["cluster"], row["band"])
        focus_counts[key] = focus_counts.get(key, 0) + 1
    check(
        focus_counts == {
            ("Andheri", "Evening"): 332,
            ("Thane", "Morning"): 197,
            ("Whitefield", "Lunch"): 251,
        },
        f"Unexpected focus cell row counts: {focus_counts}",
    )

    metrics = {}
    for label, key in (
        ("Andheri - Evening", ("Andheri", "Evening")),
        ("Whitefield - Lunch", ("Whitefield", "Lunch")),
        ("Thane - Morning", ("Thane", "Morning")),
    ):
        values = [
            int(row["delivery_minutes"])
            for row in focus
            if (row["cluster"], row["band"]) == key
        ]
        n = len(values)
        p_within = sum(value <= 10 for value in values) / n
        p_strict = sum(value < 10 for value in values) / n
        metrics[label] = {
            "n": n,
            "median": statistics.median(values),
            "sd": statistics.stdev(values),
            "p_within": p_within,
            "p_strict": p_strict,
        }
    check(
        (metrics["Andheri - Evening"]["n"],
         metrics["Andheri - Evening"]["median"]) == (332, 11),
        "Unexpected Andheri - Evening summary",
    )
    check(
        (metrics["Whitefield - Lunch"]["n"],
         metrics["Whitefield - Lunch"]["median"]) == (251, 11),
        "Unexpected Whitefield - Lunch summary",
    )
    check(
        (metrics["Thane - Morning"]["n"],
         metrics["Thane - Morning"]["median"]) == (197, 8),
        "Unexpected Thane - Morning summary",
    )
    for label, values in metrics.items():
        cell = next(row for row in cells if row["cell_label"] == label)
        check(round(values["p_within"] * 100, 2) == float(cell["compliance_pct"]),
              f"Part C reconciliation failed for {label}")

    workbook_path = ROOT / "sla_statistics.xlsx"
    check(workbook_path.exists(), "Missing sla_statistics.xlsx")
    workbook = load_workbook(workbook_path, data_only=False)
    check(
        workbook.sheetnames == ["Focus Minutes", "Cells", "Cell Stats"],
        f"Unexpected workbook sheets: {workbook.sheetnames}",
    )
    check(workbook["Focus Minutes"].max_row == 781,
          "Focus Minutes must have 780 data rows")
    check(workbook["Cells"].max_row == 25,
          "Cells must have 24 data rows")
    stats_sheet = workbook["Cell Stats"]
    for row_number in range(2, 5):
        check(
            all(
                isinstance(stats_sheet.cell(row_number, column).value, str)
                and stats_sheet.cell(row_number, column).value.startswith("=")
                for column in range(2, 19)
            ),
            f"Missing formula in Cell Stats row {row_number}",
        )
    check(
        "XLOOKUP(" in stats_sheet["Q2"].value,
        "Cell Stats reconciliation must use XLOOKUP",
    )
    check(
        stats_sheet["U11"].value == '=COUNTIF(U3:X8,"<60")'
        and stats_sheet["U12"].value == '=COUNTIF(U3:X8,"<80")',
        "Heat table COUNTIF summaries are missing",
    )
    check(
        len(stats_sheet.conditional_formatting) == 1,
        "Expected below-60 and 60-to-under-80 conditional formatting",
    )

    report_words = len(
        (ROOT / "docs" / "one_page_report.md").read_text(encoding="utf-8").split()
    )
    check(report_words <= 350, f"One-page report has {report_words} words")
    print("All database and CSV acceptance checks passed.")


if __name__ == "__main__":
    main()

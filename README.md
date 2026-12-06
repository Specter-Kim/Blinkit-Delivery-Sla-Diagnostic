# 10-Minute Delivery SLA Diagnostic

## Project overview

This repository turns a simulated four-week order dataset into a weekly operating review for Mumbai and Bengaluru. Instead of stopping at a single city average, it highlights which cluster-and-hour cells fall short of the delivery promise, checks the numbers against the same source exports, and frames the evidence for a targeted decision.

The analysis period is **2026-10-05 through 2026-11-01**. Every order is simulated for this exercise; the dataset is not a description of real Blinkit operations.

## Decision and KPI

The regional operations director needs to decide whether to test staffing or rider-capacity changes in specific cells, or hold back promotions there. The review cadence is weekly.

**Sub-10-Minute Compliance** is the share of delivered orders with `delivery_minutes <= 10`:

```text
SUM(within_sla) * 100.0 / COUNT(delivery_minutes)
```

Exactly 10 minutes counts as on time. Cancelled orders have no delivery time and are excluded. The target is **at least 80% in every cluster × hour-band cell**. The analysis uses `order_date`; the KPI owner is the regional operations director.

## Verified snapshot

| Measure | Result |
|---|---:|
| Overall compliance (`<= 10`) | 79.01% |
| Strict-boundary comparison (`< 10`) | 57.75% |
| First 7 days | 80.97% |
| Last 7 days | 76.14% |
| Lowest cell: Whitefield - Lunch | 42.63% (251 delivered orders) |
| Next lowest: Andheri - Evening | 48.49% (332 delivered orders) |
| Third lowest: Koramangala - Evening | 59.54% (304 delivered orders) |
| Lowest category: Fruits & Vegetables | 62.40% |

These are diagnostic signals, not explanations of cause. The data do not include rider availability, route conditions, inventory, weather, or intervention history.

## Solution workflow

1. **Fix the question and measurement.** `docs/requirements.md` records stakeholder needs, the delivered-only denominator, the inclusive 10-minute boundary, and the decision scope.
2. **Build and segment the fixed dataset.** `generate_data.py` creates the seeded SQLite database. `verify.sql` checks its size and status split. The numbered SQL files calculate overall, city, cluster, band, category, cell, and daily results; `export_data.py` writes the five source CSVs.
3. **Reconcile the focus cells.** `build_workbook.py` imports the exact Part B CSVs into `sla_statistics.xlsx`, calculates descriptive statistics and empirical probabilities, and includes a compliance heat table.
4. **Turn evidence into a review.** `docs/dashboard_spec.md` specifies the Tableau views and story; `docs/one_page_report.md` summarizes the decision; `docs/decision_playbook.md` describes a cautious weekly follow-up.
5. **Validate the package.** `validate_deliverable.py` checks database and CSV checkpoints, spreadsheet formulas, report length, SQL syntax, and the hashes in `data_artifact_hashes.sha256`.

## Rebuild and validate

Use Python 3.9 or newer. SQLite 3.25+ is needed for the window functions.

```powershell
python generate_data.py
python export_data.py
python build_workbook.py
python validate_deliverable.py
```

The generator replaces `blinkit_sla.db`, and the exporter rewrites the CSVs; do not edit those artifacts by hand or alter the seed and fixed inputs. The hash manifest makes any change to the database or exported data fail validation. Open the workbook in Excel or Google Sheets to recalculate its formulas.

## Repository map

```text
.
├── docs/
│   ├── decision_playbook.md
│   ├── dashboard_spec.md
│   ├── one_page_report.md
│   └── requirements.md
├── 01_foundations.sql
├── 02_aggregation_joins.sql
├── 03_segments.sql
├── 04_trend.sql
├── ai_log.md
├── blinkit_sla.db
├── build_workbook.py
├── category_compliance.csv
├── cluster_band_cells.csv
├── data_artifact_hashes.sha256
├── daily_compliance.csv
├── export_data.py
├── focus_delivery_minutes.csv
├── generate_data.py
├── kpi_summary.csv
├── sla_statistics.xlsx
├── validate_deliverable.py
└── verify.sql
```

The dashboard deliverable is the written specification; no dashboard is published. All project artifacts are on the `main` branch.

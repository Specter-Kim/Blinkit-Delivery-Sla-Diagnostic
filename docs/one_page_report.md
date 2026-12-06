# One-page decision report

## Headline
79.01% met the 10-minute promise; Whitefield - Lunch (42.63%) and Andheri - Evening (48.49%) are the priority cells.

## Audience and timeline
Regional operations director; weekly review. Data: 2026-10-05–2026-11-01. Decide on a pilot by 2026-12-13; KPI deadline: 2027-03-31.

## Data source and period
Simulated `orders` in `blinkit_sla.db`; 5,616 delivered orders, 384 cancellations. Compliance counts delivered orders at `delivery_minutes <= 10`.

## Decision required
The director must choose whether to trial staffing/rider changes or limit promotions in specific cells instead of adding riders city-wide.

## What we found
- Overall: 79.01%, 0.99 points below the 80% target; strict `< 10` would give 57.75%.
- Lowest cells: Whitefield - Lunch 42.63% (n=251), Andheri - Evening 48.49% (n=332), Koramangala - Evening 59.54% (n=304).
- Mumbai is 79.89%, Bengaluru 78.14%; Whitefield cluster is 72.63%, Thane 85.03%.
- Last 7 days: 76.14%, 4.83 points below first 7 days at 80.97%.
- Fruits & Vegetables is 62.40% versus Household at 81.63%. Andheri - Evening mean 11.95 min, median 11, SD 3.71 (n=332); Whitefield - Lunch median 11, SD 1.82 (n=251).

## Evidence
`cluster_band_cells.csv`; `daily_compliance.csv`; `category_compliance.csv`; `kpi_summary.csv`; `focus_delivery_minutes.csv`; `sla_statistics.xlsx`; SQL files `02_aggregation_joins.sql` and `03_segments.sql`.

## Recommendation
- **Start** a limited staffing/rider trial for Whitefield - Lunch (42.63%).
- **Review** Andheri - Evening roster and promotions (48.49%; median 11 min).
- **Compare** Koramangala - Evening with its stronger bands before expanding a trial (59.54%; cause unknown).
- **Review** Fruits & Vegetables separately (62.40%; cause unknown).

## Next steps
Regional operations director: choose pilot by 2026-12-13. Rider-fleet lead and affected dark-store managers: propose time-banded trial by 2026-12-20. Data/analytics lead: reconcile weekly KPI by 2027-03-31.

## Limitations
Records are simulated. Rider supply, order load, routes, inventory, weather, and interventions are absent; cause unknown. Daily samples are about 200 delivered orders, so daily rates are noisy. Category comparisons are descriptive, not causal; workbook 95% intervals describe mean minutes, not compliance.

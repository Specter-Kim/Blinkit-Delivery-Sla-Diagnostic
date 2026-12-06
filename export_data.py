import csv
import sqlite3
from pathlib import Path


ROOT = Path(__file__).resolve().parent
DATABASE = ROOT / "blinkit_sla.db"

CELL_METRICS = """
WITH cell_metrics AS (
    SELECT
        ds.city,
        ds.cluster,
        h.band,
        ds.cluster || ' - ' || h.band AS cell_label,
        COUNT(o.delivery_minutes) AS delivered_orders,
        SUM(o.within_sla) AS within_sla_orders,
        ROUND(SUM(o.within_sla) * 100.0 / COUNT(o.delivery_minutes), 2)
            AS compliance_pct,
        ROUND(AVG(o.delivery_minutes), 2) AS avg_minutes
    FROM orders AS o
    INNER JOIN dark_stores AS ds ON ds.store_id = o.store_id
    INNER JOIN hour_bands AS h
        ON STRFTIME('%H', o.order_ts) = h.hour_text
    WHERE o.status = 'Delivered'
    GROUP BY ds.city, ds.cluster, h.band
    HAVING COUNT(o.delivery_minutes) >= 150
),
ranked_cells AS (
    SELECT *,
        RANK() OVER (PARTITION BY city ORDER BY compliance_pct ASC)
            AS rank_in_city,
        RANK() OVER (ORDER BY compliance_pct ASC) AS rank_overall
    FROM cell_metrics
)
"""


def export_csv(connection, filename, query, columns):
    rows = connection.execute(query).fetchall()
    with (ROOT / filename).open("w", encoding="utf-8", newline="") as output:
        writer = csv.writer(output)
        writer.writerow(columns)
        writer.writerows(rows)
    print(f"{filename}: {len(rows)} rows")


def main():
    if not DATABASE.exists():
        raise FileNotFoundError("Run generate_data.py before exporting CSV files.")

    connection = sqlite3.connect(DATABASE)
    try:
        export_csv(
            connection,
            "cluster_band_cells.csv",
            CELL_METRICS
            + """
            SELECT city, cluster, band, cell_label, delivered_orders,
                   within_sla_orders, compliance_pct, avg_minutes, rank_overall
            FROM ranked_cells
            ORDER BY rank_overall, city, cluster, band
            """,
            [
                "city",
                "cluster",
                "band",
                "cell_label",
                "delivered_orders",
                "within_sla_orders",
                "compliance_pct",
                "avg_minutes",
                "rank_overall",
            ],
        )

        export_csv(
            connection,
            "daily_compliance.csv",
            """
            SELECT order_date,
                   COUNT(delivery_minutes) AS delivered_orders,
                   ROUND(SUM(within_sla) * 100.0 / COUNT(delivery_minutes), 2)
                       AS compliance_pct
            FROM orders
            WHERE status = 'Delivered'
            GROUP BY order_date
            ORDER BY order_date
            """,
            ["order_date", "delivered_orders", "compliance_pct"],
        )

        export_csv(
            connection,
            "category_compliance.csv",
            """
            SELECT category,
                   COUNT(delivery_minutes) AS delivered_orders,
                   ROUND(SUM(within_sla) * 100.0 / COUNT(delivery_minutes), 2)
                       AS compliance_pct
            FROM orders
            WHERE status = 'Delivered'
            GROUP BY category
            ORDER BY compliance_pct ASC
            """,
            ["category", "delivered_orders", "compliance_pct"],
        )

        export_csv(
            connection,
            "kpi_summary.csv",
            """
            SELECT
                (SELECT ROUND(SUM(within_sla) * 100.0 /
                              COUNT(delivery_minutes), 2)
                 FROM orders WHERE status = 'Delivered')
                    AS overall_compliance_pct,
                (SELECT ROUND(SUM(within_sla) * 100.0 /
                              COUNT(delivery_minutes), 2)
                 FROM orders
                 WHERE status = 'Delivered'
                   AND order_date BETWEEN '2026-10-05' AND '2026-10-11')
                    AS first_7_days_pct,
                (SELECT ROUND(SUM(within_sla) * 100.0 /
                              COUNT(delivery_minutes), 2)
                 FROM orders
                 WHERE status = 'Delivered'
                   AND order_date BETWEEN '2026-10-26' AND '2026-11-01')
                    AS last_7_days_pct
            """,
            [
                "overall_compliance_pct",
                "first_7_days_pct",
                "last_7_days_pct",
            ],
        )

        export_csv(
            connection,
            "focus_delivery_minutes.csv",
            CELL_METRICS
            + """
            , selected_cells AS (
                SELECT city, cluster, band, rank_overall
                FROM ranked_cells
                WHERE rank_in_city = 1
                UNION
                SELECT city, cluster, band, rank_overall
                FROM ranked_cells
                WHERE rank_overall = (SELECT MAX(rank_overall) FROM ranked_cells)
            )
            SELECT o.order_id, s.city, s.cluster, s.band, o.delivery_minutes
            FROM selected_cells AS s
            INNER JOIN dark_stores AS ds
                ON ds.city = s.city AND ds.cluster = s.cluster
            INNER JOIN orders AS o
                ON o.store_id = ds.store_id AND o.status = 'Delivered'
            INNER JOIN hour_bands AS h
                ON STRFTIME('%H', o.order_ts) = h.hour_text
               AND h.band = s.band
            ORDER BY s.cluster, s.band, o.order_id
            """,
            ["order_id", "city", "cluster", "band", "delivery_minutes"],
        )
    finally:
        connection.close()


if __name__ == "__main__":
    main()

"""
table_maintenance.py
====================
Scheduled Delta table maintenance for all AgroGuard tables.
Runs OPTIMIZE (bin-packing + Z-ORDER), VACUUM (old file cleanup),
and ANALYZE (statistics refresh) to keep query performance high
and storage costs low.

Schedule: run weekly (or after large batch loads) via the Databricks workflow.
"""

# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------
# Retention period for VACUUM (hours).  Default Delta minimum is 168 h (7 days).
VACUUM_RETENTION_HOURS = 168

# Tables to maintain, with optional Z-ORDER columns
TABLES = [
    {
        "name": "agroguard.bronze.market_prices_raw",
        "zorder": ["commodity"],
    },
    {
        "name": "agroguard.silver.market_prices",
        "zorder": ["commodity", "report_date"],
    },
    {
        "name": "agroguard.gold.food_security_summary",
        "zorder": ["commodity", "report_date"],
    },
    {
        "name": "agroguard.gold.food_stress_alerts",
        "zorder": ["commodity", "report_date"],
    },
    {
        "name": "agroguard.gold.price_forecasts",
        "zorder": ["commodity", "ds"],
    },
    {
        "name": "agroguard.gold.commodity_indices",
        "zorder": ["global_commodity", "index_date"],
    },
    {
        "name": "agroguard.gold.global_indices",
        "zorder": ["global_commodity", "index_date"],
    },
]


# ---------------------------------------------------------------------------
# Maintenance functions
# ---------------------------------------------------------------------------
def optimize_table(table_name: str, zorder_cols: list[str] | None = None):
    """Run OPTIMIZE (and optional ZORDER) on a Delta table."""
    try:
        if zorder_cols:
            cols = ", ".join(zorder_cols)
            spark.sql(f"OPTIMIZE {table_name} ZORDER BY ({cols})")
            print(f"[OPTIMIZE] {table_name} — ZORDER BY ({cols})")
        else:
            spark.sql(f"OPTIMIZE {table_name}")
            print(f"[OPTIMIZE] {table_name}")
    except Exception as e:
        print(f"[WARN] OPTIMIZE failed for {table_name}: {e}")


def vacuum_table(table_name: str, retention_hours: int = VACUUM_RETENTION_HOURS):
    """Remove old data files beyond the retention period."""
    try:
        spark.sql(f"VACUUM {table_name} RETAIN {retention_hours} HOURS")
        print(f"[VACUUM] {table_name} — retained {retention_hours}h")
    except Exception as e:
        print(f"[WARN] VACUUM failed for {table_name}: {e}")


def analyze_table(table_name: str):
    """Refresh table statistics for the query optimiser."""
    try:
        spark.sql(f"ANALYZE TABLE {table_name} COMPUTE STATISTICS")
        print(f"[ANALYZE] {table_name}")
    except Exception as e:
        print(f"[WARN] ANALYZE failed for {table_name}: {e}")


# ---------------------------------------------------------------------------
# Entry-point
# ---------------------------------------------------------------------------
def run_maintenance():
    """Run full maintenance cycle on all configured tables."""
    print("=" * 60)
    print("AgroGuard — Delta Table Maintenance")
    print("=" * 60)

    for tbl in TABLES:
        name = tbl["name"]
        zorder = tbl.get("zorder")

        # Check the table actually exists before running commands
        try:
            spark.sql(f"DESCRIBE TABLE {name}")
        except Exception:
            print(f"[SKIP] {name} does not exist yet")
            continue

        optimize_table(name, zorder)
        vacuum_table(name)
        analyze_table(name)
        print()

    print("=" * 60)
    print("Maintenance complete")
    print("=" * 60)


if __name__ == "__main__":
    run_maintenance()

"""Safe Read-Only SQLite Executive Sales & Inventory BI Analytics Engine.

Zero-dependency Python 3.10+ reference implementation for Learn AI Academy
(MIT #32 — learnai-30-practical-ai-projects).

Features:
- Real in-memory SQLite (`sqlite3`) star-schema sales & inventory database.
- Dual-layer safe read-only SQL executor (lexical/AST statement guard PLUS
  native SQLite `set_authorizer` read-only enforcement blocking INSERT/UPDATE/
  DELETE/DROP/ALTER/ATTACH/PRAGMA).
- Executive branch KPI rollups, gross margin reporting, and inventory reorder
  alerts with days-of-cover calculations.
"""

from __future__ import annotations

import re
import sqlite3
from dataclasses import dataclass
from typing import Any, Sequence

_FORBIDDEN_SQL_RE = re.compile(
    r"\b(INSERT|UPDATE|DELETE|DROP|ALTER|CREATE|REPLACE|TRUNCATE|PRAGMA|ATTACH|DETACH|VACUUM|REINDEX|BEGIN|COMMIT|ROLLBACK|SAVEPOINT|RELEASE|LOAD_EXTENSION)\b",
    re.IGNORECASE,
)

_SQLITE_READONLY_ALLOWED_ACTIONS: frozenset[int] = frozenset(
    {
        sqlite3.SQLITE_SELECT,
        sqlite3.SQLITE_READ,
        sqlite3.SQLITE_FUNCTION,
    }
)


class UnsafeSqlError(ValueError):
    """Raised when a user or AI-generated SQL statement violates read-only policy."""


@dataclass(frozen=True)
class BranchKpi:
    """Aggregated financial KPIs for a single retail/enterprise branch."""

    branch_name: str
    country: str
    orders_count: int
    units_sold: int
    revenue_usd: float
    cogs_usd: float
    gross_profit_usd: float
    gross_margin_pct: float
    avg_order_value_usd: float


@dataclass(frozen=True)
class ReorderAlert:
    """Inventory replenishment alert for a SKU at or below reorder point."""

    sku: str
    product_name: str
    branch_name: str
    stock_on_hand: int
    reorder_point: int
    avg_daily_sales: float
    days_of_cover: float
    recommended_order_qty: int
    severity: str  # CRITICAL | WARNING


DEFAULT_SALES_SEED: tuple[tuple[Any, ...], ...] = (
    ("ORD-1001", "Cairo New Cairo", "EG", "2026-11-01", "SKU-AC-15", "Inverter AC 1.5HP", "Appliances", 4, 620.0, 430.0),
    ("ORD-1002", "Cairo New Cairo", "EG", "2026-11-04", "SKU-TV-55", "4K Smart TV 55in", "Electronics", 6, 480.0, 340.0),
    ("ORD-1003", "Riyadh Olaya", "SA", "2026-11-02", "SKU-AC-15", "Inverter AC 1.5HP", "Appliances", 10, 680.0, 440.0),
    ("ORD-1004", "Riyadh Olaya", "SA", "2026-11-06", "SKU-FR-400", "No-Frost Fridge 400L", "Appliances", 5, 790.0, 520.0),
    ("ORD-1005", "Dubai Marina", "AE", "2026-11-03", "SKU-TV-55", "4K Smart TV 55in", "Electronics", 8, 540.0, 350.0),
    ("ORD-1006", "Dubai Marina", "AE", "2026-11-08", "SKU-WM-9K", "Front-Load Washer 9kg", "Appliances", 6, 610.0, 410.0),
    ("ORD-1007", "Doha West Bay", "QA", "2026-11-05", "SKU-FR-400", "No-Frost Fridge 400L", "Appliances", 4, 820.0, 530.0),
    ("ORD-1008", "Jeddah Red Sea", "SA", "2026-11-07", "SKU-WM-9K", "Front-Load Washer 9kg", "Appliances", 5, 595.0, 405.0),
)

DEFAULT_INVENTORY_SEED: tuple[tuple[Any, ...], ...] = (
    ("SKU-AC-15", "Inverter AC 1.5HP", "Cairo New Cairo", 6, 15, 2.5, 430.0),
    ("SKU-TV-55", "4K Smart TV 55in", "Cairo New Cairo", 28, 12, 1.8, 340.0),
    ("SKU-AC-15", "Inverter AC 1.5HP", "Riyadh Olaya", 4, 20, 3.2, 440.0),
    ("SKU-FR-400", "No-Frost Fridge 400L", "Riyadh Olaya", 14, 15, 1.5, 520.0),
    ("SKU-TV-55", "4K Smart TV 55in", "Dubai Marina", 30, 15, 2.0, 350.0),
    ("SKU-WM-9K", "Front-Load Washer 9kg", "Dubai Marina", 0, 10, 1.6, 410.0),
    ("SKU-FR-400", "No-Frost Fridge 400L", "Doha West Bay", 9, 10, 1.2, 530.0),
    ("SKU-WM-9K", "Front-Load Washer 9kg", "Jeddah Red Sea", 22, 12, 1.4, 405.0),
)


def _strip_sql_comments(sql: str) -> str:
    no_block = re.sub(r"/\*.*?\*/", " ", sql, flags=re.DOTALL)
    no_line = re.sub(r"--[^\n]*", " ", no_block)
    return no_line.strip()


def validate_readonly_sql(sql: str) -> str:
    """Validate that SQL is a single read-only SELECT or CTE SELECT query."""
    cleaned = _strip_sql_comments(sql)
    if not cleaned:
        raise UnsafeSqlError("Empty SQL query is not allowed.")

    # Allow a single optional trailing semicolon, block stacked queries
    without_trailing_semi = cleaned[:-1].strip() if cleaned.endswith(";") else cleaned
    if ";" in without_trailing_semi:
        raise UnsafeSqlError("Multiple SQL statements are forbidden in read-only BI mode.")

    if not re.match(r"^(?:SELECT|WITH)\b", without_trailing_semi, re.IGNORECASE):
        raise UnsafeSqlError("Only SELECT (or WITH ... SELECT) read-only queries are permitted.")

    forbidden_match = _FORBIDDEN_SQL_RE.search(without_trailing_semi)
    if forbidden_match:
        raise UnsafeSqlError(
            f"Forbidden SQL keyword '{forbidden_match.group(1).upper()}' blocked by read-only policy."
        )

    return without_trailing_semi


def _readonly_authorizer(
    action: int,
    arg1: str | None,
    arg2: str | None,
    dbname: str | None,
    source: str | None,
) -> int:
    if action in _SQLITE_READONLY_ALLOWED_ACTIONS:
        return sqlite3.SQLITE_OK
    return sqlite3.SQLITE_DENY


class SqlBiAnalyticsEngine:
    """In-memory SQLite executive BI & inventory analytics engine."""

    def __init__(self, seed_default_data: bool = True) -> None:
        self._conn = sqlite3.connect(":memory:")
        self._conn.row_factory = sqlite3.Row
        self._init_schema()
        if seed_default_data:
            self.seed_rows(DEFAULT_SALES_SEED, DEFAULT_INVENTORY_SEED)

    def _init_schema(self) -> None:
        cur = self._conn.cursor()
        cur.executescript(
            """
            CREATE TABLE sales (
                order_id TEXT PRIMARY KEY,
                branch_name TEXT NOT NULL,
                country TEXT NOT NULL,
                order_date TEXT NOT NULL,
                sku TEXT NOT NULL,
                product_name TEXT NOT NULL,
                category TEXT NOT NULL,
                quantity INTEGER NOT NULL CHECK(quantity > 0),
                unit_price_usd REAL NOT NULL CHECK(unit_price_usd >= 0),
                unit_cost_usd REAL NOT NULL CHECK(unit_cost_usd >= 0)
            );

            CREATE TABLE inventory (
                sku TEXT NOT NULL,
                product_name TEXT NOT NULL,
                branch_name TEXT NOT NULL,
                stock_on_hand INTEGER NOT NULL CHECK(stock_on_hand >= 0),
                reorder_point INTEGER NOT NULL CHECK(reorder_point >= 0),
                avg_daily_sales REAL NOT NULL CHECK(avg_daily_sales >= 0),
                unit_cost_usd REAL NOT NULL CHECK(unit_cost_usd >= 0),
                PRIMARY KEY (sku, branch_name)
            );
            """
        )
        self._conn.commit()

    def seed_rows(
        self,
        sales_rows: Sequence[tuple[Any, ...]] = (),
        inventory_rows: Sequence[tuple[Any, ...]] = (),
    ) -> None:
        """Insert seed sales and inventory rows into the in-memory database."""
        cur = self._conn.cursor()
        if sales_rows:
            cur.executemany(
                """
                INSERT OR REPLACE INTO sales (
                    order_id, branch_name, country, order_date, sku,
                    product_name, category, quantity, unit_price_usd, unit_cost_usd
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                sales_rows,
            )
        if inventory_rows:
            cur.executemany(
                """
                INSERT OR REPLACE INTO inventory (
                    sku, product_name, branch_name, stock_on_hand,
                    reorder_point, avg_daily_sales, unit_cost_usd
                ) VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                inventory_rows,
            )
        self._conn.commit()

    def execute_readonly_query(
        self,
        sql: str,
        params: Sequence[Any] = (),
        max_rows: int = 200,
    ) -> list[dict[str, Any]]:
        """Execute a validated read-only SQL query with SQLite authorizer protection."""
        safe_sql = validate_readonly_sql(sql)
        self._conn.set_authorizer(_readonly_authorizer)
        try:
            cur = self._conn.execute(safe_sql, params)
            rows = cur.fetchmany(max_rows)
            return [dict(row) for row in rows]
        except sqlite3.DatabaseError as exc:
            raise UnsafeSqlError(f"SQLite read-only execution blocked or failed: {exc}") from exc
        finally:
            self._conn.set_authorizer(None)

    def branch_kpi_summary(self) -> list[BranchKpi]:
        """Return revenue, COGS, gross profit, margin %, and AOV per branch."""
        rows = self.execute_readonly_query(
            """
            SELECT
                branch_name,
                country,
                COUNT(order_id) AS orders_count,
                SUM(quantity) AS units_sold,
                ROUND(SUM(quantity * unit_price_usd), 2) AS revenue_usd,
                ROUND(SUM(quantity * unit_cost_usd), 2) AS cogs_usd
            FROM sales
            GROUP BY branch_name, country
            ORDER BY revenue_usd DESC
            """
        )
        results: list[BranchKpi] = []
        for row in rows:
            rev = float(row["revenue_usd"] or 0.0)
            cogs = float(row["cogs_usd"] or 0.0)
            gp = round(rev - cogs, 2)
            margin = round((gp / rev) * 100.0, 2) if rev > 0 else 0.0
            orders = int(row["orders_count"])
            aov = round(rev / orders, 2) if orders > 0 else 0.0
            results.append(
                BranchKpi(
                    branch_name=str(row["branch_name"]),
                    country=str(row["country"]),
                    orders_count=orders,
                    units_sold=int(row["units_sold"]),
                    revenue_usd=rev,
                    cogs_usd=cogs,
                    gross_profit_usd=gp,
                    gross_margin_pct=margin,
                    avg_order_value_usd=aov,
                )
            )
        return results

    def overall_gross_margin(self) -> dict[str, float]:
        """Compute portfolio-wide revenue, COGS, gross profit, and gross margin %."""
        rows = self.execute_readonly_query(
            """
            SELECT
                ROUND(COALESCE(SUM(quantity * unit_price_usd), 0.0), 2) AS revenue_usd,
                ROUND(COALESCE(SUM(quantity * unit_cost_usd), 0.0), 2) AS cogs_usd,
                COALESCE(SUM(quantity), 0) AS total_units
            FROM sales
            """
        )
        row = rows[0]
        rev = float(row["revenue_usd"])
        cogs = float(row["cogs_usd"])
        gp = round(rev - cogs, 2)
        margin_pct = round((gp / rev) * 100.0, 2) if rev > 0 else 0.0
        return {
            "revenue_usd": rev,
            "cogs_usd": cogs,
            "gross_profit_usd": gp,
            "gross_margin_pct": margin_pct,
            "total_units": float(row["total_units"]),
        }

    def reorder_alerts(self, target_cover_days: int = 14) -> list[ReorderAlert]:
        """Identify SKUs at or below reorder point with replenishment quantities."""
        rows = self.execute_readonly_query(
            """
            SELECT
                sku, product_name, branch_name,
                stock_on_hand, reorder_point, avg_daily_sales
            FROM inventory
            WHERE stock_on_hand <= reorder_point
            ORDER BY stock_on_hand ASC, avg_daily_sales DESC
            """
        )
        alerts: list[ReorderAlert] = []
        for row in rows:
            stock = int(row["stock_on_hand"])
            reorder_pt = int(row["reorder_point"])
            daily = float(row["avg_daily_sales"])
            days_cover = round(stock / daily, 1) if daily > 0 else 999.0
            target_stock = max(reorder_pt * 2, int(round(daily * target_cover_days)))
            recommended_qty = max(target_stock - stock, 1)
            severity = "CRITICAL" if stock == 0 or days_cover <= 3.0 else "WARNING"
            alerts.append(
                ReorderAlert(
                    sku=str(row["sku"]),
                    product_name=str(row["product_name"]),
                    branch_name=str(row["branch_name"]),
                    stock_on_hand=stock,
                    reorder_point=reorder_pt,
                    avg_daily_sales=daily,
                    days_of_cover=days_cover,
                    recommended_order_qty=recommended_qty,
                    severity=severity,
                )
            )
        return alerts

    def close(self) -> None:
        self._conn.close()

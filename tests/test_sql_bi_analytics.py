"""Tests for Safe Read-Only SQLite Executive Sales & Inventory BI Engine."""

from __future__ import annotations

import pytest

from learnai_30.sql_bi_analytics import (
    SqlBiAnalyticsEngine,
    UnsafeSqlError,
    validate_readonly_sql,
)


def test_branch_kpi_summary_and_ordering() -> None:
    engine = SqlBiAnalyticsEngine(seed_default_data=True)
    try:
        kpis = engine.branch_kpi_summary()
        assert len(kpis) == 5
        # Ordered descending by revenue
        revs = [k.revenue_usd for k in kpis]
        assert revs == sorted(revs, reverse=True)
        # Riyadh Olaya: 10*680 + 5*790 = 10,750 USD
        top = kpis[0]
        assert top.branch_name == "Riyadh Olaya"
        assert top.revenue_usd == pytest.approx(10_750.0)
        assert top.cogs_usd == pytest.approx(7_000.0)
        assert top.gross_profit_usd == pytest.approx(3_750.0)
        assert top.gross_margin_pct == pytest.approx(34.88, abs=0.05)
    finally:
        engine.close()


def test_overall_gross_margin() -> None:
    engine = SqlBiAnalyticsEngine(seed_default_data=True)
    try:
        summary = engine.overall_gross_margin()
        assert summary["revenue_usd"] > summary["cogs_usd"] > 0
        expected_margin = round(
            ((summary["revenue_usd"] - summary["cogs_usd"]) / summary["revenue_usd"]) * 100.0, 2
        )
        assert summary["gross_margin_pct"] == pytest.approx(expected_margin)
    finally:
        engine.close()


def test_reorder_alerts_detects_stockout_as_critical() -> None:
    engine = SqlBiAnalyticsEngine(seed_default_data=True)
    try:
        alerts = engine.reorder_alerts(target_cover_days=14)
        assert len(alerts) == 5
        # Out-of-stock Dubai washer must be first and CRITICAL
        first = alerts[0]
        assert first.sku == "SKU-WM-9K"
        assert first.branch_name == "Dubai Marina"
        assert first.stock_on_hand == 0
        assert first.severity == "CRITICAL"
        assert first.recommended_order_qty >= 20
    finally:
        engine.close()


def test_safe_select_and_cte_queries_work() -> None:
    engine = SqlBiAnalyticsEngine(seed_default_data=True)
    try:
        rows = engine.execute_readonly_query(
            """
            WITH country_rev AS (
                SELECT country, SUM(quantity * unit_price_usd) AS rev
                FROM sales
                GROUP BY country
            )
            SELECT country, rev FROM country_rev WHERE country = ?
            """,
            params=("SA",),
        )
        assert len(rows) == 1
        assert rows[0]["country"] == "SA"
        assert rows[0]["rev"] == pytest.approx(13_725.0)
    finally:
        engine.close()


@pytest.mark.parametrize(
    "bad_sql",
    [
        "DROP TABLE sales",
        "DELETE FROM sales WHERE country = 'EG'",
        "INSERT INTO sales VALUES ('X','B','EG','2026-01-01','S','P','C',1,1,1)",
        "UPDATE inventory SET stock_on_hand = 999",
        "PRAGMA table_info(sales)",
        "SELECT * FROM sales; DROP TABLE sales",
        "/* safe */ SELECT 1; DELETE FROM inventory",
        "ATTACH DATABASE ':memory:' AS hacked",
        "",
    ],
)
def test_readonly_guard_blocks_all_unsafe_sql(bad_sql: str) -> None:
    engine = SqlBiAnalyticsEngine(seed_default_data=True)
    try:
        with pytest.raises(UnsafeSqlError):
            engine.execute_readonly_query(bad_sql)
        # Ensure original rows remain completely intact
        assert len(engine.execute_readonly_query("SELECT order_id FROM sales")) == 8
    finally:
        engine.close()


def test_validate_readonly_sql_strips_trailing_semicolon() -> None:
    cleaned = validate_readonly_sql("-- monthly check\nSELECT COUNT(*) AS n FROM sales;")
    assert cleaned.upper().startswith("SELECT COUNT")
    assert ";" not in cleaned

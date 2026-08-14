"""
sql_queries.py
--------------
Runs SQL analysis over the sales database and returns clean pandas
DataFrames / dicts that the report generator can consume.
"""

import sqlite3
import os
import pandas as pd

DB_PATH = os.path.join(os.path.dirname(__file__), "..", "data", "sales.db")


def get_connection():
    return sqlite3.connect(DB_PATH)


def total_revenue(conn) -> float:
    query = "SELECT ROUND(SUM(quantity * unit_price), 2) AS revenue FROM sales"
    return pd.read_sql_query(query, conn)["revenue"].iloc[0]


def revenue_by_category(conn) -> pd.DataFrame:
    query = """
        SELECT p.category,
               ROUND(SUM(s.quantity * s.unit_price), 2) AS revenue,
               SUM(s.quantity) AS units_sold
        FROM sales s
        JOIN products p ON p.product_id = s.product_id
        GROUP BY p.category
        ORDER BY revenue DESC
    """
    return pd.read_sql_query(query, conn)


def top_products(conn, limit: int = 5) -> pd.DataFrame:
    query = f"""
        SELECT p.name,
               p.category,
               SUM(s.quantity) AS units_sold,
               ROUND(SUM(s.quantity * s.unit_price), 2) AS revenue
        FROM sales s
        JOIN products p ON p.product_id = s.product_id
        GROUP BY p.product_id
        ORDER BY revenue DESC
        LIMIT {limit}
    """
    return pd.read_sql_query(query, conn)


def low_stock_alerts(conn, threshold: int = 10) -> pd.DataFrame:
    query = f"""
        SELECT name, category, stock_qty
        FROM products
        WHERE stock_qty <= {threshold}
        ORDER BY stock_qty ASC
    """
    return pd.read_sql_query(query, conn)


def daily_revenue_trend(conn) -> pd.DataFrame:
    query = """
        SELECT sale_date,
               ROUND(SUM(quantity * unit_price), 2) AS revenue
        FROM sales
        GROUP BY sale_date
        ORDER BY sale_date ASC
    """
    return pd.read_sql_query(query, conn)


def week_over_week_growth(conn) -> float:
    df = daily_revenue_trend(conn)
    df["sale_date"] = pd.to_datetime(df["sale_date"])
    df = df.set_index("sale_date").resample("W")["revenue"].sum()
    if len(df) < 2:
        return 0.0
    last, prev = df.iloc[-1], df.iloc[-2]
    if prev == 0:
        return 0.0
    return round(((last - prev) / prev) * 100, 1)

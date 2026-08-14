"""
report_generator.py
--------------------
Main entry point. Runs SQL analysis over the sales database, generates an
AI-written executive summary, builds charts, and outputs a complete
Markdown report (with an embedded revenue trend chart) to /output.

Usage:
    python src/report_generator.py
"""

import os
import sys
from datetime import date

import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.dates as mdates

sys.path.append(os.path.dirname(__file__))

import sql_queries as q
from ai_summarizer import generate_summary

OUTPUT_DIR = os.path.join(os.path.dirname(__file__), "..", "output")


def build_chart(df, path):
    dates = pd.to_datetime(df["sale_date"])

    plt.figure(figsize=(8, 3.2))
    plt.plot(dates, df["revenue"], color="#1F4E5F", linewidth=1.8)
    plt.fill_between(dates, df["revenue"], color="#1F4E5F", alpha=0.08)
    plt.title("Daily Revenue Trend (Last 90 Days)", fontsize=12, weight="bold")

    ax = plt.gca()
    ax.xaxis.set_major_locator(mdates.WeekdayLocator(interval=1))
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%b %d"))
    plt.xticks(rotation=45, fontsize=8, ha="right")
    plt.yticks(fontsize=8)
    plt.ylabel("Revenue (₹)", fontsize=9)
    plt.tight_layout()
    plt.savefig(path, dpi=150)
    plt.close()


def gather_stats(conn):
    revenue = q.total_revenue(conn)
    by_cat = q.revenue_by_category(conn)
    top = q.top_products(conn, limit=5)
    low_stock = q.low_stock_alerts(conn, threshold=10)
    growth = q.week_over_week_growth(conn)

    return {
        "total_revenue": float(revenue),
        "top_category": {
            "category": by_cat.iloc[0]["category"],
            "revenue": float(by_cat.iloc[0]["revenue"]),
        },
        "revenue_by_category": by_cat.to_dict(orient="records"),
        "top_products": top.to_dict(orient="records"),
        "low_stock_items": low_stock.to_dict(orient="records"),
        "week_over_week_growth": growth,
    }


def render_markdown(stats, summary_text, chart_filename):
    lines = []
    lines.append(f"# Sales & Inventory Report")
    lines.append(f"*Generated on {date.today().isoformat()} — AI-Powered Sales Report Generator*\n")

    lines.append("## Executive Summary\n")
    lines.append(summary_text + "\n")

    lines.append("## Key Metrics\n")
    lines.append(f"- **Total Revenue:** ₹{stats['total_revenue']:,.2f}")
    lines.append(f"- **Week-over-Week Growth:** {stats['week_over_week_growth']}%")
    lines.append(f"- **Top Category:** {stats['top_category']['category']} "
                 f"(₹{stats['top_category']['revenue']:,.2f})\n")

    lines.append("## Revenue Trend\n")
    lines.append(f"![Revenue Trend]({chart_filename})\n")

    lines.append("## Revenue by Category\n")
    lines.append("| Category | Revenue (₹) | Units Sold |")
    lines.append("|---|---|---|")
    for row in stats["revenue_by_category"]:
        lines.append(f"| {row['category']} | {row['revenue']:,.2f} | {row['units_sold']} |")
    lines.append("")

    lines.append("## Top 5 Products\n")
    lines.append("| Product | Category | Units Sold | Revenue (₹) |")
    lines.append("|---|---|---|---|")
    for row in stats["top_products"]:
        lines.append(f"| {row['name']} | {row['category']} | {row['units_sold']} | {row['revenue']:,.2f} |")
    lines.append("")

    lines.append("## Low Stock Alerts\n")
    if stats["low_stock_items"]:
        lines.append("| Product | Category | Stock Remaining |")
        lines.append("|---|---|---|")
        for row in stats["low_stock_items"]:
            lines.append(f"| {row['name']} | {row['category']} | {row['stock_qty']} |")
    else:
        lines.append("No products are currently below the low-stock threshold.")

    return "\n".join(lines)


def main():
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    conn = q.get_connection()

    stats = gather_stats(conn)

    trend_df = q.daily_revenue_trend(conn)
    chart_path = os.path.join(OUTPUT_DIR, "revenue_trend.png")
    build_chart(trend_df, chart_path)

    summary_text = generate_summary(stats)

    report_md = render_markdown(stats, summary_text, "revenue_trend.png")
    report_path = os.path.join(OUTPUT_DIR, "sales_report.md")
    with open(report_path, "w") as f:
        f.write(report_md)

    conn.close()
    print(f"Report generated: {report_path}")
    print(f"Chart saved: {chart_path}")


if __name__ == "__main__":
    main()

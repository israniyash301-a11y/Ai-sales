# AI-Powered Sales Report Generator

A Python + SQL tool that turns raw sales & inventory data into a polished,
management-ready report — complete with KPIs, a revenue trend chart, and an
AI-written executive summary.

Built to mirror a real small-business use case: analyzing sales/inventory
data (as I did for Naveen Trading) and using AI tools to speed up reporting.

## What it does

1. **Generates/loads sales data** into a SQLite database (`data/sales.db`) —
   swap this for a real database connection in production.
2. **Runs SQL analysis** to compute total revenue, revenue by category,
   top-selling products, week-over-week growth, and low-stock alerts.
3. **Generates an AI executive summary** of the results using the
   Anthropic or OpenAI API (if a key is set). If no API key is available,
   it falls back to a rule-based summary generator, so the pipeline always
   completes end-to-end.
4. **Builds a revenue trend chart** with Matplotlib.
5. **Outputs a complete Markdown report** (`output/sales_report.md`) with
   the summary, KPIs, chart, and formatted tables — ready to share or
   convert to PDF/Word.

## Tech Stack

- **Python** — orchestration, data processing
- **SQL (SQLite)** — data storage & analytical queries
- **Pandas** — data wrangling
- **Matplotlib** — chart generation
- **Anthropic / OpenAI API** — AI-generated executive summary (optional)

## How to run

```bash
pip install -r requirements.txt

# Step 1: create sample data (skip if you already have a sales.db)
python src/generate_data.py

# Step 2: generate the report
python src/report_generator.py
```

Output appears in `output/sales_report.md` and `output/revenue_trend.png`.

To enable live AI summaries instead of the offline fallback:

```bash
export ANTHROPIC_API_KEY="your-key-here"
python src/report_generator.py
```

## Project Structure

```
sales_report_generator/
├── data/
│   └── sales.db              # generated SQLite database
├── output/
│   ├── sales_report.md       # final generated report
│   └── revenue_trend.png     # chart used in the report
├── src/
│   ├── generate_data.py      # creates sample sales/inventory data
│   ├── sql_queries.py        # SQL analysis functions
│   ├── ai_summarizer.py      # AI summary generation (with fallback)
│   └── report_generator.py   # main pipeline
├── requirements.txt
└── README.md
```

## Why this project

This was built to demonstrate an end-to-end analyst workflow: pulling data,
querying it with SQL, visualizing trends, and using AI tools to turn numbers
into a plain-English summary a manager could act on immediately — the same
kind of task I handled for sales and inventory reporting at Naveen Trading.

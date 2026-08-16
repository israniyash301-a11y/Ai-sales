"""
ai_summarizer.py
-----------------
Turns raw KPI numbers into a short, plain-English executive summary.

If an ANTHROPIC_API_KEY (or OPENAI_API_KEY) environment variable is present,
it calls that provider's API to generate a natural-language summary.
If no key is available, it falls back to a rule-based summary generator
so the report can can still be produced end-to-end without external calls.
"""

import os
import json


def _build_prompt(stats: dict) -> str:
    return f"""
You are a business analyst. Write a concise, 4-6 sentence executive summary
of this store's recent sales performance for a management report. Be direct,
use specific numbers, and flag any risk (like low stock) clearly.

Data:
{json.dumps(stats, indent=2)}

Executive Summary:
""".strip()


def _call_anthropic(prompt: str) -> str:
    import anthropic
    client = anthropic.Anthropic()
    resp = client.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=400,
        messages=[{"role": "user", "content": prompt}],
    )
    return resp.content[0].text.strip()


def _call_openai(prompt: str) -> str:
    from openai import OpenAI
    client = OpenAI()
    resp = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{"role": "user", "content": prompt}],
        max_tokens=400,
    )
    return resp.choices[0].message.content.strip()


def _fallback_summary(stats: dict) -> str:
    """Rule-based summary used when no AI API key is configured."""
    revenue = stats["total_revenue"]
    top_cat = stats["top_category"]["category"]
    top_cat_rev = stats["top_category"]["revenue"]
    top_product = stats["top_products"][0]["name"]
    growth = stats["week_over_week_growth"]
    low_stock_count = len(stats["low_stock_items"])

    trend_phrase = (
        f"grew {growth}% week-over-week" if growth >= 0
        else f"declined {abs(growth)}% week-over-week"
    )

    lines = [
        f"Total revenue over the reporting period reached ₹{revenue:,.2f}, "
        f"with sales {trend_phrase}.",
        f"{top_cat} was the strongest category, generating ₹{top_cat_rev:,.2f} in revenue, "
        f"and '{top_product}' was the best-selling individual product.",
    ]

    if low_stock_count > 0:
        items = ", ".join(item["name"] for item in stats["low_stock_items"][:3])
        lines.append(
            f"{low_stock_count} product(s) are running low on stock, including {items} — "
            "these should be reordered soon to avoid stockouts."
        )
    else:
        lines.append("No products are currently at critical low-stock levels.")

    lines.append(
        "Overall, performance is being driven by a small set of high-turnover items, "
        "so continued focus on inventory planning for top sellers is recommended."
    )

    return " ".join(lines)


def generate_summary(stats: dict) -> str:
    """
    Attempts AI-generated summary first (Anthropic, then OpenAI),
    falls back to a rule-based summary if no key/library is available
    or the call fails for any reason.
    """
    prompt = _build_prompt(stats)

    if os.environ.get("ANTHROPIC_API_KEY"):
        try:
            return _call_anthropic(prompt)
        except Exception as e:
            print(f"[ai_summarizer] Anthropic call failed, falling back: {e}")

    if os.environ.get("OPENAI_API_KEY"):
        try:
            return _call_openai(prompt)
        except Exception as e:
            print(f"[ai_summarizer] OpenAI call failed, falling back: {e}")

    return _fallback_summary(stats)

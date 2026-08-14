"""
generate_data.py
-----------------
Creates a sample SQLite database (sales.db) with realistic sales & inventory
data, similar to what a small trading/retail business (e.g. Naveen Trading)
would maintain. Run this once before generating a report.
"""

import sqlite3
import random
from datetime import date, timedelta
import os

DB_PATH = os.path.join(os.path.dirname(__file__), "..", "data", "sales.db")

PRODUCTS = [
    ("P001", "LED Bulb 9W", "Electricals", 120, 40),
    ("P002", "Ceiling Fan", "Electricals", 1450, 8),
    ("P003", "Extension Board", "Electricals", 350, 25),
    ("P004", "Steel Water Bottle", "Household", 220, 30),
    ("P005", "Plastic Storage Box", "Household", 180, 15),
    ("P006", "Cotton Bedsheet", "Textiles", 650, 12),
    ("P007", "Kitchen Knife Set", "Household", 400, 18),
    ("P008", "Table Lamp", "Electricals", 550, 6),
    ("P009", "Wall Clock", "Household", 300, 20),
    ("P010", "Umbrella", "Accessories", 250, 35),
]

def build_database(days: int = 90, seed: int = 42):
    random.seed(seed)
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)

    if os.path.exists(DB_PATH):
        os.remove(DB_PATH)

    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()

    cur.execute("""
        CREATE TABLE products (
            product_id TEXT PRIMARY KEY,
            name TEXT,
            category TEXT,
            unit_price REAL,
            stock_qty INTEGER
        )
    """)
    cur.execute("""
        CREATE TABLE sales (
            sale_id INTEGER PRIMARY KEY AUTOINCREMENT,
            product_id TEXT,
            sale_date TEXT,
            quantity INTEGER,
            unit_price REAL,
            FOREIGN KEY (product_id) REFERENCES products(product_id)
        )
    """)

    cur.executemany(
        "INSERT INTO products VALUES (?, ?, ?, ?, ?)",
        PRODUCTS
    )

    start = date.today() - timedelta(days=days)
    for d in range(days):
        current_day = start + timedelta(days=d)
        # simulate 5-20 sales transactions per day
        for _ in range(random.randint(5, 20)):
            product = random.choice(PRODUCTS)
            product_id, _, _, price, _ = product
            qty = random.randint(1, 6)
            # small random price fluctuation (discounts etc.)
            sale_price = round(price * random.uniform(0.92, 1.05), 2)
            cur.execute(
                "INSERT INTO sales (product_id, sale_date, quantity, unit_price) VALUES (?, ?, ?, ?)",
                (product_id, current_day.isoformat(), qty, sale_price)
            )

    # simulate realistic remaining stock: healthy for most items,
    # critically low for a handful — mirrors a real inventory snapshot
    for product_id, *_ in PRODUCTS:
        if random.random() < 0.35:
            remaining = random.randint(0, 9)   # low stock
        else:
            remaining = random.randint(15, 60)  # healthy stock
        cur.execute(
            "UPDATE products SET stock_qty = ? WHERE product_id = ?",
            (remaining, product_id)
        )

    conn.commit()
    conn.close()
    print(f"Database created at {DB_PATH} with {days} days of sales data.")


if __name__ == "__main__":
    build_database()

import sqlite3

conn = sqlite3.connect("price_tracker.db")
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS Products (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    url TEXT NOT NULL,
    target_price REAL,
    source TEXT NOT NULL
)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS PriceHistory (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    product_id INTEGER NOT NULL,
    date TEXT NOT NULL,
    price REAL NOT NULL,
    source TEXT NOT NULL,
    FOREIGN KEY(product_id) REFERENCES Products(id)
)
""")

conn.commit()
conn.close()

print("Database created successfully")
import sqlite3

conn = sqlite3.connect("orders.db")
cursor = conn.cursor()


cursor.execute("""
CREATE TABLE IF NOT EXISTS orders (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    customer_name TEXT,
    status TEXT,
    total_amount REAL
)
""")


sample_orders = [
    (1, "Rahul Sharma", "pending", 1500.00),
    (2, "Priya Singh", "shipped", 2300.50),
    (3, "Amit Kumar", "delivered", 899.00),
    (4, "Neha Gupta", "pending", 4200.00),
]

cursor.executemany(
    "INSERT OR REPLACE INTO orders (id, customer_name, status, total_amount) VALUES (?, ?, ?, ?)",
    sample_orders,
)

conn.commit()
conn.close()
print("Database created: orders.db")
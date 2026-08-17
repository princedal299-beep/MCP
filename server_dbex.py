import os
import sqlite3
# In SDK v2.0+, the FastMCP class was renamed to MCPServer. 
# It retains the decorator API but handles the new stateless 2026-07-28 protocol.
from mcp.server import MCPServer
from middlewar import logging_middleware


app = MCPServer(name="orders-db-server")
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "orders.db")

EXPECTED_API_KEY = os.getenv("SERVER_API_KEY", "my-secret-key-")


def is_authorized(api_key: str = None) -> bool:
    env_key = os.getenv("SERVER_API_KEY")
    if env_key and env_key == EXPECTED_API_KEY:
        return True
    if api_key and api_key == EXPECTED_API_KEY:
        return True
    return False

def check_auth(api_key: str = None):
    if not is_authorized(api_key):
        # SDK v2.0 catches standard exceptions and maps them to protocol errors
        raise PermissionError("Unauthorized access. Invalid or missing API key.")


@app.tool()
@logging_middleware
def get_orders_by_status(status: str, api_key: str | None = None):
    """
    Returns all orders that match the given status.
    """

    check_auth(api_key)

    try:
        with sqlite3.connect(DB_PATH) as conn:
            cursor = conn.cursor()

            cursor.execute(
                """
                SELECT id, customer_name, status, total_amount
                FROM orders
                WHERE status = ?
                """,
                (status,),
            )

            rows = cursor.fetchall()

    except sqlite3.Error as e:
        return f"Database error: {e}"

    if not rows:
        return f"No orders found with status '{status}'."

    return [
        {
            "order_id": row[0],
            "customer": row[1],
            "status": row[2],
            "total_amount": row[3],
        }
        for row in rows
    ]
@app.tool()
@logging_middleware
def list_all_orders(api_key: str | None = None):
    """
    Returns all orders from the database.
    """

    check_auth(api_key)

    try:
        with sqlite3.connect(DB_PATH) as conn:
            cursor = conn.cursor()

            cursor.execute("""
                SELECT id, customer_name, status, total_amount
                FROM orders
                ORDER BY id
            """)

            rows = cursor.fetchall()

    except sqlite3.Error as e:
        return f"Database error: {e}"

    if not rows:
        return "No orders found."

    return [
        {
            "order_id": row[0],
            "customer": row[1],
            "status": row[2],
            "total_amount": row[3],
        }
        for row in rows
    ]
@app.tool()
@logging_middleware
def list_orders_above_amount(amount: float, api_key: str = None) -> str:
    """Shows all orders which have a total amount more than the given value."""
    check_auth(api_key)
    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.cursor()
        cursor.execute(
            "SELECT id, customer_name, total_amount FROM orders WHERE total_amount > ?",
            (amount,),
        )
        rows = cursor.fetchall()

    if not rows:
        return f"No orders found above ₹{amount}"

    return "\n".join([f"#{r[0]} — {r[1]}, ₹{r[2]}" for r in rows])


@app.tool()
@logging_middleware
def add_order(customer_name: str, status: str, total_amount: float, api_key: str = None) -> str:
    """Add a new order to the database."""
    check_auth(api_key)
    try:
        with sqlite3.connect(DB_PATH) as conn:
            cursor = conn.cursor()
            cursor.execute(
                """
                INSERT INTO orders(customer_name, status, total_amount)
                VALUES (?,?,?)
                """,
                (customer_name, status, total_amount)
            )
            conn.commit()
            order_id = cursor.lastrowid

        return (
            f"Order added successfully.\n"
            f"Order ID : {order_id}\n"
            f"Customer : {customer_name}\n"
            f"Status : {status}\n"
            f"Amount : {total_amount}"
        )
    except sqlite3.Error as e:
        return f"Database error: {e}"


if __name__ == "__main__":
    app.run()
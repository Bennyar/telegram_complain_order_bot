from datetime import datetime
import os
import sqlite3
import uuid

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_NAME = os.path.join(BASE_DIR, "orders.db")

def init_db():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    
    # Existing Orders Table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS orders (
            order_id TEXT PRIMARY KEY,
            timestamp TEXT,
            customer_name TEXT,
            item TEXT,
            status TEXT
        )
    """)
    
    # New Complaints / Support Tickets Table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS complaints (
            ticket_id TEXT PRIMARY KEY,
            timestamp TEXT,
            customer_name TEXT,
            message TEXT,
            status TEXT
        )
    """)
    
    conn.commit()
    conn.close()

init_db()

# --- ORDER FUNCTIONS ---
def add_order(customer_name: str, item: str) -> str:
    order_id = f"ORD-{uuid.uuid4().hex[:6].upper()}"
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO orders (order_id, timestamp, customer_name, item, status) VALUES (?, ?, ?, ?, ?)",
        (order_id, timestamp, customer_name, item, "Pending")
    )
    conn.commit()
    conn.close()
    return order_id

def get_order_status(order_id: str) -> dict | None:
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM orders WHERE order_id = ?", (order_id.strip().upper(),))
    row = cursor.fetchone()
    conn.close()
    
    if row:
        return {
            "Order_ID": row["order_id"],
            "Timestamp": row["timestamp"],
            "Customer_Name": row["customer_name"],
            "Item": row["item"],
            "Status": row["status"]
        }
    return None

# --- COMPLAINT TICKET FUNCTIONS ---
def add_complaint(customer_name: str, message: str) -> str:
    ticket_id = f"TKT-{uuid.uuid4().hex[:6].upper()}"
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO complaints (ticket_id, timestamp, customer_name, message, status) VALUES (?, ?, ?, ?, ?)",
        (ticket_id, timestamp, customer_name, message, "Open")
    )
    conn.commit()
    conn.close()
    return ticket_id

def get_complaint_status(ticket_id: str) -> dict | None:
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM complaints WHERE ticket_id = ?", (ticket_id.strip().upper(),))
    row = cursor.fetchone()
    conn.close()
    
    if row:
        return {
            "Ticket_ID": row["ticket_id"],
            "Timestamp": row["timestamp"],
            "Customer_Name": row["customer_name"],
            "Message": row["message"],
            "Status": row["status"]
        }
    return None
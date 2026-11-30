from datetime import datetime
import os
import uuid
import gspread

# Build the exact path to credentials.json in the same folder as sheets.py
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CREDS_PATH = os.path.join(BASE_DIR, "credentials.json")

if not os.path.exists(CREDS_PATH):
    raise FileNotFoundError(
        f"credentials.json was not found at: {CREDS_PATH}\n"
        f"Files currently in this folder: {os.listdir(BASE_DIR)}"
    )

gc = gspread.service_account(filename=CREDS_PATH)
sheet = gc.open("Bot_Orders_DB").sheet1
print("Successfully connected to Google Sheets!")

def add_order(customer_name: str, item: str) -> str:
    order_id = f"ORD-{uuid.uuid4().hex[:6].upper()}"
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    row = [order_id, timestamp, customer_name, item, "Pending"]
    sheet.append_row(row)
    return order_id

def get_order_status(order_id: str) -> dict | None:
    records = sheet.get_all_records()
    for row in records:
        if str(row.get("Order_ID", "")).strip().upper() == order_id.strip().upper():
            return row
    return None
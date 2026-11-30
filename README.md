# Telegram Order & Customer Support Ticketing Bot

An asynchronous Telegram bot built with Python and SQLite that automates customer order placement, real-time order tracking, and support complaint ticketing through interactive inline keyboards.

## Features
- **Interactive Inline Menu:** Guided button navigation for placing orders, checking order statuses, submitting complaints, and tracking support tickets.
- **Automated ID Generation:** Automatically generates unique reference IDs (`ORD-XXXXXX` for orders and `TKT-XXXXXX` for complaints).
- **Persistent SQLite Storage:** Stores structured order and ticket histories locally across two relational tables (`orders` and `complaints`) using parameterized queries.
- **One-Tap Status Lookup:** Attaches inline status-check buttons directly to order and complaint confirmations.

## Tech Stack
- **Language:** Python 3.10+
- **Bot Framework:** `python-telegram-bot` (Async / v20+)
- **Database:** SQLite3
- **Configuration:** `python-dotenv`

## Project Structure
```text
telegram-order-bot/
├── bot.py              # Telegram command handlers, inline keyboards, and bot polling
├── database.py         # SQLite initialization, schema, and CRUD query functions
├── requirements.txt    # Python dependencies
├── .gitignore          # Excludes .env and local .db files from version control
└── README.md           # Project documentation
import os
from dotenv import load_dotenv
from telegram import InlineKeyboardButton, InlineKeyboardMarkup, Update
from telegram.ext import (
    ApplicationBuilder,
    CallbackQueryHandler,
    CommandHandler,
    ContextTypes,
)
from database import (
    add_complaint,
    add_order,
    get_complaint_status,
    get_order_status,
)

load_dotenv()
TOKEN = os.getenv("TELEGRAM_TOKEN")

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    welcome_text = (
        "👋 **Welcome to the Order & Customer Support Bot!**\n\n"
        "Choose an option below or use commands directly:"
    )
    keyboard = [
        [
            InlineKeyboardButton("📦 Place Order", callback_data="help_order"),
            InlineKeyboardButton("🔍 Order Status", callback_data="help_status"),
        ],
        [
            InlineKeyboardButton("📝 Submit Complaint", callback_data="help_complain"),
            InlineKeyboardButton("🎫 Ticket Status", callback_data="help_ticket"),
        ],
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    if update.message:
        await update.message.reply_text(welcome_text, reply_markup=reply_markup, parse_mode="Markdown")
    elif update.callback_query:
        await update.callback_query.message.edit_text(welcome_text, reply_markup=reply_markup, parse_mode="Markdown")

async def button_click(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    if query.data == "help_order":
        await query.message.reply_text(
            "📦 **Place an Order**\nType: `/order <item name>`\nExample: `/order Wireless Mouse`",
            parse_mode="Markdown",
        )
    elif query.data == "help_status":
        await query.message.reply_text(
            "🔍 **Check Order Status**\nType: `/status <Order ID>`\nExample: `/status ORD-A1B2C3`",
            parse_mode="Markdown",
        )
    elif query.data == "help_complain":
        await query.message.reply_text(
            "📝 **Submit a Complaint**\nType `/complain` followed by your issue:\n"
            "Example: `/complain My package arrived damaged and missing the charger.`",
            parse_mode="Markdown",
        )
    elif query.data == "help_ticket":
        await query.message.reply_text(
            "🎫 **Check Complaint Ticket**\nType: `/ticket <Ticket ID>`\nExample: `/ticket TKT-A1B2C3`",
            parse_mode="Markdown",
        )
    elif query.data.startswith("status_"):
        order_id = query.data.split("_")[1]
        await fetch_and_send_status(query.message, order_id)
    elif query.data.startswith("ticket_"):
        ticket_id = query.data.split("_")[1]
        await fetch_and_send_ticket(query.message, ticket_id)

# --- ORDER HANDLERS ---
async def place_order(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args:
        await update.message.reply_text("⚠️ Please specify an item. Example:\n`/order USB-C Cable`", parse_mode="Markdown")
        return

    item = " ".join(context.args)
    customer_name = update.effective_user.full_name or update.effective_user.username or "Customer"

    try:
        order_id = add_order(customer_name, item)
        keyboard = [[InlineKeyboardButton(f"Check Status ({order_id})", callback_data=f"status_{order_id}")]]
        reply_markup = InlineKeyboardMarkup(keyboard)

        await update.message.reply_text(
            f"✅ **Order Confirmed!**\n\n"
            f"• **Order ID:** `{order_id}`\n"
            f"• **Item:** {item}\n"
            f"• **Status:** Pending",
            reply_markup=reply_markup,
            parse_mode="Markdown",
        )
    except Exception as e:
        await update.message.reply_text(f"❌ Error saving order: {e}")

async def check_status(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args:
        await update.message.reply_text("⚠️ Please provide an Order ID. Example:\n`/status ORD-1A2B3C`", parse_mode="Markdown")
        return

    order_id = context.args[0]
    await fetch_and_send_status(update.message, order_id)

async def fetch_and_send_status(message, order_id):
    try:
        order = get_order_status(order_id)
        if order:
            text = (
                f"📋 **Order Details**\n\n"
                f"• **ID:** `{order['Order_ID']}`\n"
                f"• **Customer:** {order['Customer_Name']}\n"
                f"• **Item:** {order['Item']}\n"
                f"• **Status:** {order['Status']}\n"
                f"• **Time:** {order['Timestamp']}"
            )
            await message.reply_text(text, parse_mode="Markdown")
        else:
            await message.reply_text(f"❌ No order found with ID: `{order_id}`", parse_mode="Markdown")
    except Exception as e:
        await message.reply_text(f"❌ Error checking status: {e}")

# --- COMPLAINT HANDLERS ---
async def submit_complaint(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args:
        await update.message.reply_text(
            "⚠️ Please write your complaint after the command. Example:\n"
            "`/complain My internet router stopped working after 2 days.`",
            parse_mode="Markdown",
        )
        return

    complaint_text = " ".join(context.args)
    customer_name = update.effective_user.full_name or update.effective_user.username or "Customer"

    try:
        ticket_id = add_complaint(customer_name, complaint_text)
        keyboard = [[InlineKeyboardButton(f"Check Ticket ({ticket_id})", callback_data=f"ticket_{ticket_id}")]]
        reply_markup = InlineKeyboardMarkup(keyboard)

        await update.message.reply_text(
            f"📩 **Complaint Logged**\n\n"
            f"• **Ticket ID:** `{ticket_id}`\n"
            f"• **Status:** Open\n"
            f"• **Details:** {complaint_text}\n\n"
            f"Our support team will review your message shortly.",
            reply_markup=reply_markup,
            parse_mode="Markdown",
        )
    except Exception as e:
        await update.message.reply_text(f"❌ Error saving complaint: {e}")

async def check_ticket(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args:
        await update.message.reply_text("⚠️ Please provide a Ticket ID. Example:\n`/ticket TKT-1A2B3C`", parse_mode="Markdown")
        return

    ticket_id = context.args[0]
    await fetch_and_send_ticket(update.message, ticket_id)

async def fetch_and_send_ticket(message, ticket_id):
    try:
        ticket = get_complaint_status(ticket_id)
        if ticket:
            text = (
                f"🎫 **Support Ticket Details**\n\n"
                f"• **Ticket ID:** `{ticket['Ticket_ID']}`\n"
                f"• **Customer:** {ticket['Customer_Name']}\n"
                f"• **Status:** {ticket['Status']}\n"
                f"• **Submitted:** {ticket['Timestamp']}\n"
                f"• **Complaint:** {ticket['Message']}"
            )
            await message.reply_text(text, parse_mode="Markdown")
        else:
            await message.reply_text(f"❌ No ticket found with ID: `{ticket_id}`", parse_mode="Markdown")
    except Exception as e:
        await message.reply_text(f"❌ Error checking ticket: {e}")

def main():
    if not TOKEN:
        raise ValueError("TELEGRAM_TOKEN is missing from your .env file.")

    app = ApplicationBuilder().token(TOKEN).build()
    
    # Command Handlers
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("order", place_order))
    app.add_handler(CommandHandler("status", check_status))
    app.add_handler(CommandHandler("complain", submit_complaint))
    app.add_handler(CommandHandler("ticket", check_ticket))
    
    # Button Click Handler
    app.add_handler(CallbackQueryHandler(button_click))

    print("Order & Complaint Support Bot is running... Press Ctrl+C to stop.")
    app.run_polling()

if __name__ == "__main__":
    main()
import logging
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    Application, CommandHandler, MessageHandler,
    CallbackQueryHandler, filters, ContextTypes
)

logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)

# Waiting queue aur active chats
waiting_users = []
active_chats = {}

# /start command
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_name = update.effective_user.first_name
    await update.message.reply_text(
        f"👋 Welcome to *Anonymous Chat Bot*!\n\n"
        f"🌍 Chat with random people from around the world!\n\n"
        f"📌 *Commands:*\n"
        f"/find — Find a random partner\n"
        f"/next — Skip to next partner\n"
        f"/stop — Stop current chat\n"
        f"/feedback — Give feedback\n"
        f"/help — Show help\n\n"
        f"👉 Type /find to start chatting!",
        parse_mode='Markdown'
    )

# /find command - partner dhundho
async def find_partner(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id

    # Check karo already chat mein hai
    if user_id in active_chats:
        await update.message.reply_text(
            "⚠️ You are already in a chat!\n"
            "Type /next to find new partner\n"
            "Type /stop to end chat"
        )
        return

    # Check karo already waiting mein hai
    if user_id in waiting_users:
        await update.message.reply_text(
            "⏳ Already searching for a partner...\n"
            "Please wait!"
        )
        return

    # Koi waiting mein hai?
    if waiting_users:
        partner_id = waiting_users.pop(0)

        # Dono ko connect karo
        active_chats[user_id] = partner_id
        active_chats[partner_id] = user_id

        # Dono ko notify karo
        await update.message.reply_text(
            "🎉 *Partner Found!* 🐱\n\n"
            "You are now connected anonymously!\n\n"
            "/next — find a new partner\n"
            "/stop — stop this chat",
            parse_mode='Markdown'
        )
        await context.bot.send_message(
            chat_id=partner_id,
            text="🎉 *Partner Found!* 🐱\n\n"
                 "You are now connected anonymously!\n\n"
                 "/next — find a new partner\n"
                 "/stop — stop this chat",
            parse_mode='Markdown'
        )
    else:
        # Waiting mein daalo
        waiting_users.append(user_id)
        await update.message.reply_text(
            "🔍 *Searching for a partner...*\n\n"
            "Please wait!\n"
            "Type /stop to cancel search",
            parse_mode='Markdown'
        )

# /next command - naya partner
async def next_partner(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id

    # Purana partner disconnect karo
    if user_id in active_chats:
        partner_id = active_chats[user_id]

        # Dono ki chat hatao
        del active_chats[user_id]
        if partner_id in active_chats:
            del active_chats[partner_id]

        # Partner ko notify karo
        try:
            await context.bot.send_message(
                chat_id=partner_id,
                text="👋 Your partner left the chat!\n"
                     "Type /find to find a new partner"
            )
        except:
            pass

    # Waiting se hatao agar hai
    if user_id in waiting_users:
        waiting_users.remove(user_id)

    await update.message.reply_text(
        "🔍 Finding new partner..."
    )

    # Naya partner dhundho
    if waiting_users:
        partner_id = waiting_users.pop(0)

        active_chats[user_id] = partner_id
        active_chats[partner_id] = user_id

        await update.message.reply_text(
            "🎉 *New Partner Found!* 🐱\n\n"
            "/next — find a new partner\n"
            "/stop — stop this chat",
            parse_mode='Markdown'
        )
        await context.bot.send_message(
            chat_id=partner_id,
            text="🎉 *Partner Found!* 🐱\n\n"
                 "/next — find a new partner\n"
                 "/stop — stop this chat",
            parse_mode='Markdown'
        )
    else:
        waiting_users.append(user_id)
        await update.message.reply_text(
            "⏳ Searching for partner...\n"
            "Please wait!"
        )

# /stop command
async def stop_chat(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id

    if user_id in active_chats:
        partner_id = active_chats[user_id]

        del active_chats[user_id]
        if partner_id in active_chats:
            del active_chats[partner_id]

        try:
            await context.bot.send_message(
                chat_id=partner_id,
                text="👋 Your partner ended the chat!\n"
                     "Type /find to find a new partner"
            )
        except:
            pass

        await update.message.reply_text(
            "✅ Chat ended!\n\n"
            "Type /find to find a new partner"
        )

    elif user_id in waiting_users:
        waiting_users.remove(user_id)
        await update.message.reply_text(
            "✅ Search cancelled!\n\n"
            "Type /find to start again"
        )
    else:
        await update.message.reply_text(
            "⚠️ You are not in any chat!\n"
            "Type /find to find a partner"
        )

# /feedback command
async def feedback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = [
        [
            InlineKeyboardButton("⭐ 1", callback_data="rate_1"),
            InlineKeyboardButton("⭐⭐ 2", callback_data="rate_2"),
            InlineKeyboardButton("⭐⭐⭐ 3", callback_data="rate_3"),
        ],
        [
            InlineKeyboardButton("⭐⭐⭐⭐ 4", callback_data="rate_4"),
            InlineKeyboardButton("⭐⭐⭐⭐⭐ 5", callback_data="rate_5"),
        ]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    await update.message.reply_text(
        "📊 *Rate your experience:*",
        reply_markup=reply_markup,
        parse_mode='Markdown'
    )

# Feedback callback
async def feedback_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    rating = query.data.replace("rate_", "")
    stars = "⭐" * int(rating)

    await query.edit_message_text(
        f"✅ Thanks for your feedback!\n"
        f"You rated: {stars}\n\n"
        f"Type /find to chat again!"
    )

# Message forward karo partner ko
async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id

    if user_id not in active_chats:
        await update.message.reply_text(
            "⚠️ You are not connected to anyone!\n"
            "Type /find to find a partner"
        )
        return

    partner_id = active_chats[user_id]

    try:
        await context.bot.send_message(
            chat_id=partner_id,
            text=f"👤 *Stranger:*\n{update.message.text}",
            parse_mode='Markdown'
        )
    except:
        await update.message.reply_text(
            "❌ Message not delivered!\n"
            "Partner may have left.\n"
            "Type /find to find new partner"
        )

# /help command
async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "📖 *Help Menu:*\n\n"
        "/find — Find a random partner\n"
        "/next — Skip to next partner\n"
        "/stop — Stop current chat\n"
        "/feedback — Rate your experience\n\n"
        "💡 *How it works:*\n"
        "1. Type /find\n"
        "2. Wait for partner\n"
        "3. Chat anonymously!\n"
        "4. Type /next for new partner",
        parse_mode='Markdown'
    )

def main():
    TOKEN = "8800285920:AAGM7c4Lj7XUn3HsT-l0Ou_i0O3huSKsq3o"

    app = Application.builder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("find", find_partner))
    app.add_handler(CommandHandler("next", next_partner))
    app.add_handler(CommandHandler("stop", stop_chat))
    app.add_handler(CommandHandler("feedback", feedback))
    app.add_handler(CommandHandler("help", help_command))
    app.add_handler(CallbackQueryHandler(feedback_callback, pattern="^rate_"))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))

    print("🤖 Anonymous Chat Bot is running...")
    app.run_polling()

if __name__ == "__main__":
    main()
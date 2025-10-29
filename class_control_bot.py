from telegram import Update
from telegram.ext import ApplicationBuilder, MessageHandler, filters, ContextTypes
import datetime
import os

# ----------------------------
# CONFIGURATION
# ----------------------------
BOT_TOKEN = os.getenv("BOT_TOKEN")  # Read bot token from environment variable

# Words considered bad/unnecessary
BAD_WORDS = ["spam", "irrelevant", "bad idea"]

# Number of offenses before ban
OFFENSES_BEFORE_BAN = 3

# Ban duration in days
BAN_DAYS = 3

# Memory storage for offenses
user_offenses = {}  # user_id -> offense count

# ----------------------------
# HANDLER FUNCTIONS
# ----------------------------
async def welcome(update: Update, context: ContextTypes.DEFAULT_TYPE):
    for member in update.message.new_chat_members:
        await update.message.reply_text(
            f"🎉 Welcome {member.first_name}! This is Class Control Bot. Please share only important ideas."
        )

async def control_messages(update: Update, context: ContextTypes.DEFAULT_TYPE):
    message_text = update.message.text.lower()
    user = update.message.from_user
    chat_id = update.message.chat_id

    # Check for bad words
    if any(word in message_text for word in BAD_WORDS):
        # Delete the message automatically
        await update.message.delete()

        # Track offenses
        user_offenses[user.id] = user_offenses.get(user.id, 0) + 1
        offense_count = user_offenses[user.id]

        if offense_count < OFFENSES_BEFORE_BAN:
            # Send warning
            await context.bot.send_message(
                chat_id=chat_id,
                text=f"⚠️ @{user.username}, this is Class Control Bot. Your message is not allowed. Warning {offense_count}/{OFFENSES_BEFORE_BAN}."
            )
        else:
            # Ban user after reaching offense limit
            await context.bot.send_message(
                chat_id=chat_id,
                text=f"🚫 @{user.username} has reached {OFFENSES_BEFORE_BAN} offenses. Class Control Bot banned them for {BAN_DAYS} days."
            )
            await context.bot.ban_chat_member(
                chat_id=chat_id,
                user_id=user.id,
                until_date=datetime.datetime.now() + datetime.timedelta(days=BAN_DAYS)
            )
            user_offenses[user.id] = 0  # reset offenses

    else:
        # Pin good messages automatically
        await update.message.pin()

# ----------------------------
# MAIN BOT INITIALIZATION
# ----------------------------
def main():
    print("Starting Class Control Bot...")
    app = ApplicationBuilder().token(BOT_TOKEN).build()

    # Handlers
    app.add_handler(MessageHandler(filters.StatusUpdate.NEW_CHAT_MEMBERS, welcome))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, control_messages))

    print("Bot is running...")
    app.run_polling()

if __name__ == "__main__":
    main()

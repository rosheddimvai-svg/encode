import logging
import os
from telegram import Update, ForceReply, InlineKeyboardMarkup, InlineKeyboardButton
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes, CallbackQueryHandler
import urllib.parse

# Set up logging for detailed information
logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s", level=logging.INFO
)
logging.getLogger("httpx").setLevel(logging.WARNING)

logger = logging.getLogger(__name__)

# --- Encoding and Decoding Functions ---
def encode_html(text):
    """Encodes HTML text using URL-style escaping."""
    return f"<script>document.write(unescape('{urllib.parse.quote(text)}'))</script>"

def decode_html(text):
    """Decodes URL-style escaped HTML from a script tag."""
    import re
    match = re.search(r"unescape\('(.+?)'\)", text, re.DOTALL)
    if match:
        encoded_text = match.group(1)
        return urllib.parse.unquote(encoded_text)
    return "Error: The text format is not recognized for decryption."

# --- Telegram Bot Command Handlers ---
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Sends a welcome message with the main menu."""
    user = update.effective_user
    keyboard = [
        [
            InlineKeyboardButton("Encrypt 🔐", callback_data="encrypt"),
            InlineKeyboardButton("Decrypt 🔓", callback_data="decrypt")
        ]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)

    await update.message.reply_html(
        f"Hi {user.mention_html()}! I can help you **encrypt** or **decrypt** HTML code. Please select an option from the menu below:",
        reply_markup=reply_markup,
    )

async def button(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handles button presses from the inline keyboard."""
    query = update.callback_query
    await query.answer()

    if query.data == "encrypt":
        await query.edit_message_text(text="Please send me the HTML code you want to **encrypt**.")
        context.user_data['state'] = 'encrypt'
    elif query.data == "decrypt":
        await query.edit_message_text(text="Please send me the encrypted code you want to **decrypt**.")
        context.user_data['state'] = 'decrypt'

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handles text messages and processes them based on the bot's state."""
    text_to_process = update.message.text
    state = context.user_data.get('state')

    if state == 'encrypt':
        encoded_text = encode_html(text_to_process)
        await update.message.reply_text(f"**Encrypted Code:**\n\n`{encoded_text}`", parse_mode='Markdown')
        context.user_data.pop('state', None) # Reset state
    elif state == 'decrypt':
        decoded_text = decode_html(text_to_process)
        await update.message.reply_text(f"**Decrypted Code:**\n\n`{decoded_text}`", parse_mode='Markdown')
        context.user_data.pop('state', None) # Reset state
    else:
        await update.message.reply_text("Please use the buttons to select a mode first.")

def main() -> None:
    """Starts the bot."""
    # Your provided Telegram API token
    TELEGRAM_API_TOKEN = "8245233994:AAHkeQIHd1M3yjJmfiW6iu_vTq5s4o3HovY"

    application = Application.builder().token(TELEGRAM_API_TOKEN).build()

    # --- Register the handlers ---
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CallbackQueryHandler(button))
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))

    # Run the bot until the user presses Ctrl-C
    application.run_polling(allowed_updates=Update.ALL_TYPES)

if __name__ == "__main__":
    main()
import os
import logging
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes
import google.generativeai as genai

TELEGRAM_TOKEN = os.getenv("TELEGRAM_TOKEN")
GEMINI_KEY = os.getenv("GEMINI_API_KEY")

genai.configure(api_key=GEMINI_KEY)
model = genai.GenerativeModel("gemini-1.5-flash")

logging.basicConfig(level=logging.INFO)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "👋 Hi! I'm your Chart Bot.\n\nSend me a chart screenshot and I'll analyse it for you.\nOr just ask me a trading question."
    )

async def handle_photo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("📊 Analysing your chart, one sec...")
    try:
        photo = update.message.photo[-1]
        file = await context.bot.get_file(photo.file_id)
        img_bytes = await file.download_as_bytearray()
        import PIL.Image
        import io
        image = PIL.Image.open(io.BytesIO(img_bytes))
        prompt = """Analyse this trading chart like a professional trader.
        Give: 1. Trend, 2. Support & Resistance, 3. Possible Buy/Sell idea, 4. Stop Loss & Take Profit, 5. Risk warning. Keep it short and clear."""
        res = model.generate_content([prompt, image])
        await update.message.reply_text(res.text)
    except Exception as e:
        await update.message.reply_text(f"Sorry, error analysing: {e}")

async def handle_text(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        res = model.generate_content(f"You are a helpful trading assistant. Answer clearly and short. User: {update.message.text}")
        await update.message.reply_text(res.text)
    except Exception as e:
        await update.message.reply_text(f"Sorry, error: {e}")

def main():
    app = Application.builder().token(TELEGRAM_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.PHOTO, handle_photo))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_text))
    print("Bot running...")
    app.run_polling(stop_signals=None)

if __name__ == "__main__":
    main()

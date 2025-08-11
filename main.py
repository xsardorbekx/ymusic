import os
import tempfile
import logging
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, ContextTypes
from yandex_music import Client

# Logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

TELEGRAM_TOKEN = os.environ.get("TELEGRAM_TOKEN")
YANDEX_TOKEN = os.environ.get("YANDEX_TOKEN")  # optional

if not TELEGRAM_TOKEN:
    raise RuntimeError("❌ TELEGRAM_TOKEN muhit o'zgaruvchisi aniqlanmadi.")

# Init Yandex Music
if YANDEX_TOKEN:
    ya = Client(YANDEX_TOKEN).init()
else:
    ya = Client().init()

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Salom! 🎵 /music <qo‘shiq nomi> yuboring.")

async def music(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = " ".join(context.args)
    if not query:
        return await update.message.reply_text("⚠ Qidiruv so‘rovi kiriting: /music <nom>")

    msg = await update.message.reply_text(f"🔍 Qidirilmoqda: {query}...")
    try:
        search = ya.search(query, nocache=True)
        if not search.tracks or not search.tracks.results:
            return await msg.edit_text("🚫 Qo‘shiq topilmadi.")

        track_short = search.tracks.results[0]
        track = track_short.fetch_track()
        title = f"{track.title} — {', '.join([a.name for a in track.artists])}"

        with tempfile.NamedTemporaryFile(suffix=".mp3", delete=False) as tmpf:
            filename = tmpf.name

        track.download(filename, bitrate_in_kbps=192)

        with open(filename, "rb") as audio_file:
            await update.message.reply_audio(audio=audio_file, title=title)

        await msg.edit_text(f"✅ Yuborildi: {title}")
    except Exception as e:
        logger.error(f"Xatolik: {e}")
        await msg.edit_text(f"❌ Xatolik: {e}")
    finally:
        try:
            if 'filename' in locals() and os.path.exists(filename):
                os.remove(filename)
        except:
            pass

def main():
    app = ApplicationBuilder().token(TELEGRAM_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("music", music))
    logger.info("Bot ishga tushdi 🚀")
    app.run_polling()

if __name__ == "__main__":
    main()

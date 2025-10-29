from telegram import Update, ReplyKeyboardMarkup
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes
from gtts import gTTS
import httpx
import io

# Tokenni shu yerga qo'ying
TOKEN = "8394083753:AAE_1xBbKIMrLJYUaxDNW31N6ytvR_6bGOQ"

# 15 ta til
LANGUAGES = {
    "🇺🇿 Uzbek": "uz", "🇬🇧 English": "en", "🇷🇺 Russian": "ru",
    "🇫🇷 French": "fr", "🇩🇪 German": "de", "🇪🇸 Spanish": "es",
    "🇮🇹 Italian": "it", "🇹🇷 Turkish": "tr", "🇸🇦 Arabic": "ar",
    "🇨🇳 Chinese": "zh", "🇯🇵 Japanese": "ja", "🇰🇷 Korean": "ko",
    "🇮🇳 Hindi": "hi", "🇵🇹 Portuguese": "pt", "🇰🇿 Kazakh": "kk"
}

user_lang = {}

def lang_keyboard():
    buttons = [[name for name in list(LANGUAGES.keys())[i:i+3]] for i in range(0, len(LANGUAGES), 3)]
    return ReplyKeyboardMarkup(buttons, resize_keyboard=True)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "🌍 Tarjima botiga xush kelibsiz!\nTilni tanlang:",
        reply_markup=lang_keyboard()
    )

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text
    chat_id = update.effective_chat.id

    if text in LANGUAGES:
        user_lang[chat_id] = LANGUAGES[text]
        await update.message.reply_text(f"✅ Til tanlandi: {text}\nEndi matn yuboring — tarjima qilaman va ovozli aytaman 🎧")
        return

    if chat_id not in user_lang:
        await update.message.reply_text(
            "Iltimos, avval tilni tanlang 👇",
            reply_markup=lang_keyboard()
        )
        return

    target_lang = user_lang[chat_id]

    # Tarjima
    try:
        async with httpx.AsyncClient() as client:
            r = await client.post(
                "https://libretranslate.com/translate",
                json={"q": text, "source": "auto", "target": target_lang, "format": "text"}
            )
            translated = r.json().get("translatedText", text)
    except:
        translated = text

    await update.message.reply_text(f"🔤 Tarjima: {translated}")

    # Ovozli javob
    try:
        tts = gTTS(text=translated, lang=target_lang)
        audio_bytes = io.BytesIO()
        tts.write_to_fp(audio_bytes)
        audio_bytes.seek(0)
        await update.message.reply_voice(voice=audio_bytes)
    except:
        await update.message.reply_text("⚠️ Ovozli javobni yaratib bo‘lmadi.")

def main():
    app = Application.builder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))

    print("🤖 Bot ishga tushdi! Terminalni yopmang!")
    app.run_polling()

if __name__ == "__main__":
    main()

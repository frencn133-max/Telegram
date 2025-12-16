import logging
import os
from telegram import Update
from telegram.ext import ApplicationBuilder, ContextTypes, CommandHandler, MessageHandler, filters
import google.generativeai as genai
from flask import Flask
from threading import Thread

# --- إعدادات التوكن ---
# يفضل وضع التوكنات في Environment Variables في السيرفر لاحقاً للامان
# لكن حالياً ضعها هنا
TELEGRAM_TOKEN = "8574416672:AAEt3aOJBv99stk1cOx8rsQ4WCLBXW3Hbsk"
GEMINI_API_KEY = ""

# --- إعداد Gemini ---
genai.configure(api_key=GEMINI_API_KEY)
model = genai.GenerativeModel('gemini-2.5-flash')

logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)

# --- كود السيرفر الوهمي (لإبقاء البوت حياً) ---
app = Flask('')

@app.route('/')
def home():
    return "I am alive!"

def run_http():
    # Render يستخدم المنفذ الموجود في البيئة أو 8080
    app.run(host='0.0.0.0', port=8080)

def keep_alive():
    t = Thread(target=run_http)
    t.start()
# ---------------------------------------------

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("أهلاً! أنا شغال 24 ساعة الآن.")

async def chat_gemini(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_text = update.message.text
    await context.bot.send_chat_action(chat_id=update.effective_chat.id, action='typing')
    try:
        response = model.generate_content(user_text)
        bot_reply = response.text
        if len(bot_reply) > 4096:
            for x in range(0, len(bot_reply), 4096):
                await update.message.reply_text(bot_reply[x:x+4096])
        else:
            await update.message.reply_text(bot_reply)
    except Exception as e:
        await update.message.reply_text("حدث خطأ.")
        print(f"Error: {e}")

if __name__ == '__main__':
    # تشغيل السيرفر الوهمي في الخلفية
    keep_alive()
    
    application = ApplicationBuilder().token(TELEGRAM_TOKEN).build()
    start_handler = CommandHandler('start', start)
    message_handler = MessageHandler(filters.TEXT & (~filters.COMMAND), chat_gemini)
    application.add_handler(start_handler)
    application.add_handler(message_handler)
    
    print("Bot is running...")
    application.run_polling()
import os
import logging
from flask import Flask
from threading import Thread
import google.generativeai as genai
from telegram import Update
from telegram.ext import ApplicationBuilder, ContextTypes, MessageHandler, filters

# --- KONFIGURASI SERVER PENJAGA (KEEP ALIVE) ---
app = Flask('')

@app.route('/')
def home():
    return "Andromeda Droid Bot is Running!"

def run():
    # Menggunakan port dari environment atau default ke 8080
    port = int(os.environ.get('PORT', 8080))
    app.run(host='0.0.0.0', port=port)

def keep_alive():
    t = Thread(target=run)
    t.start()

# --- KONFIGURASI GEMINI & TELEGRAM ---
# Pastikan Anda sudah mengatur Environment Variables di Render/Koyeb
GEMINI_KEY = os.environ.get('GEMINI_API_KEY')
TELEGRAM_TOKEN = os.environ.get('TELEGRAM_TOKEN')

# Setup Gemini
genai.configure(api_key=GEMINI_KEY)
# Anda bisa menggunakan 'gemini-1.5-flash' (Cepat) atau 'gemini-1.5-pro' (Pintar)
model = genai.GenerativeModel('gemini-1.5-flash')

# Logging untuk memantau error di server
logging.basicConfig(format='%(asctime)s - %(name)s - %(levelname)s - %(message)s', level=logging.INFO)

# --- FUNGSI UTAMA RESPON BOT ---
async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_text = update.message.text
    chat_id = update.effective_chat.id

    # Efek sedang mengetik di Telegram
    await context.bot.send_chat_action(chat_id=chat_id, action="typing")

    try:
        # Prompt Tambahan: Memberi identitas bot sebagai asisten Andromeda Droid
        prompt = f"Anda adalah asisten AI profesional untuk Andromeda Droid. Jawablah pertanyaan berikut: {user_text}"
        
        response = model.generate_content(prompt)
        await update.message.reply_text(response.text)
        
    except Exception as e:
        logging.error(f"Error: {e}")
        await update.message.reply_text("Maaf, otak AI saya sedang mengalami gangguan teknis.")

# --- MENJALANKAN BOT ---
if __name__ == '__main__':
    # Jalankan server Flask di background
    keep_alive()
    
    # Inisialisasi Bot Telegram
    if not TELEGRAM_TOKEN:
        print("Error: TELEGRAM_TOKEN tidak ditemukan di Environment Variables!")
    else:
        application = ApplicationBuilder().token(TELEGRAM_TOKEN).build()
        
        # Handler untuk pesan teks biasa
        message_handler = MessageHandler(filters.TEXT & (~filters.COMMAND), handle_message)
        application.add_handler(message_handler)
        
        print("Bot Andromeda Droid aktif...")
        application.run_polling()

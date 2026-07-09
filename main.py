import os
import telebot
import yt_dlp
import threading
from http.server import SimpleHTTPRequestHandler, HTTPServer

# ⚠️ သင့်ရဲ့ Bot Token ကို ဒီမှာ ပြန်ထည့်ပါ
BOT_TOKEN = '8944676879:AAHoWm_ztJaa7t6nV-Ieq5jwBuSu3gJv52Q'
bot = telebot.TeleBot(BOT_TOKEN)

# --- Render ရဲ့ Free Tier မှာ Port Error မတက်အောင် ဝဘ်ဆိုက်အတု ဖွင့်ပေးခြင်း ---
def run_dummy_server():
    port = int(os.environ.get("PORT", 8080))
    server = HTTPServer(('0.0.0.0', port), SimpleHTTPRequestHandler)
    print(f"🌍 Dummy Server running on port {port}")
    server.serve_forever()

# TikTok MP3 Downloader Function
def download_tiktok_mp3(url):
    outtmpl = 'downloads/%(title)s.%(ext)s'
    ydl_opts = {
        'format': 'bestaudio/best',
        'outtmpl': outtmpl,
        'postprocessors': [{
            'key': 'FFmpegExtractAudio',
            'preferredcodec': 'mp3',
            'preferredquality': '192',
        }],
        'http_headers': {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
        }
    }
    if not os.path.exists('downloads'):
        os.makedirs('downloads')
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        info = ydl.extract_info(url, download=True)
        filename = ydl.prepare_filename(info)
        return os.path.splitext(filename)[0] + '.mp3'

@bot.message_handler(commands=['start', 'help'])
def send_welcome(message):
    bot.reply_to(message, "👋 မင်္ဂလာပါ! TikTok ဗီဒီယို Link ပို့ပေးရင် MP3 ပြောင်းပေးပါမယ်။")

@bot.message_handler(func=lambda message: True)
def handle_message(message):
    url = message.text
    if "tiktok.com" in url:
        status_msg = bot.reply_to(message, "⏳ MP3 ပြောင်းနေပါတယ်...")
        try:
            mp3_file = download_tiktok_mp3(url)
            with open(mp3_file, 'rb') as audio:
                bot.send_audio(message.chat.id, audio, caption="🎵 ရပါပြီဗျာ!")
            os.remove(mp3_file)
            bot.delete_message(message.chat.id, status_msg.message_id)
        except Exception as e:
            bot.edit_message_text(f"❌ Error: {str(e)}", message.chat.id, status_msg.message_id)
    else:
        bot.reply_to(message, "⚠️ TikTok Link ပဲ ပို့ပေးပါ။")

if __name__ == "__main__":
    # နောက်ကွယ်မှာ ဝဘ်ဆိုက်အတုကို Thread နဲ့ မောင်းထားမယ်
    threading.Thread(target=run_dummy_server, daemon=True).start()
    
    print("🎯 TikTok MP3 Downloader Bot စတင် အလုပ်လုပ်နေပါပြီ...")
    bot.infinity_polling()

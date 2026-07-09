import os
import telebot
import yt_dlp

# ⚠️ ဒီနေရာမှာ @BotFather ဆီကရတဲ့ ကိုယ်ပိုင် Token ကို ထည့်ပါ
BOT_TOKEN = '8944676879:AAHoWm_ztJaa7t6nV-Ieq5jwBuSu3gJv52Q'
bot = telebot.TeleBot(BOT_TOKEN)

# TikTok ကနေ MP3 ဒေါင်းလုဒ်ဆွဲပေးမယ့် Function
def download_tiktok_mp3(url):
    # ဒေါင်းလုဒ်လုပ်မယ့် ဖိုင်သိမ်းမယ့် ပုံစံနှင့် လမ်းကြောင်း
    outtmpl = 'downloads/%(title)s.%(ext)s'
    
    ydl_opts = {
        'format': 'bestaudio/best', # အကောင်းဆုံး အသံလိုင်းကို ယူမယ်
        'outtmpl': outtmpl,
        'postprocessors': [{
            'key': 'FFmpegExtractAudio', # FFmpeg သုံးပြီး အသံခွဲထုတ်မယ်
            'preferredcodec': 'mp3',     # MP3 ပုံစံပြောင်းမယ်
            'preferredquality': '192',   # Quality ကို 192kbps ထားမယ်
        }],
        # TikTok ပိတ်မကျစေဖို့ Browser အတု User-Agent ထည့်ခြင်း
        'http_headers': {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
        }
    }
    
    # downloads ဆိုတဲ့ Folder မရှိရင် ဆောက်မယ်
    if not os.path.exists('downloads'):
        os.makedirs('downloads')

    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        info = ydl.extract_info(url, download=True)
        filename = ydl.prepare_filename(info)
        # ဗီဒီယို extension (.mp4/.webp) ကနေ .mp3 သို့ ပြောင်းလဲသတ်မှတ်ခြင်း
        mp3_filename = os.path.splitext(filename)[0] + '.mp3'
        return mp3_filename

# /start သို့မဟုတ် /help ပို့လာရင် ပြန်မယ့် စာသား
@bot.message_handler(commands=['start', 'help'])
def send_welcome(message):
    welcome_text = (
        "👋 မင်္ဂလာပါ! ကျွန်တော်က TikTok ဗီဒီယိုတွေကို MP3 ပြောင်းပေးတဲ့ Bot ဖြစ်ပါတယ်။\n\n"
        "လင့်ခ် (Link) ကို ပို့ပေးလိုက်ပါ၊ ခေတ္တစောင့်ရင် MP3 ဖိုင် ပြန်ပို့ပေးပါမယ်။"
    )
    bot.reply_to(message, welcome_text)

# User ဆီက Link စာသား ရောက်လာရင် အလုပ်လုပ်မယ့်အပိုင်း
@bot.message_handler(func=lambda message: True)
def handle_message(message):
    url = message.text
    
    # TikTok Link ဟုတ်မဟုတ် စစ်ဆေးခြင်း
    if "tiktok.com" in url:
        status_msg = bot.reply_to(message, "⏳ TikTok ဗီဒီယိုကို ဒေါင်းလုဒ်ဆွဲပြီး MP3 ပြောင်းနေပါတယ်။ ခေတ္တစောင့်ဆိုင်းပေးပါ...")
        
        try:
            # ဗီဒီယိုကို MP3 ပြောင်းပြီး ဒေါင်းလုဒ်ဆွဲခြင်း
            mp3_file = download_tiktok_mp3(url)
            
            # ဒေါင်းလုဒ်ပြီးသွားရင် User ဆီ အော်ဒီယိုဖိုင် ပြန်ပို့ခြင်း
            with open(mp3_file, 'rb') as audio:
                bot.send_audio(message.chat.id, audio, caption="🎵 TikTok ကနေ ပြောင်းလဲထားတဲ့ MP3 ဖိုင်လေး ရပါပြီ!")
            
            # စက်ထဲမှာ နေရာမပြည့်အောင် ပို့ပြီးသားဖိုင်ကို ပြန်ဖျက်ခြင်း
            os.remove(mp3_file)
            bot.delete_message(message.chat.id, status_msg.message_id)
            
        except Exception as e:
            # တစ်ခုခုမှားယွင်းခဲ့ရင် ပြမယ့် Error Message
            bot.edit_message_text(f"❌ စနစ်ချို့ယွင်းမှု ဖြစ်သွားပါတယ်- {str(e)}", message.chat.id, status_msg.message_id)
    else:
        bot.reply_to(message, "⚠️ ကျေးဇူးပြု၍ မှန်ကန်သော TikTok ဗီဒီယို Link ကိုသာ ပို့ပေးပါ။")

# Bot ကို အမြဲတမ်း ပွင့်နေအောင် နှိုးထားခြင်း
print("🎯 TikTok MP3 Downloader Bot စတင် အလုပ်လုပ်နေပါပြီ...")
bot.infinity_polling()

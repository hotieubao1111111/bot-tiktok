import os
import yt_dlp
from telegram import Update, ReplyKeyboardMarkup
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, ContextTypes, filters

TOKEN = "8779188076:AAGi2EZN-7ngcnm06fMEiIDdvzCEwP0wafw"

DOWNLOAD_FOLDER = "downloads"

if not os.path.exists(DOWNLOAD_FOLDER):
    os.makedirs(DOWNLOAD_FOLDER)

menu = [
    ["📥 Tải video TikTok"],
    ["👤 Tải 100 video từ username"],
    ["ℹ️ Hướng dẫn"]
]

keyboard = ReplyKeyboardMarkup(menu, resize_keyboard=True)


# ===== DOWNLOAD VIDEO =====
def download_video(url):

    ydl_opts = {
        "format": "best",
        "outtmpl": f"{DOWNLOAD_FOLDER}/%(id)s.%(ext)s",
        "quiet": True
    }

    with yt_dlp.YoutubeDL(ydl_opts) as ydl:

        info = ydl.extract_info(url, download=True)

        return ydl.prepare_filename(info)


# ===== LAY VIDEO USERNAME =====
def get_user_videos(username, limit=100):

    username = username.replace("@", "")

    url = f"https://www.tiktok.com/@{username}"

    ydl_opts = {
        "extract_flat": True,
        "quiet": True
    }

    videos = []

    with yt_dlp.YoutubeDL(ydl_opts) as ydl:

        info = ydl.extract_info(url, download=False)

        for entry in info["entries"][:limit]:

            video_url = f"https://www.tiktok.com/@{username}/video/{entry['id']}"

            videos.append(video_url)

    return videos


# ===== START =====
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):

    context.user_data.clear()

    await update.message.reply_text(
        "🤖 Bot tải video TikTok\n\nChọn chức năng:",
        reply_markup=keyboard
    )


# ===== HANDLE =====
async def handle(update: Update, context: ContextTypes.DEFAULT_TYPE):

    text = update.message.text.strip()

    try:

        if text == "📥 Tải video TikTok":

            context.user_data["mode"] = "video"

            await update.message.reply_text(
                "📎 Gửi link video TikTok"
            )

            return

        if text == "👤 Tải 100 video từ username":

            context.user_data["mode"] = "username"

            await update.message.reply_text(
                "👤 Gửi username TikTok\nVí dụ: lingemyeeu.19"
            )

            return

        if text == "ℹ️ Hướng dẫn":

            await update.message.reply_text(
                "Cách dùng:\n\n"
                "1️⃣ Bấm tải video rồi gửi link\n\n"
                "2️⃣ Hoặc bấm tải username để tải 100 video"
            )

            return

        mode = context.user_data.get("mode")


        # ===== TAI VIDEO LINK =====
        if mode == "video":

            await update.message.reply_text("⏳ Đang tải video...")

            file = download_video(text)

            await update.message.reply_video(video=open(file, "rb"))

            os.remove(file)

            return


        # ===== TAI VIDEO USERNAME =====
        if mode == "username":

            await update.message.reply_text("🔎 Đang lấy danh sách video...")

            videos = get_user_videos(text, 100)

            count = 0

            for v in videos:

                try:

                    file = download_video(v)

                    await update.message.reply_video(video=open(file, "rb"))

                    os.remove(file)

                    count += 1

                except:
                    pass

            await update.message.reply_text(f"✅ Đã tải {count} video")

            return


        await update.message.reply_text(
            "❗ Hãy bấm /start rồi chọn chức năng"
        )

    except Exception as e:

        await update.message.reply_text(f"❌ Lỗi: {e}")


app = ApplicationBuilder().token(TOKEN).build()

app.add_handler(CommandHandler("start", start))
app.add_handler(MessageHandler(filters.TEXT, handle))

print("🤖 Bot đang chạy...")

app.run_polling()
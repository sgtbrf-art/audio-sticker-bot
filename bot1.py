import os
import asyncio
import tempfile
import subprocess
import imageio_ffmpeg

from telegram import Update
from telegram.ext import (
    Application,
    MessageHandler,
    CommandHandler,
    ContextTypes,
    filters
)

TOKEN = os.environ["BOT_TOKEN"]

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "أهلاً بيك ❤️\n"
        "ابعتلي ملف صوت أو فيديو وهجهزهولك."
    )

async def convert(update: Update, context: ContextTypes.DEFAULT_TYPE):
    msg = update.message

    media = msg.voice or msg.audio or msg.video or msg.document

    if not media:
        return

    await msg.reply_text("جاري تحويل الملف... ⏳")

    try:
        with tempfile.TemporaryDirectory() as folder:
            input_path = os.path.join(folder, "input")
            output_path = os.path.join(folder, "output.ogg")

            file = await context.bot.get_file(media.file_id)
            await file.download_to_drive(input_path)

            ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()

            await asyncio.to_thread(
                subprocess.run,
                [
                    ffmpeg, "-y",
                    "-i", input_path,
                    "-vn",
                    "-c:a", "libopus",
                    "-b:a", "48k",
                    "-ac", "1",
                    "-f", "ogg",
                    output_path
                ],
                check=True,
                capture_output=True
            )

            with open(output_path, "rb") as audio:
                await msg.reply_voice(voice=audio)

    except Exception as e:
        await msg.reply_text("حصل خطأ أثناء التحويل، حاول بملف تاني.")

app = Application.builder().token(TOKEN).build()

app.add_handler(CommandHandler("start", start))
app.add_handler(MessageHandler(
    filters.VOICE | filters.AUDIO | filters.VIDEO | filters.Document.ALL,
    convert
))

app.run_polling()

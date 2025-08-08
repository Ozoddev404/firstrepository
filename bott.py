import os
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, filters, ContextTypes
from fpdf import FPDF
from PIL import Image
import tempfile

TOKEN = os.getenv("BOT_TOKEN")  # Railway'da token shu yerga keladi

# /start komandasi
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Salom! 👋 Men JPG yoki PNG rasmlarni PDF ga aylantiraman.\n"
        "📌 Bir nechta rasm yuborsang ham bo‘ladi.\n"
        "Tayyor bo‘lsang — rasm(lar)ni yubor!"
    )

# Foydalanuvchidan rasm olish
async def handle_images(update: Update, context: ContextTypes.DEFAULT_TYPE):
    photos = update.message.photo
    if not photos:
        await update.message.reply_text("Iltimos, faqat rasm yubor!")
        return

    # Eng katta sifatdagi rasmni olish
    photo_file = await photos[-1].get_file()

    # Vaqtinchalik saqlash
    with tempfile.NamedTemporaryFile(delete=False, suffix=".jpg") as tf:
        await photo_file.download_to_drive(custom_path=tf.name)
        context.user_data.setdefault("images", []).append(tf.name)

    await update.message.reply_text("✅ Rasm qabul qilindi. Yana yuborishingiz mumkin yoki /done bosing.")

# /done komandasi - PDF yaratish
async def done(update: Update, context: ContextTypes.DEFAULT_TYPE):
    images = context.user_data.get("images", [])
    if not images:
        await update.message.reply_text("Avval rasm yuboring.")
        return

    pdf_path = tempfile.mktemp(suffix=".pdf")
    pdf = FPDF()
    for img_path in images:
        img = Image.open(img_path)
        img_rgb = img.convert("RGB")
        temp_img_path = img_path + "_rgb.jpg"
        img_rgb.save(temp_img_path)

        pdf.add_page()
        pdf.image(temp_img_path, x=10, y=10, w=190)

    pdf.output(pdf_path)

    with open(pdf_path, "rb") as f:
        await update.message.reply_document(f, filename="converted.pdf")

    # Tozalash
    for file in images:
        os.remove(file)
    os.remove(pdf_path)
    context.user_data["images"] = []

# Bot ishga tushirish
def main():
    app = ApplicationBuilder().token(TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.PHOTO, handle_images))
    app.add_handler(CommandHandler("done", done))

    app.run_polling()

if __name__ == "__main__":
    main()

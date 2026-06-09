from flask import Flask
from threading import Thread

app = Flask(__name__)

@app.route('/')
def home():
    return "Bot ishlayapti!"

def run():
    app.run(host='0.0.0.0', port=8080)

def keep_alive():
    t = Thread(target=run)
    t.start()

import os
import logging
from datetime import datetime
from telegram import (
    Update, KeyboardButton, ReplyKeyboardMarkup,
    InlineKeyboardButton, InlineKeyboardMarkup
)
from telegram.ext import (
    Application, CommandHandler, MessageHandler,
    CallbackQueryHandler, ContextTypes, filters
)
from database import db

logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

BOT_TOKEN = os.getenv("BOT_TOKEN")
ADMIN_ID = int(os.getenv("ADMIN_ID", "0"))  # Admin Telegram ID

# ─────────────────────────────────────────────
# KLAVIATURALAR
# ─────────────────────────────────────────────

def main_menu_client():
    keyboard = [
        [KeyboardButton("🚕 Taksi chaqirish")],
        [KeyboardButton("📞 Taksichilar ro'yxati")],
        [KeyboardButton("ℹ️ Yordam")]
    ]
    return ReplyKeyboardMarkup(keyboard, resize_keyboard=True)

def main_menu_driver():
    keyboard = [
        [KeyboardButton("🟢 Bo'sh"), KeyboardButton("🔴 Band")],
        [KeyboardButton("📊 Mening hisobim")],
        [KeyboardButton("ℹ️ Yordam")]
    ]
    return ReplyKeyboardMarkup(keyboard, resize_keyboard=True)

def main_menu_admin():
    keyboard = [
        [KeyboardButton("👥 Taksichilar"), KeyboardButton("💰 To'lovlar")],
        [KeyboardButton("📢 Xabar yuborish"), KeyboardButton("📊 Statistika")]
    ]
    return ReplyKeyboardMarkup(keyboard, resize_keyboard=True)

def location_keyboard():
    keyboard = [
        [KeyboardButton("📍 Jonli geolokatsiya yuborish", request_location=True)],
        [KeyboardButton("✏️ Manzilni yozish")],
        [KeyboardButton("🔙 Orqaga")]
    ]
    return ReplyKeyboardMarkup(keyboard, resize_keyboard=True)

def phone_keyboard():
    keyboard = [
        [KeyboardButton("📱 Telefon raqamimni yuborish", request_contact=True)],
        [KeyboardButton("🔙 Orqaga")]
    ]
    return ReplyKeyboardMarkup(keyboard, resize_keyboard=True)

def accept_keyboard(client_id, request_id):
    keyboard = [
        [InlineKeyboardButton("✅ Qabul qilish", callback_data=f"accept_{client_id}_{request_id}")]
    ]
    return InlineKeyboardMarkup(keyboard)

# ─────────────────────────────────────────────
# /START VA /HELP BUYRUQLARI
# ─────────────────────────────────────────────

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    user_id = user.id

    if user_id == ADMIN_ID:
        await update.message.reply_text(
            f"👨‍💼 Xush kelibsiz, Admin!\nSiz tizimni boshqarasiz.",
            reply_markup=main_menu_admin()
        )
        return

    existing = db.get_user(user_id)

    if existing:
        role = existing["role"]
        if role == "driver":
            status = existing.get("status", "busy")
            emoji = "🟢" if status == "free" else "🔴"
            await update.message.reply_text(
                f"Xush kelibsiz, {user.first_name}! {emoji}\nSiz taksichi sifatida ro'yxatdasiz.",
                reply_markup=main_menu_driver()
            )
        else:
            await update.message.reply_text(
                f"Xush kelibsiz, {user.first_name}! 🚕\nTaksi chaqirish uchun tugmani bosing.",
                reply_markup=main_menu_client()
            )
        return

    # Yangi foydalanuvchi — rol tanlash
    keyboard = [
        [InlineKeyboardButton("🚶 Mijoz sifatida", callback_data="role_client")],
        [InlineKeyboardButton("🚕 Taksichi sifatida", callback_data="role_driver")]
    ]
    await update.message.reply_text(
        f"Salom, {user.first_name}! 👋\n\n"
        f"Qishlog'imizning taksi botiga xush kelibsiz!\n\n"
        f"Siz kim sifatida ro'yxatdan o'tmoqchisiz?",
        reply_markup=InlineKeyboardMarkup(keyboard)
    )

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id

    # Admin uchun yordam matni
    if user_id == ADMIN_ID:
        await update.message.reply_text(
            "👨‍💼 Admin paneli yo'riqnomasi:\n\n"
            "👥 Taksichilar — Barcha ro'yxatdan o'tgan haydovchilarni ko'rish\n"
            "💰 To'lovlar — Haydovchilar oylik obunasini tasdiqlash\n"
            "📢 Xabar yuborish — Botning barcha a'zolariga xabar tarqatish\n"
            "📊 Statistika — Botdagi jami foydalanuvchilar va buyurtmalar hisoboti"
        )
        return

    user_data = db.get_user(user_id)
    if not user_data:
        await update.message.reply_text(
            "👋 Botdan foydalanish uchun avval /start buyrug'ini bosing va ro'yxatdan o'ting."
        )
        return

    role = user_data.get("role")
    
    # Taksichi uchun yordam matni
    if role == "driver":
        await update.message.reply_text(
            "ℹ️ Taksichi uchun yo'riqnoma:\n\n"
            "🟢 Bo'sh — mijoz so'rovlarini qabul qilish rejimini yoqish\n"
            "🔴 Band — so'rovlar kelishini vaqtincha to'xtatish\n"
            "💳 Oylik to'lov: 50,000 so'm\n\n"
            "Muammo yoki oylik to'lov masalasida admin bilan bog'laning."
        )
    # Mijoz uchun yordam matni
    else:
        await update.message.reply_text(
            "ℹ️ Bot haqida:\n\n"
            "1. 🚕 Taksi chaqirish — geolokatsiya yoki manzil yuboring, tizim sizga eng yaqin bo'sh haydovchini topadi.\n"
            "2. 📞 Taksichilar ro'yxati — ayni vaqtda bo'sh bo'lgan barcha taksichilar raqamlarini ko'ring.\n\n"
            "Muammo yuzaga kelsa, admin bilan bog'lanishingiz mumkin."
        )

# ─────────────────────────────────────────────
# ROL TANLASH
# ─────────────────────────────────────────────

async def role_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    user = query.from_user
    data = query.data

    if data == "role_client":
        db.create_user(user.id, user.first_name, user.username or "", "client")
        await query.message.reply_text(
            "✅ Siz mijoz sifatida ro'yxatdan o'tdingiz!\n\nTaksi chaqirish uchun tugmani bosing.",
            reply_markup=main_menu_client()
        )

    elif data == "role_driver":
        context.user_data["waiting_for"] = "driver_phone"
        await query.message.reply_text(
            "📱 Taksichi bo'lish uchun telefon raqamingizni yuboring:",
            reply_markup=phone_keyboard()
        )

# ─────────────────────────────────────────────
# TELEFON RAQAM QABUL QILISH
# ─────────────────────────────────────────────

async def contact_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    contact = update.message.contact
    phone = contact.phone_number

    waiting = context.user_data.get("waiting_for")

    if waiting == "driver_phone":
        db.create_user(user.id, user.first_name, user.username or "", "driver", phone)
        context.user_data.clear()

        # Adminga xabar
        await context.bot.send_message(
            ADMIN_ID,
            f"🆕 Yangi taksichi ro'yxatdan o'tdi!\n\n"
            f"👤 Ism: {user.first_name}\n"
            f"📱 Tel: {phone}\n"
            f"🆔 ID: {user.id}\n\n"
            f"To'lov tasdiqlash uchun /admin buyrug'ini ishlating."
        )

        await update.message.reply_text(
            f"✅ Ro'yxatdan o'tdingiz!\n\n"
            f"📱 Raqamingiz: {phone}\n\n"
            f"⏳ Admin to'lovni tasdiqlaguncha kuting.\n"
            f"Oylik to'lov: 50,000 so'm\n\n"
            f"To'lov haqida admin bilan bog'laning: /admin",
            reply_markup=main_menu_driver()
        )

# ─────────────────────────────────────────────
# TAKSI CHAQIRISH
# ─────────────────────────────────────────────

async def message_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    text = update.message.text
    user_id = user.id

    if user_id == ADMIN_ID:
        await admin_handler(update, context)
        return

    user_data = db.get_user(user_id)
    if not user_data:
        await start(update, context)
        return

    role = user_data["role"]

    # ── MIJOZ ──
    if role == "client":
        if text == "🚕 Taksi chaqirish":
            context.user_data["waiting_for"] = "location"
            await update.message.reply_text(
                "📍 Joylashuvingizni yuboring yoki manzilni yozing:",
                reply_markup=location_keyboard()
            )

        elif text == "✏️ Manzilni yozish":
            context.user_data["waiting_for"] = "address_text"
            await update.message.reply_text(
                "✏️ Manzilni yozing (masalan: Markaziy ko'cha, 15-uy):",
                reply_markup=ReplyKeyboardMarkup([[KeyboardButton("🔙 Orqaga")]], resize_keyboard=True)
            )

        elif text == "📞 Taksichilar ro'yxati":
            drivers = db.get_free_drivers()
            if not drivers:
                await update.message.reply_text("😔 Hozir bo'sh taksichi yo'q.")
                return
            msg = "🚕 Bo'sh taksichilar:\n\n"
            for d in drivers:
                msg += f"👤 {d['name']} — 📱 {d['phone']}\n"
            await update.message.reply_text(msg)

        elif text == "ℹ️ Yordam":
            await update.message.reply_text(
                "ℹ️ Bot haqida:\n\n"
                "1. 🚕 Taksi chaqirish — geolokatsiya yoki manzil yuboring\n"
                "2. 📞 Taksichilar ro'yxati — bo'sh taksichilarni ko'ring\n\n"
                "Muammo bo'lsa admin bilan bog'laning."
            )

        elif text == "🔙 Orqaga":
            context.user_data.clear()
            await update.message.reply_text("🏠 Asosiy menyu:", reply_markup=main_menu_client())

        elif context.user_data.get("waiting_for") == "address_text":
            # Matnli manzil qabul qilindi
            address = text
            context.user_data.clear()
            await send_request_to_drivers(update, context, user_data, address=address)

    # ── TAKSICHI ──
    elif role == "driver":
        if text == "🟢 Bo'sh":
            if not db.is_subscription_active(user_id):
                await update.message.reply_text(
                    "⚠️ Sizning obunangiz faol emas!\n"
                    "Oylik to'lov: 50,000 so'm\n"
                    "To'lov uchun admin bilan bog'laning."
                )
                return
            db.update_driver_status(user_id, "free")
            await update.message.reply_text("🟢 Siz endi bo'sh holatdasiz! So'rovlar keladi.")

        elif text == "🔴 Band":
            db.update_driver_status(user_id, "busy")
            await update.message.reply_text("🔴 Siz band holatga o'tdingiz.")

        elif text == "📊 Mening hisobim":
            info = db.get_user(user_id)
            sub_end = info.get("subscription_end", "Faol emas")
            status = "🟢 Bo'sh" if info.get("status") == "free" else "🔴 Band"
            await update.message.reply_text(
                f"📊 Sizning hisobingiz:\n\n"
                f"👤 Ism: {info['name']}\n"
                f"📱 Tel: {info.get('phone', 'Kiritilmagan')}\n"
                f"🔄 Holat: {status}\n"
                f"💳 Obuna: {sub_end}\n"
                f"✅ Qabul qilingan buyurtmalar: {info.get('total_orders', 0)}"
            )

        elif text == "ℹ️ Yordam":
            await update.message.reply_text(
                "ℹ️ Taksichi uchun yo'riqnoma:\n\n"
                "🟢 Bo'sh — mijoz so'rovlarini qabul qilish\n"
                "🔴 Band — so'rovlar kelmaydi\n"
                "💳 Oylik to'lov: 50,000 so'm\n\n"
                "To'lov uchun admin bilan bog'laning."
            )

# ─────────────────────────────────────────────
# GEOLOKATSIYA QABUL QILISH
# ─────────────────────────────────────────────

async def location_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    user_data = db.get_user(user.id)

    if not user_data or user_data["role"] != "client":
        return

    location = update.message.location
    context.user_data.clear()

    await send_request_to_drivers(update, context, user_data, location=location)

async def send_request_to_drivers(update, context, user_data, location=None, address=None):
    user = update.effective_user
    drivers = db.get_free_drivers()
    request_id = db.create_request(user.id, address or "Geolokatsiya")

    if not drivers:
        await update.message.reply_text(
            "😔 Hozir bo'sh taksichi yo'q.\nBiroz kuting va qayta urinib ko'ring.",
            reply_markup=main_menu_client()
        )
        return

    client_phone = user_data.get("phone", "Ko'rsatilmagan")
    sent_count = 0

    for driver in drivers:
        try:
            username_str = user.username or "Yo'q"
            msg = (
                f"🚕 Yangi mijoz so'rovi!\n\n"
                f"👤 Mijoz: {user.first_name}\n"
                f"📱 Tel: {client_phone}\n"
                f"🆔 Telegram: @{username_str}\n"
            )
            if address:
                msg += f"📍 Manzil: {address}\n"

            if location:
                await context.bot.send_message(driver["telegram_id"], msg)
                await context.bot.send_location(
                    driver["telegram_id"],
                    latitude=location.latitude,
                    longitude=location.longitude,
                    live_period=600,  # 10 daqiqa jonli
                    reply_markup=accept_keyboard(user.id, request_id)
                )
            else:
                await context.bot.send_message(
                    driver["telegram_id"],
                    msg,
                    reply_markup=accept_keyboard(user.id, request_id)
                )
            sent_count += 1
        except Exception as e:
            logger.error(f"Driver {driver['telegram_id']} ga yuborishda xato: {e}")

    await update.message.reply_text(
        f"✅ So'rovingiz {sent_count} ta taksichiga yuborildi!\n"
        f"Tez orada bog'lanishadi. 🚕",
        reply_markup=main_menu_client()
    )

# ─────────────────────────────────────────────
# QABUL QILISH CALLBACK
# ─────────────────────────────────────────────

async def accept_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    driver = query.from_user
    data = query.data  # accept_{client_id}_{request_id}

    parts = data.split("_")
    client_id = int(parts[1])
    request_id = int(parts[2])

    driver_data = db.get_user(driver.id)
    if not driver_data:
        return

    # So'rovni yopish
    db.close_request(request_id, driver.id)
    db.update_driver_status(driver.id, "busy")
    db.increment_orders(driver.id)

    driver_phone = driver_data.get("phone", "Ko'rsatilmagan")

    # Mijozga xabar
    try:
        await context.bot.send_message(
            client_id,
            f"🎉 Taksi topildi!\n\n"
            f"👤 Taksichi: {driver.first_name}\n"
            f"📱 Tel: {driver_phone}\n"
            f"🆔 Telegram: @{driver.username or 'Yoq'}\n\n"
            f"Taksichi siz bilan bog'lanadi!"
        )
    except Exception as e:
        logger.error(f"Mijozga xabar yuborishda xato: {e}")

    await query.edit_message_caption(
        caption=f"✅ Qabul qilindi! Mijoz: {client_id}"
    ) if query.message.caption else None

    await context.bot.send_message(
        driver.id,
        f"✅ So'rovni qabul qildingiz!\n"
        f"Mijoz bilan bog'laning.\n\n"
        f"Yetkazib bo'lgach 🔴 Band tugmasini bosing."
    )

# ─────────────────────────────────────────────
# ADMIN PANEL
# ─────────────────────────────────────────────

async def admin_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text

    if text == "👥 Taksichilar":
        drivers = db.get_all_drivers()
        if not drivers:
            await update.message.reply_text("Hali taksichi yo'q.")
            return
        msg = "🚕 Barcha taksichilar:\n\n"
        for d in drivers:
            status = "🟢" if d.get("status") == "free" else "🔴"
            sub = "✅" if db.is_subscription_active(d["telegram_id"]) else "❌"
            msg += f"{status} {d['name']} | 📱{d.get('phone','?')} | Obuna:{sub}\n"
        await update.message.reply_text(msg)

    elif text == "💰 To'lovlar":
        drivers = db.get_all_drivers()
        msg = "💰 Obuna holati:\n\n"
        for d in drivers:
            active = "✅ Faol" if db.is_subscription_active(d["telegram_id"]) else "❌ To'lanmagan"
            keyboard = [[InlineKeyboardButton(
                f"✅ {d['name']} obunasini tasdiqlash",
                callback_data=f"pay_{d['telegram_id']}"
            )]]
            await update.message.reply_text(
                f"👤 {d['name']} | {d.get('phone','?')}\nHolat: {active}",
                reply_markup=InlineKeyboardMarkup(keyboard)
            )

    elif text == "📊 Statistika":
        stats = db.get_statistics()
        await update.message.reply_text(
            f"📊 Statistika:\n\n"
            f"👥 Jami mijozlar: {stats['clients']}\n"
            f"🚕 Jami taksichilar: {stats['drivers']}\n"
            f"✅ Faol obunalar: {stats['active_subs']}\n"
            f"📋 Bugungi so'rovlar: {stats['today_requests']}\n"
        )

    elif text == "📢 Xabar yuborish":
        context.user_data["waiting_for"] = "broadcast"
        await update.message.reply_text("📢 Barcha foydalanuvchilarga yuboriladigan xabarni yozing:")

    elif context.user_data.get("waiting_for") == "broadcast":
        context.user_data.clear()
        all_users = db.get_all_users()
        success = 0
        for u in all_users:
            try:
                await context.bot.send_message(u["telegram_id"], f"📢 Admin xabari:\n\n{text}")
                success += 1
            except:
                pass
        await update.message.reply_text(f"✅ {success} ta foydalanuvchiga yuborildi.")

async def pay_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    if query.from_user.id != ADMIN_ID:
        return

    driver_id = int(query.data.split("_")[1])
    db.activate_subscription(driver_id)

    await query.edit_message_text(f"✅ Obuna faollashtirildi! Driver ID: {driver_id}")

    try:
        await context.bot.send_message(
            driver_id,
            "🎉 Obunangiz faollashtirildi!\n"
            "Endi 🟢 Bo'sh tugmasini bosib so'rovlarni qabul qilishingiz mumkin."
        )
    except:
        pass

# ─────────────────────────────────────────────
# MAIN
# ─────────────────────────────────────────────

def main():
    app = Application.builder().token(BOT_TOKEN).build()

    # Komandalar ro'yxatiga /start va /help qo'shildi
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_command))
    
    app.add_handler(MessageHandler(filters.CONTACT, contact_handler))
    app.add_handler(MessageHandler(filters.LOCATION, location_handler))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, message_handler))
    app.add_handler(CallbackQueryHandler(role_callback, pattern="^role_"))
    app.add_handler(CallbackQueryHandler(accept_callback, pattern="^accept_"))
    app.add_handler(CallbackQueryHandler(pay_callback, pattern="^pay_"))

    logger.info("Bot ishga tushdi...")
    app.run_polling()

if __name__ == "__main__":
    keep_alive()
    main()
# bot.py
import telebot
from telebot import types
import json
import os
from datetime import datetime

# --------------- SOZLAMALAR ----------------
BOT_TOKEN = "8570575014:AAEGtqglRfSCS_S080myel-6QjBEZuqWB4k"       # Bot tokenini shu yerga qo'ying
WEBAPP_URL = "https://spontaneous-klepon-e2e61e.netlify.app" # Mini App hosting URL
ADMIN_CHAT_ID = 1838286680                  # Admin chat ID (telegramda o'zingizning ID)

bot = telebot.TeleBot(BOT_TOKEN)
ORDERS_FILE = "orders.json"

# ----------------- FUNKSIYALAR ----------------
def load_orders():
    if os.path.exists(ORDERS_FILE):
        with open(ORDERS_FILE,"r",encoding="utf-8") as f:
            return json.load(f)
    return []

def save_orders(orders):
    with open(ORDERS_FILE,"w",encoding="utf-8") as f:
        json.dump(orders,f,ensure_ascii=False,indent=2)

# ----------------- START / BOT TUGMA ----------------
@bot.message_handler(commands=['start'])
def cmd_start(m):
    markup = types.InlineKeyboardMarkup()
    btn = types.InlineKeyboardButton("🍾 KOTTA ALKO MARKET", web_app=types.WebAppInfo(WEBAPP_URL))
    markup.add(btn)
    bot.send_message(m.chat.id, "KOTTA ALKO MARKET ga xush kelibsiz!\nTugmani bosing va bozorni ko‘ring.", reply_markup=markup)

# Chat ID olish (test uchun)
@bot.message_handler(commands=['getid'])
def cmd_getid(m):
    bot.send_message(m.chat.id, f"Sizning chat id: {m.chat.id}")

# ----------------- WEB APP DATA QABUL QILISH ----------------
@bot.message_handler(content_types=['web_app_data'])
def web_app_handler(m):
    try:
        data = json.loads(m.web_app_data.data)
    except Exception as e:
        bot.send_message(m.chat.id, "Xatolik: noto'g'ri formatdagi ma'lumot.")
        return

    if data.get("type") == "order":
        order = data.get("order")
        # Buyurtmalarni saqlash
        orders = load_orders()
        orders.append(order)
        save_orders(orders)

        # Foydalanuvchiga xabar
        text = f"✅ Yangi buyurtma qabul qilindi!\n\n"
        text += f"📌 Buyurtma ID: <b>{order['id']}</b>\n"
        text += f"👤 Telefon: {order.get('buyer_phone','-')}\n"
        text += f"📍 Manzil: {order.get('buyer_addr','-')}\n"
        text += f"🕒 Vaqt: {order.get('created_at')}\n\n"
        text += "📦 Mahsulotlar:\n"
        total = 0
        for it in order.get("items",[]):
            text += f" - {it['name']} | {it.get('size','')} | {it['price']} so'm\n"
            total += it.get('price',0)
        text += f"\n💰 Jami: {total} so'm\n\n"
        text += "➡ Endi siz karta orqali o‘tkazma qilasiz va skrinshotni shu botga yuborasiz."

        bot.send_message(m.chat.id, text, parse_mode="HTML")

        # Adminni xabardor qilish
        try:
            bot.send_message(ADMIN_CHAT_ID, f"🆕 Yangi buyurtma: <b>{order['id']}</b>\nTelefon: {order.get('buyer_phone')} \nJami: {total} so'm", parse_mode="HTML")
        except Exception as e:
            bot.send_message(m.chat.id, "🔥 Diqqat: adminga xabar yuborib bo'lmadi — ADMIN_CHAT_ID ni tekshiring.")

    else:
        bot.send_message(m.chat.id, "Noma'lum web_app data.")

# ----------------- FOTO QABUL QILISH ----------------
@bot.message_handler(content_types=['photo'])
def handle_photo(m):
    caption = (m.caption or "").strip()
    forward_text = f"📸 Chek/skrinshot keldi.\nFrom: @{m.from_user.username or m.from_user.first_name} (id: {m.from_user.id})\n"
    if caption:
        forward_text += f"Caption: {caption}\n"
    try:
        file_id = m.photo[-1].file_id
        bot.send_message(ADMIN_CHAT_ID, forward_text)
        bot.send_photo(ADMIN_CHAT_ID, file_id)
        bot.send_message(m.chat.id, "Skrinshot qabul qilindi — adminga yuborildi. Tez orada siz bilan bog'lanamiz.")
    except Exception as e:
        bot.send_message(m.chat.id, "Xatolik: skrinshotni yuborib bo'lmadi. Iltimos qayta urinib ko'ring.")
        print("ERR forward photo:", e)

# ----------------- BOTNI ISHGA TUSHIRISH ----------------
if __name__ == "__main__":
    print("Bot ishga tushdi...")
    bot.infinity_polling()

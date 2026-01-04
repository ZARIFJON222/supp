from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import Command
from aiogram.types import (
    KeyboardButton, ReplyKeyboardMarkup, ReplyKeyboardRemove, 
    InlineKeyboardMarkup, InlineKeyboardButton
)
import asyncio
import os  # <-- QO‘SHILDI

# ==========================
# BOT TOKEN VA ADMIN ID
# ==========================
TOKEN = os.environ.get("BOT_TOKEN")  # <-- TO‘G‘IRLANDI
if not TOKEN:
    raise ValueError("BOT_TOKEN topilmadi!")

ADMIN_ID = 7958070473

bot = Bot(token=TOKEN)
dp = Dispatcher()


# Foydalanuvchi ma'lumotlarini vaqtinchalik saqlash
user_states = {}

# ==========================
# ASOSIY MENU (Reply Keyboard)
# ==========================
def main_menu():
    kb = [
        [KeyboardButton(text="Savol berish ❓")],
        [KeyboardButton(text="Bot yaratish uchun ariza 🚀")]
    ]
    return ReplyKeyboardMarkup(keyboard=kb, resize_keyboard=True)

# ==========================
# START COMMAND
# ==========================
@dp.message(Command("start"))
async def start(message: types.Message):
    kb = ReplyKeyboardMarkup(
        keyboard=[[KeyboardButton(text="Kontakt ulashish 📱", request_contact=True)]],
        resize_keyboard=True,
        one_time_keyboard=True
    )
    await message.answer(
        "Assalomu alaykum! Doza support botiga xush kelibsiz.\nRo'yxatdan o'tish uchun kontaktni yuboring:",
        reply_markup=kb
    )

# ==========================
# KONTAKT QABUL QILISH
# ==========================
@dp.message(F.contact)
async def contact_received(message: types.Message):
    user_id = message.from_user.id
    # Foydalanuvchi ma'lumotlarini lug'atda yaratish
    user_states[user_id] = {"contact": message.contact.phone_number, "state": None, "bot_type": None}
    
    # Adminga yangi user haqida xabar
    await bot.send_message(ADMIN_ID, f"🆕 Yangi user:\nIsm: {message.from_user.first_name}\nTel: {message.contact.phone_number}")

    await message.answer("Muvaffaqiyatli ro'yxatdan o'tdingiz! Menyudan foydalanishingiz mumkin:", reply_markup=main_menu())

# ==========================
# ASOSIY MENU TUGMALARI ISHLOVCHI
# ==========================
@dp.message(F.text == "Savol berish ❓")
async def ask_question_start(message: types.Message):
    user_id = message.from_user.id
    # Xavfsizlik uchun tekshiruv
    if user_id not in user_states:
        user_states[user_id] = {"contact": "Noma'lum", "state": None}
    
    user_states[user_id]["state"] = "waiting_question"
    await message.answer("Savolingizni yozib qoldiring, men uni adminga yetkazaman:", reply_markup=main_menu())

@dp.message(F.text == "Bot yaratish uchun ariza 🚀")
async def create_bot_start(message: types.Message):
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="Magazin Bot 🛒", callback_data="type_magazin")],
        [InlineKeyboardButton(text="Admin/Support Bot 🎧", callback_data="type_support")],
        [InlineKeyboardButton(text="To'lov tizimi 💸", callback_data="type_payment")],
        [InlineKeyboardButton(text="Boshqa tur 🛠", callback_data="type_other")]
    ])
    await message.answer("Qanday bot yaratmoqchisiz? Tanlang:", reply_markup=kb)

# ==========================
# BOT TURI VA BYUDJET (Inline Callbacks)
# ==========================
@dp.callback_query(F.data.startswith("type_"))
async def bot_type_callback(callback: types.CallbackQuery):
    user_id = callback.from_user.id
    # !!! KEYERROR OLDINI OLISH !!!
    if user_id not in user_states:
        user_states[user_id] = {"contact": "Noma'lum", "state": None}

    bot_type = callback.data.split("_")[1].capitalize()
    user_states[user_id]["bot_type"] = bot_type
    
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="100k - 250k", callback_data="budget_100_250")],
        [InlineKeyboardButton(text="250k - 400k", callback_data="budget_250_400")],
        [InlineKeyboardButton(text="400k - 650k", callback_data="budget_400_650")]
    ])
    await callback.message.edit_text(f"Tanlangan tur: {bot_type}\nByudjetingizni tanlang:", reply_markup=kb)

@dp.callback_query(F.data.startswith("budget_"))
async def budget_callback(callback: types.CallbackQuery):
    user_id = callback.from_user.id
    # !!! KEYERROR OLDINI OLISH !!!
    if user_id not in user_states:
        user_states[user_id] = {"contact": "Noma'lum", "state": None}

    budget = callback.data.replace("budget_", "").replace("_", " ")
    data = user_states.get(user_id, {})
    
    await callback.message.edit_text("Arizangiz qabul qilindi ✅ Tez orada bog'lanamiz.")

    # Adminga ariza yuborish
    await bot.send_message(
        ADMIN_ID,
        f"🚀 **YANGI ARIZA**\n\n"
        f"👤 User: @{callback.from_user.username if callback.from_user.username else 'Username yo`q'}\n"
        f"📞 Tel: {data.get('contact', 'Noma`lum')}\n"
        f"🤖 Bot turi: {data.get('bot_type', 'Tanlanmagan')}\n"
        f"💰 Byudjet: {budget}"
    )
    await callback.answer()

# ==========================
# SAVOLNI ADMINGA YUBORISH (Text Handler)
# ==========================
@dp.message(F.text)
async def handle_all_text(message: types.Message):
    user_id = message.from_user.id
    
    # Agar foydalanuvchi savol berish holatida bo'lsa
    if user_id in user_states and user_states[user_id].get("state") == "waiting_question":
        contact = user_states[user_id].get('contact', 'Noma`lum')
        await message.answer("Savolingiz adminga yuborildi ✅")
        await bot.send_message(
            ADMIN_ID, 
            f"❓ **SAVOL**\nUser: @{message.from_user.username if message.from_user.username else 'Username yo`q'}\nTel: {contact}\nSavol: {message.text}"
        )
        user_states[user_id]["state"] = None
    else:
        # Menyu tugmalaridan boshqa narsa yozsa
        if message.text not in ["Savol berish ❓", "Bot yaratish uchun ariza 🚀"]:
            await message.answer("Iltimos, pastdagi menyudan foydalaning.", reply_markup=main_menu())

# ==========================
# RUN
# ==========================
async def main():
    print("Bot ishga tushdi...")
    await dp.start_polling(bot)

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("Bot to'xtatildi.")
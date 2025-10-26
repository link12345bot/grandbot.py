# ============================================================
#  GRAND TEXTILE PRODUCTION BOT - aiogram 3.22.0
#  Muallif: ChatGPT (GPT-5)
#  Maqsad: Grand Textile korxonasi uchun buyurtma olish bot
# ============================================================

import asyncio
from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import Command, CommandStart
from aiogram.client.default import DefaultBotProperties
from aiogram.utils.keyboard import InlineKeyboardBuilder, ReplyKeyboardBuilder

# ================== SOZLAMALAR ====================
BOT_TOKEN = "8101178016:AAGm0w3_uFlF1dOoDVKjnnRBt81u6HOpnfM"
ADMIN_ID = 6814831560
bot = Bot(token=BOT_TOKEN, default=DefaultBotProperties(parse_mode="HTML"))
dp = Dispatcher()

# ===================================================
#                 ASOSIY MENU TUZILISHI
# ===================================================

def main_menu():
    kb = ReplyKeyboardBuilder()
    kb.button(text="🧵 Buyurtma berish")
    kb.button(text="📦 Mahsulotlar")
    kb.button(text="☎️ Aloqa")
    kb.adjust(2)
    return kb.as_markup(resize_keyboard=True)

def back_menu():
    kb = ReplyKeyboardBuilder()
    kb.button(text="🔙 Orqaga")
    return kb.as_markup(resize_keyboard=True)

# ===================================================
#                  BOSHLANG‘ICH KOMANDA
# ===================================================

@dp.message(CommandStart())
async def start_handler(message: types.Message):
    text = (
        "👋 <b>Grand Textile Production</b> botiga xush kelibsiz!\n\n"
        "Bu yerda siz matolar, trikotajlar va tayyor kiyimlar buyurtma qilishingiz mumkin.\n\n"
        "👇 Quyidagi menyudan tanlang:"
    )
    await message.answer(text, reply_markup=main_menu())

# ===================================================
#                  MAHSULOTLAR BO‘LIMI
# ===================================================

@dp.message(F.text == "📦 Mahsulotlar")
async def show_products(message: types.Message):
    text = "🧵 Bizning mahsulotlar:\n\n1️⃣ Paxta mato\n2️⃣ Trikotaj\n3️⃣ Formali kiyimlar\n4️⃣ Bolalar kiyimi"
    kb = InlineKeyboardBuilder()
    kb.button(text="🛒 Buyurtma berish", callback_data="order_start")
    kb.button(text="🏠 Asosiy menu", callback_data="back_main")
    await message.answer_photo(
        photo="https://telegra.ph/file/ba9e0a18e4929e1da1f37.jpg",
        caption=text,
        reply_markup=kb.as_markup()
    )

# ===================================================
#                  ALOQA BO‘LIMI
# ===================================================

@dp.message(F.text == "☎️ Aloqa")
async def contact_info(message: types.Message):
    text = (
        "📞 <b>Aloqa ma’lumotlari:</b>\n"
        "👨‍💼 Menejer: +998 90 123 45 67\n"
        "📍 Manzil: Toshkent, Sergeli tumani, Grand Textile zavodi\n"
        "🌐 Sayt: <a href='https://grandtextile.uz'>grandtextile.uz</a>"
    )
    await message.answer(text, reply_markup=back_menu())

# ===================================================
#                  BUYURTMA BOSHQARISH
# ===================================================

user_data = {}

@dp.message(F.text == "🧵 Buyurtma berish")
async def order_start(message: types.Message):
    user_data[message.from_user.id] = {}
    await message.answer("👤 Ismingizni kiriting:", reply_markup=back_menu())

    @dp.message()
    async def get_name(msg: types.Message):
        if msg.text == "🔙 Orqaga":
            await msg.answer("🏠 Asosiy menyuga qaytdingiz.", reply_markup=main_menu())
            return
        user_data[msg.from_user.id]["name"] = msg.text
        await msg.answer("📞 Telefon raqamingizni kiriting:")
        
        @dp.message()
        async def get_phone(ms):
            if ms.text == "🔙 Orqaga":
                await ms.answer("🏠 Asosiy menyuga qaytdingiz.", reply_markup=main_menu())
                return
            user_data[ms.from_user.id]["phone"] = ms.text
            await ms.answer("📦 Qaysi mahsulotni xohlaysiz?")
            
            @dp.message()
            async def get_product(m):
                user_data[m.from_user.id]["product"] = m.text
                await m.answer("📍 Yetkazib berish manzilini kiriting:")
                
                @dp.message()
                async def get_address(a):
                    user_data[a.from_user.id]["address"] = a.text
                    data = user_data[a.from_user.id]
                    order_text = (
                        f"🧵 <b>Yangi buyurtma!</b>\n\n"
                        f"👤 Ism: {data['name']}\n"
                        f"📞 Raqam: {data['phone']}\n"
                        f"📦 Mahsulot: {data['product']}\n"
                        f"📍 Manzil: {data['address']}\n\n"
                        f"Telegram foydalanuvchi: @{a.from_user.username or 'yo‘q'}"
                    )
                    await bot.send_message(ADMIN_ID, order_text)
                    await a.answer("✅ Buyurtmangiz yuborildi! Rahmat!", reply_markup=main_menu())
                    del user_data[a.from_user.id]

# ===================================================
#                  CALLBACKLAR
# ===================================================

@dp.callback_query(F.data == "back_main")
async def callback_back_main(call: types.CallbackQuery):
    await call.message.answer("🏠 Asosiy menyuga qaytdingiz.", reply_markup=main_menu())
    await call.answer()

@dp.callback_query(F.data == "order_start")
async def callback_order(call: types.CallbackQuery):
    await call.message.answer("🧵 Buyurtma berish boshlandi.\n\n👤 Ismingizni yozing:")
    await call.answer()

# ===================================================
#                  ADMIN FUNKSIYALAR
# ===================================================

@dp.message(F.text == "/admin")
async def admin_panel(message: types.Message):
    if message.from_user.id != ADMIN_ID:
        await message.answer("❌ Sizda admin huquqi yo‘q.")
        return
    kb = InlineKeyboardBuilder()
    kb.button(text="📊 Statistika", callback_data="stats")
    kb.button(text="📨 E’lon yuborish", callback_data="broadcast")
    await message.answer("⚙️ Admin panel:", reply_markup=kb.as_markup())

@dp.callback_query(F.data == "stats")
async def show_stats(call: types.CallbackQuery):
    total = len(user_data)
    await call.message.answer(f"📈 Hozircha {total} ta foydalanuvchi ma’lumoti mavjud.")
    await call.answer()

@dp.callback_query(F.data == "broadcast")
async def send_broadcast(call: types.CallbackQuery):
    await call.message.answer("✉️ E’lon matnini yuboring:")
    await call.answer()

# ===================================================
#                 ASOSIY ISHGA TUSHIRISH
# ===================================================

async def main():
    print("🚀 Grand Textile Production BOT ishga tushdi...")
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())

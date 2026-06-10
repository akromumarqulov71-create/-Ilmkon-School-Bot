import asyncio
import re
from aiogram import Bot, Dispatcher, F, Router
from aiogram.types import Message, CallbackQuery
from aiogram.filters import Command
from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.enums import ParseMode
from aiogram.client.default import DefaultBotProperties

Api_token = "8913215666:AAHwZkbU-7XbyNu4Hdt4JycVqT9SJxyywlk"
bot = Bot(
    token=Api_token,
    default=DefaultBotProperties(parse_mode=ParseMode.HTML)
)
dp = Dispatcher()
inline_router = Router()
GURUH_ID = -1003927998237

ISM_REGEX = r"^[A-Za-z'‘ʼa-o'o‘g‘G‘O‘ñÑa-zA-Zа-яА-ЯёЁ\s]{3,50}$"
YOSH_REGEX = r"^(5|6|7|8|9|1[0-8])$" 

SINF_REGEX = r"^([1-9]|1[0-1])(-([1-9]|1[0-1]))?(-sinf)?$"

SANA_REGEX = r"^\d{2}\.\d{2}\.\d{4}$" 
TEL_REGEX = r"^\+998\d{9}$" 

class Registration(StatesGroup):
    name = State()
    age = State()
    grade = State()
    address = State()
    birth_date = State() 
    phone = State()

@inline_router.message(Command("start"))
async def start_handler(message: Message):
    await message.answer("Assalomualeykum! Ilmkon School xususiy maktabining botiga xush kelibsiz", reply_markup=start_btn)  

start_btn = InlineKeyboardMarkup(
    inline_keyboard=[
            [
                InlineKeyboardButton(text="🏫 Maktab haqida", callback_data="maktabhaqida", style="primary"),
                InlineKeyboardButton(text="📚 Yo'nalishlar", callback_data="fanlar", style="primary")
            ],
            [
                InlineKeyboardButton(text="👨‍🏫 Ustozlar", callback_data="ustozlar", style="success"),
                InlineKeyboardButton(text="🏆 Yutuqlar", callback_data="yutuqlar", style="success")
            ],
            [
                InlineKeyboardButton(text="📝 Qabulga yozilish", callback_data="yozilish", style="primary")
            ]
    ]
)

@inline_router.callback_query(F.data == "yozilish")
async def qabulga_yozilish_handler(call: CallbackQuery, state: FSMContext):
    await call.answer()
    await state.set_state(Registration.name)
    
    text = "📝 <b>Agarda bizning maktabimiz sizga maqul kelgan bo'lsa ro'yxatdan o'tishingiz mumkin!</b>\n\n1️⃣ O'quvchining ism va familiyasini yozing:"
    
    try:
        if call.message:
            await call.message.answer(text)
        else:
            await bot.send_message(call.from_user.id, text)
    except Exception:
        await bot.send_message(call.from_user.id, text)
        
@inline_router.message(Registration.name)
async def process_name(message: Message, state: FSMContext):
    text = message.text or ""
    if not re.match(ISM_REGEX, text):
        await message.answer("❌ <b>Ism va familiya noto'g'ri kiritildi!</b>\nFaqat harflardan foydalaning va kamida 3 ta harf bo'lsin.")
        return
        
    await state.update_data(name=text)
    await state.set_state(Registration.age)
    await message.answer("2️⃣ Yoshini kiriting (Faqat raqamda, masalan: 12):")

@inline_router.message(Registration.age)
async def process_age(message: Message, state: FSMContext):
    text = message.text or ""
    if not re.match(YOSH_REGEX, text):
        await message.answer("❌ <b>Yosh noto'g'ri kiritildi!</b>\nMaktab yoshidagi raqam kiriting (5-18 oralig'ida).")
        return

    await state.update_data(age=text)
    await state.set_state(Registration.grade)
    await message.answer("3️⃣ Qaysi sinfga o'qimoqchi? (masalan: 5 yoki 5-sinf):")

@inline_router.message(Registration.grade)
async def process_grade(message: Message, state: FSMContext):
    text = message.text or ""
    # Bo'sh joylarni tozalaymiz
    clean_text = text.replace(" ", "").lower()
    
    if not re.match(SINF_REGEX, clean_text):
        await message.answer("❌ <b>Sinf noto'g'ri kiritildi!</b>\nMasalan: 5-sinf yoki shunchaki 5 deb yozing (1 dan 11 gacha).")
        return

    await state.update_data(grade=text)
    await state.set_state(Registration.address)
    await message.answer("4️⃣ Yashash manzilini to'liq yozing:")

@inline_router.message(Registration.address)
async def process_address(message: Message, state: FSMContext):
    text = message.text or ""
    if len(text) < 5:
        await message.answer("❌ <b>Manzil juda qisqa!</b>\nIltimos, yashash manzilingizni to'liqroq yozing.")
        return

    await state.update_data(address=text)
    await state.set_state(Registration.birth_date)
    await message.answer("5️⃣ O'quvchining tug'ilgan sanasini kiriting:\nFormat: DD.MM.YYYY (masalan: 25.10.2012)")

@inline_router.message(Registration.birth_date)
async def process_birth_date(message: Message, state: FSMContext):
    text = message.text or ""
    if not re.match(SANA_REGEX, text):
        await message.answer("❌ <b>Sana formati noto'g'ri!</b>\nIltimos, kun.oy.yil formatida yozing. Masalan: 15.08.2013")
        return

    await state.update_data(birth_date=text)
    await state.set_state(Registration.phone)
    await message.answer("6️⃣ Telefon raqamingizni kiriting yoki yuboring:\nFormat: +998901234567")

@inline_router.message(Registration.phone)
async def process_phone(message: Message, state: FSMContext):
    text = message.text or ""
    clean_phone = text.replace(" ", "").replace("-", "")
    
    if not re.match(TEL_REGEX, clean_phone):
        await message.answer("❌ <b>Telefon raqami formati noto'g'ri!</b>\nIltimos, raqamni to'liq +998901234567 formatida yozing.")
        return

    data = await state.get_data()
    user = message.from_user
    user_id = user.id if user else "Noma'lum"
    username = f"@{user.username}" if user and user.username else "yo‘q"
    
    text_for_group = f"""
🚀 <b>Ilmkon school xususiy maktabiga yangi ariza tushdi!</b>
----------------------------------
👤 <b>O'quvchi:</b> {data.get('name')}
🎂 <b>Yoshi:</b> {data.get('age')} yosh
📚 <b>Sinf:</b> {data.get('grade')}
📍 <b>Manzil:</b> {data.get('address')}
📅 <b>Tug'ilgan sana:</b> {data.get('birth_date')}
📞 <b>Telefon:</b> {clean_phone}
----------------------------------
🆔 <b>Telegram ID:</b> {user_id}
🔗 <b>Username:</b> {username}
"""
    try:
        await bot.send_message(chat_id=GURUH_ID, text=text_for_group.strip())
        await message.answer(
            "✅ <b>Arizangiz qabul qilindi!</b>\n\nTez orada administrator siz bilan bog'lanadi.",
            reply_markup=start_btn
        )
    except Exception:
        await message.answer("❌ Xatolik yuz berdi. Keyinroq urinib ko'ring.")
    await state.clear()
@inline_router.callback_query(F.data == "maktabhaqida")
async def maktab_handler(call: CallbackQuery):
    await call.answer()
    data = """
    Bu maktabimizning ijtimoiy ma'lumotlari:
    
    📍 Manzil: Denov tumani, Vodiy mahallasi, Oltin Vodiy ko'chasi (7-uy).
    📞 Telefon: +998 95 975 88 88
    🌐 Instagram: @ilmkonschool
    Facebook: Ilmkon School
    
    1–8-sinflarga qabul ochiq.
    🇬🇧 Chuqurlashtirilgan Ingliz tili (IELTS tayyorgarligi)
    Matematika, Arab tili, IT va dasturlash, Robototexnika, shaxmat, sport va boshqalar.
    """
    
    maktab_inline = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="⭐ Maqsadimiz", callback_data="maqsad", style="primary")],
            [InlineKeyboardButton(text="📊 Statistika", callback_data="statistika", style="success")],
            [InlineKeyboardButton(text="🔙 Orqaga", callback_data="maktabdan_ortga", style="danger")]
        ]
    )
    if call.message:
        await call.message.answer(data, reply_markup=maktab_inline)

@inline_router.callback_query(F.data == "maqsad")
async def maqsad_handler(call: CallbackQuery):
    await call.answer()
    maqsad_ortga = InlineKeyboardMarkup(
        inline_keyboard=[[InlineKeyboardButton(text="🔙 Orqaga", callback_data="maqsaddan_ortga", style="danger")]]
    )
    if call.message:
        maqsad = "🎯 Maqsadimiz:\n\nO'quvchilarga zamonaviy texnologiyalar va ilg'or metodikalar yordamida chuqurlashtirilgan bilim berish hamda ularni kelajakda jamiyatga foydasi tegadigan yetuk mutaxassis qilib tarbiyalash."
        await call.message.answer(maqsad, reply_markup=maqsad_ortga)

@inline_router.callback_query(F.data == "statistika")
async def statistika_handler(call: CallbackQuery):
    await call.answer()
    stat_ortga = InlineKeyboardMarkup(
        inline_keyboard=[[InlineKeyboardButton(text="🔙 Orqaga", callback_data="statistikadan_ortga", style="danger")]]
    )
    if call.message:
        statistika = "📊 Statistika:\n\nMaktabimiz o'quvchilarining oliygohlarga kirish ko'rsatkichi 95% ni tashkil etadi. 60 dan ortiq oliy va birinchi toifali ustozlar faoliyat yuritadi."
        await call.message.answer(statistika, reply_markup=stat_ortga)

@inline_router.callback_query(F.data == "fanlar")
async def fanlar_handler(call: CallbackQuery):
    await call.answer()
    fanlar_text = """
    📚 Maktabimizdagi asosiy ta'lim yo'nalishlari:
    1. Aniq fanlar:
    - Matematika (chuqurlashtirilgan mantiqiy darslar)
    - va boshqalar
    
    2. Tillarni o'rganish:
    - Chuqurlashtirilgan Ingliz tili (IELTS dasturi)
    - Arab tili to'garaklari
    
    3. Zamonaviy texnologiyalar:
    - IT va dasturlash asoslari
    - Robototexnika va LEGO muhandisligi
    """
    fanlar_ortga = InlineKeyboardMarkup(
        inline_keyboard=[[InlineKeyboardButton(text="🔙 Orqaga", callback_data="fanlardan_ortga", style="danger")]]
    )
    if call.message:
        await call.message.answer(fanlar_text, reply_markup=fanlar_ortga)

@inline_router.callback_query(F.data == "malumot")
async def malumot_cmd(call: CallbackQuery):
    await call.answer()
    if call.message:
        await call.message.answer("Tez kunda ishga tushadi",reply_markup=ortga_btn)

ortga_btn = InlineKeyboardMarkup(
    inline_keyboard=[
        [InlineKeyboardButton(text="🔙 Asosiy menyuga qaytish", callback_data="ortga", style="danger")],
    ]
)

@inline_router.callback_query(F.data == "ortga")
async def ortga_handler(call:CallbackQuery):
    await call.answer()
    if call.message:
        await call.message.answer("Siz ortga qaytdingiz", reply_markup=start_btn)

@inline_router.callback_query(F.data == "yutuqlar")
async def yutuq_hanler(call: CallbackQuery):
    await call.answer()
    yutuq_inline = InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text="Afzalliklar", callback_data="afzallik", style="success"),
                InlineKeyboardButton(text="Kamchiliklar", callback_data="kamchilik", style="primary")
            ],
            [
                InlineKeyboardButton(text="🔙 Orqaga", callback_data="yutuqlardan_ortga", style="danger")
            ]
        ]
    )
    if call.message:
        await call.message.answer("Hozirda maktabimizda tajribali ustozlar tomonidan tayyorlangan shogirdlar tomonidan ko'plab sovrinlar yutib olingan hamda ulartanstrali tarzda kutib olinadi va maktab rahbariyati tomonidan doimiy rag'batlantiriladi.", reply_markup=yutuq_inline)

@inline_router.callback_query(F.data == "afzallik")
async def afzallik_handler(call: CallbackQuery):
    await call.answer()
    afzallik_ortga = InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text="🔙 Orqaga", callback_data="yutuqlar", style="danger")]])
    if call.message:
        await call.message.answer("Bizning asosiy afzalligimiz zamonaviy ta'lim metodikasi va individual yondashuvdir.", reply_markup=afzallik_ortga)

@inline_router.callback_query(F.data == "kamchilik")
async def kamchilik_handler(call: CallbackQuery):
    await call.answer()
    kamchilik_ortga = InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text="🔙 Orqaga", callback_data="yutuqlar", style="danger")]])
    if call.message:
        await call.message.answer("Kamchiligimiz - maktabimizga qabul qilish uchun joylar soni doimo cheklangan bo'ladi.", reply_markup=kamchilik_ortga)

ustozlar_ruyxati_tugmasi = InlineKeyboardMarkup(
    inline_keyboard=[
        [InlineKeyboardButton(text="Xidirov Usmonali", callback_data="ustoz_1", style="primary"), InlineKeyboardButton(text="Po'latova Feruza", callback_data="ustoz_2", style="success")],
        [InlineKeyboardButton(text="Hazratov Avazbek", callback_data="ustoz_3", style="primary"), InlineKeyboardButton(text="Sattorova Lobar", callback_data="ustoz_4", style="success")],
        [InlineKeyboardButton(text="Raimov Sodiq", callback_data="ustoz_5", style="primary"), InlineKeyboardButton(text="Baysarieva Barno", callback_data="ustoz_6", style="success")],
        [InlineKeyboardButton(text="Ikromov Abdulla", callback_data="ustoz_7", style="primary"), InlineKeyboardButton(text="Saidova Kamola", callback_data="ustoz_8", style="success")],
        [InlineKeyboardButton(text="Rashidov Asliddin", callback_data="ustoz_9", style="primary"), InlineKeyboardButton(text="Abloqulov Abdug'ani", callback_data="ustoz_10", style="success")],
        [InlineKeyboardButton(text="🔙 Ortga", callback_data="ustozlardan_ortga", style="danger")]
    ]
)

@inline_router.callback_query(F.data == "ustozlar")
async def ustozlar_cmd(call: CallbackQuery):
    await call.answer()
    ustozlarhaqida_text = """
    👨‍🏫 Maktabimizning malakali ustozlari bilan tanishing!
    Bizning jamoamizda o‘z fanining haqiqiy ustalari, zamonaviy metodikaga ega va o‘quvchilarga individual yondasha oladigan tajribali pedagoglar faoliyat olib borishadi. 
    Hozirda maktabimizda 60 dan ortiq oliy va birinchi toifali ustozlar dars beradi.
    
    Quyida ulardan 10 nafari bilan tanishishingiz mumkin:
    """
    if call.message:
        await call.message.answer(ustozlarhaqida_text, reply_markup=ustozlar_ruyxati_tugmasi)

@inline_router.callback_query(F.data == "ustoz_1")
async def ustoz_1_handler(call: CallbackQuery):
    await call.answer()
    if call.message:
        data = """👨‍🏫 Xidirov Usmonali\n\n📚 Fani: Matematika\n⏳ Tajribasi: 25-yil\n🏆 Yutuqlari: S.A.T sertifikati sohibi, Xalq ta'limi a'lochisi\n📞 Telefon raqami: +998"""
        await call.message.answer(data, reply_markup=uqituvchilar_ortga)

@inline_router.callback_query(F.data == "ustoz_2")
async def ustoz_2_handler(call: CallbackQuery):
    await call.answer()
    if call.message:
        data = """👩‍🏫 Po'latova Feruza\n\n📚 Fani: English\n⏳ Tajribasi: 5-yil\n🏆 Yutuqlari: IELTS, Multilevel hamda CEFR sertifikatlari sohibi\n📞 Telefon raqami: +998"""
        await call.message.answer(data, reply_markup=uqituvchilar_ortga)

@inline_router.callback_query(F.data == "ustoz_3")
async def ustoz_3_handler(call: CallbackQuery):
    await call.answer()
    if call.message:
        data = """👨‍🏫 Hazratov Avazbek\n\n📚 Fani: IT va Dasturlash\n⏳ Tajribasi: Oliy\n🏆 Yutuqlari: Ko'plab startap loyihalar muallifi\n📞 Telefon raqami: +998"""
        await call.message.answer(data, reply_markup=uqituvchilar_ortga)

@inline_router.callback_query(F.data == "ustoz_4")
async def ustoz_4_handler(call: CallbackQuery):
    await call.answer()
    data = """👩‍🏫 Sattorova Lobar\n\n📚 Fani: Kimyo\n⏳ Tajribasi: 10-yil\n🏆 Yutuqlari: Toifa ustozi\n📞 Telefon raqami: +998"""
    if call.message:
        await call.message.answer(data, reply_markup=uqituvchilar_ortga)

@inline_router.callback_query(F.data == "ustoz_5")
async def ustoz_5_handler(call: CallbackQuery):
    await call.answer()
    if call.message:
        data = """👨‍🏫 Raimov Sodiq\n\n📚 Fani: Informatika\n⏳ Tajribasi: -yil\n🏆 Yutuqlari:\n📞 Telefon raqami: +998"""
        await call.message.answer(data, reply_markup=uqituvchilar_ortga)   

@inline_router.callback_query(F.data == "ustoz_6")
async def ustoz_6_handler(call: CallbackQuery):
    await call.answer()
    if call.message:
        data = """👩‍🏫 Baysarieva Barno\n\n📚 Fani: Onatili\n⏳ Tajribasi: -yil\n🏆 Yutuqlari: \n📞 Telefon raqami: +998"""
        await call.message.answer(data, reply_markup=uqituvchilar_ortga) 

@inline_router.callback_query(F.data == "ustoz_7")
async def ustoz_7_handler(call: CallbackQuery):
    await call.answer()
    if call.message:
        data = """👨‍🏫 Ikromov Abdulla\n\n📚 Fani: Jismoniy tarbiya\n⏳ Tajribasi: -yil\n🏆 Yutuqlari: \n📞 Telefon raqami: +998"""
        await call.message.answer(data, reply_markup=uqituvchilar_ortga) 

@inline_router.callback_query(F.data == "ustoz_8")
async def ustoz_8_handler(call: CallbackQuery):
    await call.answer()
    data = """👩‍🏫 Saidova Kamola\n\n📚 Fani:IELTS\n⏳ Tajribasi: -yil\n🏆 Yutuqlari: \n📞 Telefon raqami: +998"""
    if call.message:
        await call.message.answer(data, reply_markup=uqituvchilar_ortga)

@inline_router.callback_query(F.data == "ustoz_9")
async def ustoz_9_handler(call: CallbackQuery):
    await call.answer()
    if call.message:
        data = """👨‍🏫 Rashidov Asliddin\n\n📚 Fani: Matematika\n⏳ Tajribasi: 5-yil\n🏆 Yutuqlari: Oliy respublika sovrindori\n📞 Telefon raqami: +998"""
        await call.message.answer(data, reply_markup=uqituvchilar_ortga)

@inline_router.callback_query(F.data == "ustoz_10")
async def ustoz_10_handler(call: CallbackQuery):
    await call.answer()
    if call.message:
        data = """👨‍🏫 Abloqulov Abdug'ani\n\n📚 Fani: Arab tili\n⏳ Tajribasi: -yil\n🏆 Yutuqlari: \n📞 Telefon raqami: +998"""
        await call.message.answer(data, reply_markup=uqituvchilar_ortga)

uqituvchilar_ortga = InlineKeyboardMarkup(inline_keyboard=[
    [InlineKeyboardButton(text="🔙 Ustozlar ro'yxatiga", callback_data="uqituvchiortga",style="danger")],
    [InlineKeyboardButton(text="🏠 Asosiy bo'limga qaytish", callback_data="asosiy_menyuga", style="danger")]
])

@inline_router.callback_query(F.data == "uqituvchiortga")
async def uqituvchiortga_handlers(call: CallbackQuery):
    await call.answer()
    if call.message:
        await call.message.answer("Ustozlarimiz ro'yxati:", reply_markup=ustozlar_ruyxati_tugmasi)

@inline_router.callback_query(F.data.in_({"maktabdan_ortga", "maqsaddan_ortga", "statistikadan_ortga", "fanlardan_ortga","qabuldan_ortga", "yutuqlardan_ortga", "ustozlardan_ortga", "asosiy_menyuga", "ortga"}))
async def back_to_main(call: CallbackQuery):
    await call.answer()
    if call.message:
        await call.message.answer("Siz asosiy bo'limga qaytdingiz", reply_markup=start_btn)

async def main():
    print("Bot ishga tushdi...")
    dp.include_router(inline_router)
    await bot.delete_webhook(drop_pending_updates=True)
    await dp.start_polling(bot)
    
if __name__ == "__main__":
    asyncio.run(main())

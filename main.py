"""Fortnite Case Bot — главный файл (со всеми правками)"""
import asyncio
import os 
from flask import Flask
from threading import Thread
import random
import logging
from aiogram import Bot, Dispatcher, F
from aiogram.filters import CommandStart, Command
from aiogram.types import Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.utils.keyboard import InlineKeyboardBuilder
from aiogram.fsm.storage.memory import MemoryStorage

from data import (
    CASES, ITEMS_BY_TYPE, RARITIES, UPGRADE_MULTIPLIERS,
    open_case_drop, format_item, format_vbucks, random_item_for_animation
)
import db

logging.basicConfig(level=logging.INFO)
BOT_TOKEN = os.environ["BOT_TOKEN"]
bot = Bot(BOT_TOKEN)
dp = Dispatcher(storage=MemoryStorage())

# ============ КЛАВИАТУРЫ ============
def main_menu_kb():
    kb = InlineKeyboardBuilder()
    kb.button(text="🎁 Кейсы",       callback_data="menu_cases")
    kb.button(text="📦 Инвентарь",   callback_data="menu_inventory")
    kb.button(text="👤 Профиль",     callback_data="menu_profile")
    kb.button(text="🏆 Топ игроков", callback_data="menu_top")
    kb.adjust(2, 2)
    return kb.as_markup()

def cases_kb():
    kb = InlineKeyboardBuilder()
    for case_id, case in CASES.items():
        kb.button(text=f"{case['name']} — {case['price']}💰", callback_data=f"case_info:{case_id}")
    kb.button(text="⬅️ Назад", callback_data="menu_main")
    kb.adjust(1)
    return kb.as_markup()

def case_info_kb(case_id):
    kb = InlineKeyboardBuilder()
    kb.button(text="🎲 Открыть кейс", callback_data=f"case_open:{case_id}")
    kb.button(text="⬅️ К кейсам",     callback_data="menu_cases")
    kb.adjust(1)
    return kb.as_markup()

def inventory_kb(items):
    kb = InlineKeyboardBuilder()
    for item in items[:15]:
        rar = RARITIES[item["rarity"]]
        emoji = ITEMS_BY_TYPE[item["item_type"]]["emoji"]
        text = f"{rar['emoji']}{emoji} {item['item_name']} — {item['price']}💰"
        kb.button(text=text, callback_data=f"item_view:{item['id']}")
    kb.button(text="💵 Продать всё", callback_data="sell_all")
    kb.button(text="⬅️ Назад", callback_data="menu_main")
    kb.adjust(1)
    return kb.as_markup()

def item_view_kb(item_id):
    kb = InlineKeyboardBuilder()
    kb.button(text="🚀 Апгрейд",   callback_data=f"upgrade_choose:{item_id}")
    kb.button(text="💵 Продать",   callback_data=f"item_sell:{item_id}")
    kb.button(text="⬅️ Инвентарь", callback_data="menu_inventory")
    kb.adjust(2, 1)
    return kb.as_markup()

def upgrade_choose_kb(item_id):
    kb = InlineKeyboardBuilder()
    for mult, data in UPGRADE_MULTIPLIERS.items():
        chance = int(data["chance"] * 100)
        kb.button(text=f"{mult} — шанс {chance}%", callback_data=f"upgrade_start:{item_id}:{mult}")
    kb.button(text="⬅️ Назад", callback_data=f"item_view:{item_id}")
    kb.adjust(1)
    return kb.as_markup()

# ============ /start ============
@dp.message(CommandStart())
async def cmd_start(m: Message):
    user = await db.get_user(m.from_user.id, m.from_user.username)
    free_line = f"\n🎁 Бесплатных кейсов: <b>{user['free_cases']}</b> — трать первыми!\n" if user["free_cases"] > 0 else ""
    text = (
        f"🎮 <b>Привет, {m.from_user.first_name}!</b>\n\n"
        f"Это Fortnite Case Bot — открывай кейсы, собирай скины, "
        f"кирки, танцы и эмоции, апгрейди предметы и становись топом!\n"
        f"{free_line}\n"
        f"💰 Баланс: <b>{user['balance']} V-Bucks</b>\n\n"
        f"Выбирай действие 👇"
    )
    await m.answer(text, reply_markup=main_menu_kb(), parse_mode="HTML")

# ============ ГЛАВНОЕ МЕНЮ ============
@dp.callback_query(F.data == "menu_main")
async def menu_main(c: CallbackQuery):
    user = await db.get_user(c.from_user.id, c.from_user.username)
    text = (
        f"🏠 <b>Главное меню</b>\n\n"
        f"💰 Баланс: <b>{user['balance']} V-Bucks</b>\n\n"
        f"Выбирай действие 👇"
    )
    await c.message.edit_text(text, reply_markup=main_menu_kb(), parse_mode="HTML")
    await c.answer()

# ============ КЕЙСЫ ============
@dp.callback_query(F.data == "menu_cases")
async def menu_cases(c: CallbackQuery):
    user = await db.get_user(c.from_user.id, c.from_user.username)
    text = (
        f"🎁 <b>Кейсы</b>\n\n"
        f"💰 Баланс: <b>{user['balance']} V-Bucks</b>\n\n"
        f"Выбирай кейс:"
    )
    await c.message.edit_text(text, reply_markup=cases_kb(), parse_mode="HTML")
    await c.answer()

@dp.callback_query(F.data.startswith("case_info:"))
async def case_info(c: CallbackQuery):
    case_id = c.data.split(":")[1]
    case = CASES[case_id]
    user = await db.get_user(c.from_user.id, c.from_user.username)

    drops_lines = []
    for d in case["drops"]:
        if d["type"] == "vbucks":
            drops_lines.append(f"  💰 {d['amount']} V-Bucks")
        else:
            rar = RARITIES[d["item"]["rarity"]]
            em = ITEMS_BY_TYPE[d["item_type"]]["emoji"]
            drops_lines.append(f"  {rar['emoji']}{em} {d['item']['name']}")

    text = (
        f"{case['name']}\n"
        f"━━━━━━━━━━━━━━━━━━\n"
        f"📝 {case['description']}\n\n"
        f"💵 Цена: <b>{case['price']} V-Bucks</b>\n"
        f"💰 У тебя: <b>{user['balance']} V-Bucks</b>\n"
        f"🎁 Бесплатных кейсов: <b>{user['free_cases']}</b>\n\n"
        f"📦 <b>Что может выпасть:</b>\n" + "\n".join(drops_lines)
    )
    await c.message.edit_text(text, reply_markup=case_info_kb(case_id), parse_mode="HTML")
    await c.answer()

@dp.callback_query(F.data.startswith("case_open:"))
async def case_open(c: CallbackQuery):
    case_id = c.data.split(":")[1]
    case = CASES[case_id]
    user = await db.get_user(c.from_user.id, c.from_user.username)

    used_free = False
    if user["free_cases"] > 0:
        used_free = await db.use_free_case(c.from_user.id)
    
    if not used_free:
        if user["balance"] < case["price"]:
            await c.answer(f"❌ Не хватает V-Bucks! Нужно {case['price']}", show_alert=True)
            return
        await db.update_balance(c.from_user.id, -case["price"])
    
    await c.answer("🎁 Бесплатный кейс!" if used_free else "🎁 Открываем!")
    await db.add_case_stat(c.from_user.id)

    msg = await c.message.edit_text(
        f"🎁 Открываем <b>{case['name']}</b>...\n\n🎰 ⚪ 🔵 🟣 🟡 🔴",
        parse_mode="HTML"
    )

    for i in range(6):
        item, itype = random_item_for_animation()
        rar = RARITIES[item["rarity"]]
        em = ITEMS_BY_TYPE[itype]["emoji"]
        try:
            await msg.edit_text(
                f"🎁 Открываем <b>{case['name']}</b>...\n\n"
                f"🎰 {rar['emoji']}{em} <i>{item['name']}</i>",
                parse_mode="HTML"
            )
        except Exception:
            pass
        await asyncio.sleep(0.5)

    drop = open_case_drop(case_id)

    if drop["type"] == "vbucks":
        amount = drop["amount"]
        await db.update_balance(c.from_user.id, amount)
        user = await db.get_user(c.from_user.id, c.from_user.username)
        result_text = (
            f"🎉 <b>Тебе выпало:</b>\n\n"
            f"💰 <b>{amount} V-Bucks</b>\n\n"
            f"💼 Новый баланс: <b>{user['balance']} V-Bucks</b>"
        )
    else:
        item = drop["item"]
        itype = drop["item_type"]
        await db.add_to_inventory(c.from_user.id, item, itype)
        rar = RARITIES[item["rarity"]]
        em = ITEMS_BY_TYPE[itype]["emoji"]
        label = ITEMS_BY_TYPE[itype]["label"]
        result_text = (
            f"🎉 <b>Тебе выпало:</b>\n\n"
            f"{rar['emoji']} {em} <b>{item['name']}</b>\n"
            f"Тип: {label}\n"
            f"Редкость: {rar['name']}\n"
            f"💵 Цена: <b>{item['price']} V-Bucks</b>\n\n"
            f"📦 Добавлено в инвентарь!"
        )

    kb = InlineKeyboardBuilder()
    kb.button(text="🎁 Ещё кейс",   callback_data=f"case_info:{case_id}")
    kb.button(text="📦 Инвентарь",  callback_data="menu_inventory")
    kb.button(text="🏠 Меню",       callback_data="menu_main")
    kb.adjust(1)

    try:
        await msg.edit_text(result_text, reply_markup=kb.as_markup(), parse_mode="HTML")
    except Exception:
        await c.message.answer(result_text, reply_markup=kb.as_markup(), parse_mode="HTML")

# ============ ИНВЕНТАРЬ ============
@dp.callback_query(F.data == "menu_inventory")
async def menu_inventory(c: CallbackQuery):
    items = await db.get_inventory(c.from_user.id)
    if not items:
        kb = InlineKeyboardBuilder()
        kb.button(text="⬅️ Назад", callback_data="menu_main")
        await c.message.edit_text(
            "📦 <b>Инвентарь пуст</b>\n\nОткрой кейс, чтобы получить первый предмет!",
            reply_markup=kb.as_markup(), parse_mode="HTML"
        )
        await c.answer()
        return

    total_value = sum(it["price"] for it in items)
    text = (
        f"📦 <b>Инвентарь</b> ({len(items)} предметов)\n"
        f"💵 Общая стоимость: <b>{total_value} V-Bucks</b>\n\n"
        f"Нажми на предмет, чтобы открыть:"
    )
    await c.message.edit_text(text, reply_markup=inventory_kb(items), parse_mode="HTML")
    await c.answer()

@dp.callback_query(F.data.startswith("item_view:"))
async def item_view(c: CallbackQuery):
    item_id = int(c.data.split(":")[1])
    item = await db.get_inventory_item(item_id, c.from_user.id)
    if not item:
        await c.answer("❌ Предмет не найден", show_alert=True)
        return

    rar = RARITIES[item["rarity"]]
    em = ITEMS_BY_TYPE[item["item_type"]]["emoji"]
    label = ITEMS_BY_TYPE[item["item_type"]]["label"]
    text = (
        f"{rar['emoji']} {em} <b>{item['item_name']}</b>\n\n"
        f"Тип: {label}\n"
        f"Редкость: {rar['name']}\n"
        f"💵 Стоимость: <b>{item['price']} V-Bucks</b>\n\n"
        f"Что делаем?"
    )
    await c.message.edit_text(text, reply_markup=item_view_kb(item_id), parse_mode="HTML")
    await c.answer()

@dp.callback_query(F.data.startswith("item_sell:"))
async def item_sell(c: CallbackQuery):
    item_id = int(c.data.split(":")[1])
    item = await db.get_inventory_item(item_id, c.from_user.id)
    if not item:
        await c.answer("❌ Предмет не найден", show_alert=True)
        return

    await db.remove_inventory_item(item_id, c.from_user.id)
    await db.update_balance(c.from_user.id, item["price"])
    user = await db.get_user(c.from_user.id, c.from_user.username)
    await c.answer(f"✅ Продан за {item['price']} V-Bucks!", show_alert=True)

    items = await db.get_inventory(c.from_user.id)
    if not items:
        kb = InlineKeyboardBuilder()
        kb.button(text="⬅️ Назад", callback_data="menu_main")
        await c.message.edit_text(
            f"✅ Предмет продан за <b>{item['price']} V-Bucks</b>\n\n"
            f"💰 Баланс: <b>{user['balance']}</b>\n\n"
            f"📦 Инвентарь пуст",
            reply_markup=kb.as_markup(), parse_mode="HTML"
        )
    else:
        total = sum(it["price"] for it in items)
        await c.message.edit_text(
            f"✅ Продан за <b>{item['price']} V-Bucks</b>\n"
            f"💰 Баланс: <b>{user['balance']}</b>\n\n"
            f"📦 Инвентарь ({len(items)}):\nОбщая стоимость: {total}",
            reply_markup=inventory_kb(items), parse_mode="HTML"
        )

@dp.callback_query(F.data == "sell_all")
async def sell_all(c: CallbackQuery):
    count, total = await db.sell_all_items(c.from_user.id)
    if count == 0:
        await c.answer("📦 Нечего продавать!", show_alert=True)
        return
    user = await db.get_user(c.from_user.id, c.from_user.username)
    await c.answer(f"✅ Продано {count} предметов за {total}💰", show_alert=True)
    kb = InlineKeyboardBuilder()
    kb.button(text="🏠 Меню", callback_data="menu_main")
    await c.message.edit_text(
        f"💵 <b>Всё продано!</b>\n\n"
        f"📦 Предметов продано: <b>{count}</b>\n"
        f"💰 Выручка: <b>{total} V-Bucks</b>\n\n"
        f"💼 Новый баланс: <b>{user['balance']} V-Bucks</b>",
        reply_markup=kb.as_markup(), parse_mode="HTML"
    )

# ============ АПГРЕЙД ============
@dp.callback_query(F.data.startswith("upgrade_choose:"))
async def upgrade_choose(c: CallbackQuery):
    item_id = int(c.data.split(":")[1])
    item = await db.get_inventory_item(item_id, c.from_user.id)
    if not item:
        await c.answer("❌ Предмет не найден", show_alert=True)
        return

    rar = RARITIES[item["rarity"]]
    em = ITEMS_BY_TYPE[item["item_type"]]["emoji"]
    text = (
        f"🚀 <b>Апгрейд предмета</b>\n\n"
        f"{rar['emoji']} {em} <b>{item['item_name']}</b>\n"
        f"💵 Текущая цена: <b>{item['price']} V-Bucks</b>\n\n"
        f"⚠️ <b>Внимание:</b> если ракета взорвётся — предмет сгорит!\n\n"
        f"Выбери множитель:"
    )
    await c.message.edit_text(text, reply_markup=upgrade_choose_kb(item_id), parse_mode="HTML")
    await c.answer()

@dp.callback_query(F.data.startswith("upgrade_start:"))
async def upgrade_start(c: CallbackQuery):
    _, item_id_str, mult = c.data.split(":")
    item_id = int(item_id_str)
    item = await db.get_inventory_item(item_id, c.from_user.id)
    if not item:
        await c.answer("❌ Предмет не найден", show_alert=True)
        return

    await c.answer()
    mult_data = UPGRADE_MULTIPLIERS[mult]
    chance = mult_data["chance"]
    mult_value = mult_data["mult"]
    new_price = item["price"] * mult_value

    rar = RARITIES[item["rarity"]]
    em = ITEMS_BY_TYPE[item["item_type"]]["emoji"]

    msg = await c.message.edit_text(
        f"🚀 <b>Запуск ракеты...</b>\n\n"
        f"{rar['emoji']} {em} {item['item_name']}\n"
        f"Множитель: <b>{mult}</b>\n\n"
        f"⬜⬜⬜⬜⬜⬜⬜⬜⬜⬜",
        parse_mode="HTML"
    )

    success = random.random() < chance
    if success:
        stop_at = 10
    else:
        stop_at = random.randint(1, 9)

    for i in range(1, stop_at + 1):
        bar = "🟩" * i + "⬜" * (10 - i)
        try:
            await msg.edit_text(
                f"🚀 <b>Запуск ракеты...</b>\n\n"
                f"{rar['emoji']} {em} {item['item_name']}\n"
                f"Множитель: <b>{mult}</b>\n\n"
                f"{bar} {int(i*10)}%",
                parse_mode="HTML"
            )
        except Exception:
            pass
        await asyncio.sleep(0.35)

    if success:
        await db.update_inventory_item_price(item_id, new_price)
        await db.add_upgrade_stat(c.from_user.id, won=True)
        result = (
            f"✅ <b>РАКЕТА ВЗЛЕТЕЛА!</b>\n\n"
            f"{rar['emoji']} {em} <b>{item['item_name']}</b>\n\n"
            f"💵 Было: {item['price']} V-Bucks\n"
            f"🚀 Множитель: <b>{mult}</b>\n"
            f"💰 Стало: <b>{new_price} V-Bucks</b>"
        )
    else:
        await db.remove_inventory_item(item_id, c.from_user.id)
        await db.add_upgrade_stat(c.from_user.id, won=False)
        result = (
            f"💥 <b>РАКЕТА ВЗОРВАЛАСЬ!</b>\n\n"
            f"{rar['emoji']} {em} <b>{item['item_name']}</b> уничтожен\n\n"
            f"❌ Ты потерял предмет стоимостью {item['price']} V-Bucks"
        )

    kb = InlineKeyboardBuilder()
    kb.button(text="📦 Инвентарь", callback_data="menu_inventory")
    kb.button(text="🏠 Меню",       callback_data="menu_main")
    kb.adjust(1)

    try:
        await msg.edit_text(result, reply_markup=kb.as_markup(), parse_mode="HTML")
    except Exception:
        await c.message.answer(result, reply_markup=kb.as_markup(), parse_mode="HTML")

# ============ ПРОФИЛЬ ============
@dp.callback_query(F.data == "menu_profile")
async def menu_profile(c: CallbackQuery):
    user = await db.get_user(c.from_user.id, c.from_user.username)
    items = await db.get_inventory(c.from_user.id)
    inv_value = sum(it["price"] for it in items)
    kb = InlineKeyboardBuilder()
    kb.button(text="⬅️ Назад", callback_data="menu_main")
    text = (
        f"👤 <b>Профиль</b>\n"
        f"━━━━━━━━━━━━━━━━━━\n"
        f"📛 Имя: <b>{c.from_user.first_name}</b>\n"
        f"🆔 ID: <code>{user['user_id']}</code>\n\n"
        f"💰 Баланс: <b>{user['balance']} V-Bucks</b>\n"
        f"🎁 Бесплатных кейсов: <b>{user['free_cases']}</b>\n"
        f"📦 Предметов: <b>{len(items)}</b> (на {inv_value}💰)\n\n"
        f"🎁 Открыто кейсов: <b>{user['total_cases']}</b>\n"
        f"🚀 Апгрейдов: <b>{user['total_upgrades']}</b>\n"
        f"✅ Удачных: <b>{user['total_won']}</b>\n"
        f"💥 Провалов: <b>{user['total_lost']}</b>"
    )
    await c.message.edit_text(text, reply_markup=kb.as_markup(), parse_mode="HTML")
    await c.answer()

# ============ ТОП ============
@dp.callback_query(F.data == "menu_top")
async def menu_top(c: CallbackQuery):
    top = await db.get_top_players(10)
    lines = []
    medals = ["🥇", "🥈", "🥉"]
    for i, p in enumerate(top, 1):
        medal = medals[i-1] if i <= 3 else f"{i}."
        lines.append(f"{medal} {p['username']} — <b>{p['balance']}💰</b>")
    kb = InlineKeyboardBuilder()
    kb.button(text="⬅️ Назад", callback_data="menu_main")
    text = "🏆 <b>Топ игроков</b>\n━━━━━━━━━━━━━━━━━━\n" + "\n".join(lines) if lines else "Пока пусто"
    await c.message.edit_text(text, reply_markup=kb.as_markup(), parse_mode="HTML")
    await c.answer()

# ============ КОМАНДЫ ============
@dp.message(Command("balance"))
async def cmd_balance(m: Message):
    user = await db.get_user(m.from_user.id, m.from_user.username)
    await m.answer(f"💰 Твой баланс: <b>{user['balance']} V-Bucks</b>", parse_mode="HTML")

@dp.message(Command("menu"))
async def cmd_menu(m: Message):
    user = await db.get_user(m.from_user.id, m.from_user.username)
    await m.answer(
        f"🏠 <b>Главное меню</b>\n\n💰 Баланс: <b>{user['balance']}</b>",
        reply_markup=main_menu_kb(), parse_mode="HTML"
        
    async def main():
    await db.init_db()
    keep_alive()
    await bot.delete_webhook(drop_pending_updates=True)
    print("🚀 Бот запущен!")
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())

app = Flask('')

@app.route('/')
def home():
    return "Бот работает!"

def run():
    app.run(host='0.0.0.0', port=int(os.environ.get('PORT', 8080)))

def keep_alive():
    t = Thread(target=run)
    t.start()

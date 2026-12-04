"""Данные игры: скины, кирки, танцы, эмоции, токены, кейсы"""
import random

RARITIES = {
    "common":    {"name": "Обычный",      "emoji": "⚪"},
    "rare":      {"name": "Редкий",       "emoji": "🔵"},
    "epic":      {"name": "Эпический",    "emoji": "🟣"},
    "legendary": {"name": "Легендарный",  "emoji": "🟡"},
    "mythic":    {"name": "Мифический",   "emoji": "🔴"},
    "exclusive": {"name": "Эксклюзив",    "emoji": "🌟"},
}

ITEMS_BY_TYPE = {
    "skin": {
        "emoji": "🧝", "label": "Скин",
        "items": [
            {"name": "Новичок",          "rarity": "common",    "price": 20},
            {"name": "Рекрут",           "rarity": "common",    "price": 30},
            {"name": "Спаркли",          "rarity": "common",    "price": 35},
            {"name": "Пили",             "rarity": "rare",      "price": 80},
            {"name": "Аура",             "rarity": "rare",      "price": 85},
            {"name": "Дрифт",            "rarity": "epic",      "price": 150},
            {"name": "Кэлэмти",          "rarity": "epic",      "price": 160},
            {"name": "Блэк Найт",        "rarity": "epic",      "price": 170},
            {"name": "Джонси",           "rarity": "legendary", "price": 300},
            {"name": "Мидас",            "rarity": "legendary", "price": 320},
            {"name": "Айс Кинг",         "rarity": "legendary", "price": 340},
            {"name": "Рэгнарёк",         "rarity": "mythic",    "price": 600},
            {"name": "Омега",            "rarity": "mythic",    "price": 650},
            {"name": "Трэвис Скотт",     "rarity": "mythic",    "price": 700},
        ],
    },
    "pickaxe": {
        "emoji": "⛏", "label": "Кирка",
        "items": [
            {"name": "Простая кирка",    "rarity": "common",    "price": 20},
            {"name": "Захватчик",        "rarity": "common",    "price": 25},
            {"name": "Кирка Дрифта",     "rarity": "rare",      "price": 40},
            {"name": "Ледоруб",          "rarity": "rare",      "price": 45},
            {"name": "Ревенант",         "rarity": "epic",      "price": 90},
            {"name": "Плазменный молот", "rarity": "epic",      "price": 95},
            {"name": "Коса",             "rarity": "legendary", "price": 180},
            {"name": "Молот Тора",       "rarity": "legendary", "price": 200},
            {"name": "Дарк Харвестер",   "rarity": "mythic",    "price": 350},
            {"name": "Кирка Джонси",     "rarity": "mythic",    "price": 380},
        ],
    },
    "dance": {
        "emoji": "💃", "label": "Танец",
        "items": [
            {"name": "Брейкданс",        "rarity": "common",    "price": 20},
            {"name": "Dab",              "rarity": "common",    "price": 22},
            {"name": "Take the L",       "rarity": "rare",      "price": 50},
            {"name": "Фламинго",         "rarity": "rare",      "price": 55},
            {"name": "Флосс",            "rarity": "epic",      "price": 110},
            {"name": "Орандж Джастис",   "rarity": "epic",      "price": 115},
            {"name": "Электро Шаффл",    "rarity": "legendary", "price": 220},
            {"name": "Рок-н-ролл",       "rarity": "legendary", "price": 230},
            {"name": "Танец Мидаса",     "rarity": "mythic",    "price": 450},
            {"name": "Танец Трэвиса",    "rarity": "mythic",    "price": 470},
        ],
    },
    "emote": {
        "emoji": "😂", "label": "Эмоция",
        "items": [
            {"name": "Аплодисменты",     "rarity": "common",    "price": 3},
            {"name": "Кивок",            "rarity": "common",    "price": 5},
            {"name": "Смайл",            "rarity": "common",    "price": 8},
            {"name": "Facepalm",         "rarity": "rare",      "price": 30},
            {"name": "Ржунимагу",        "rarity": "rare",      "price": 35},
            {"name": "Танцующий хомяк",  "rarity": "epic",      "price": 70},
            {"name": "Плачущий смайл",   "rarity": "epic",      "price": 75},
            {"name": "Смех Джонси",      "rarity": "legendary", "price": 140},
            {"name": "Мидас-смех",       "rarity": "legendary", "price": 150},
            {"name": "Омега-смех",       "rarity": "mythic",    "price": 280},
            {"name": "Тролль-эмоция",    "rarity": "mythic",    "price": 300},
        ],
    },
    "token": {
        "emoji": "🎖", "label": "Токен",
        "items": [
            {"name": "🏴‍☠️ Пиратский токен",       "rarity": "exclusive", "price": 3000},
            {"name": "🏅 Золотой токен Fortnite",  "rarity": "exclusive", "price": 5000},
        ],
    },
}

CASES = {
    "starter": {
        "name": "🎁 Стартовый кейс", "price": 50,
        "description": "Для новичков. Обычные и редкие предметы.",
        "drops": [
            {"type": "vbucks", "amount": 2,  "weight": 30},
            {"type": "vbucks", "amount": 5,  "weight": 15},
            {"type": "item",   "item": {"name": "Аплодисменты", "rarity": "common", "price": 3},  "item_type": "emote",   "weight": 18},
            {"type": "item",   "item": {"name": "Кивок",        "rarity": "common", "price": 5},  "item_type": "emote",   "weight": 12},
            {"type": "item",   "item": {"name": "Простая кирка","rarity": "common", "price": 20}, "item_type": "pickaxe", "weight": 10},
            {"type": "item",   "item": {"name": "Новичок",      "rarity": "common", "price": 20}, "item_type": "skin",    "weight": 8},
            {"type": "item",   "item": {"name": "Рекрут",       "rarity": "common", "price": 30}, "item_type": "skin",    "weight": 5},
            {"type": "item",   "item": {"name": "Take the L",   "rarity": "rare",   "price": 50}, "item_type": "dance",   "weight": 2},
        ],
    },
    "rare": {
        "name": "💎 Редкий кейс", "price": 150,
        "description": "Редкие и эпические предметы.",
        "drops": [
            {"type": "vbucks", "amount": 2,  "weight": 20},
            {"type": "vbucks", "amount": 5,  "weight": 20},
            {"type": "vbucks", "amount": 7,  "weight": 10},
            {"type": "item",   "item": {"name": "Аура",         "rarity": "rare",  "price": 85},  "item_type": "skin",    "weight": 15},
            {"type": "item",   "item": {"name": "Ледоруб",      "rarity": "rare",  "price": 45},  "item_type": "pickaxe", "weight": 15},
            {"type": "item",   "item": {"name": "Дрифт",        "rarity": "epic",  "price": 150}, "item_type": "skin",    "weight": 10},
            {"type": "item",   "item": {"name": "Флосс",        "rarity": "epic",  "price": 110}, "item_type": "dance",   "weight": 7},
            {"type": "item",   "item": {"name": "Ревенант",     "rarity": "epic",  "price": 90},  "item_type": "pickaxe", "weight": 3},
        ],
    },
    "epic": {
        "name": "🔮 Эпический кейс", "price": 400,
        "description": "Эпические и легендарные предметы.",
        "drops": [
            {"type": "vbucks", "amount": 5,  "weight": 25},
            {"type": "vbucks", "amount": 7,  "weight": 20},
            {"type": "vbucks", "amount": 10, "weight": 10},
            {"type": "item",   "item": {"name": "Кэлэмти",        "rarity": "epic",      "price": 160}, "item_type": "skin",    "weight": 12},
            {"type": "item",   "item": {"name": "Орандж Джастис", "rarity": "epic",      "price": 115}, "item_type": "dance",   "weight": 10},
            {"type": "item",   "item": {"name": "Джонси",         "rarity": "legendary", "price": 300}, "item_type": "skin",    "weight": 8},
            {"type": "item",   "item": {"name": "Коса",           "rarity": "legendary", "price": 180}, "item_type": "pickaxe", "weight": 8},
            {"type": "item",   "item": {"name": "Электро Шаффл",  "rarity": "legendary", "price": 220}, "item_type": "dance",   "weight": 7},
        ],
    },
    "legendary": {
        "name": "👑 Легендарный кейс", "price": 800,
        "description": "Легендарные и мифические предметы.",
        "drops": [
            {"type": "vbucks", "amount": 7,  "weight": 25},
            {"type": "vbucks", "amount": 10, "weight": 20},
            {"type": "vbucks", "amount": 15, "weight": 10},
            {"type": "item",   "item": {"name": "Мидас",          "rarity": "legendary", "price": 320}, "item_type": "skin",    "weight": 12},
            {"type": "item",   "item": {"name": "Молот Тора",     "rarity": "legendary", "price": 200}, "item_type": "pickaxe", "weight": 10},
            {"type": "item",   "item": {"name": "Танец Мидаса",   "rarity": "mythic",    "price": 450}, "item_type": "dance",   "weight": 8},
            {"type": "item",   "item": {"name": "Рэгнарёк",       "rarity": "mythic",    "price": 600}, "item_type": "skin",    "weight": 8},
            {"type": "item",   "item": {"name": "Дарк Харвестер", "rarity": "mythic",    "price": 350}, "item_type": "pickaxe", "weight": 7},
            {"type": "item",   "item": {"name": "🏴‍☠️ Пиратский токен", "rarity": "exclusive", "price": 3000}, "item_type": "token", "weight": 1},
        ],
    },
    "mythic": {
        "name": "🔥 Мифический кейс", "price": 1500,
        "description": "Только топ: мифические предметы, токены и куча V-Bucks.",
        "drops": [
            {"type": "vbucks", "amount": 10, "weight": 25},
            {"type": "vbucks", "amount": 15, "weight": 20},
            {"type": "item",   "item": {"name": "Омега",          "rarity": "mythic", "price": 650}, "item_type": "skin",    "weight": 15},
            {"type": "item",   "item": {"name": "Трэвис Скотт",   "rarity": "mythic", "price": 700}, "item_type": "skin",    "weight": 12},
            {"type": "item",   "item": {"name": "Кирка Джонси",   "rarity": "mythic", "price": 380}, "item_type": "pickaxe", "weight": 10},
            {"type": "item",   "item": {"name": "Танец Трэвиса",  "rarity": "mythic", "price": 470}, "item_type": "dance",   "weight": 10},
            {"type": "item",   "item": {"name": "Тролль-эмоция",  "rarity": "mythic", "price": 300}, "item_type": "emote",   "weight": 8},
            {"type": "item",   "item": {"name": "🏴‍☠️ Пиратский токен",      "rarity": "exclusive", "price": 3000}, "item_type": "token", "weight": 2},
            {"type": "item",   "item": {"name": "🏅 Золотой токен Fortnite", "rarity": "exclusive", "price": 5000}, "item_type": "token", "weight": 1},
        ],
    },
}

UPGRADE_MULTIPLIERS = {
    "x2":  {"chance": 0.45, "mult": 2},
    "x5":  {"chance": 0.20, "mult": 5},
    "x10": {"chance": 0.08, "mult": 10},
}

def weighted_choice(drops):
    total = sum(d["weight"] for d in drops)
    r = random.uniform(0, total)
    upto = 0
    for d in drops:
        upto += d["weight"]
        if r <= upto:
            return d
    return drops[-1]

def open_case_drop(case_id):
    return weighted_choice(CASES[case_id]["drops"])

def format_item(item, item_type):
    emoji = ITEMS_BY_TYPE[item_type]["emoji"]
    label = ITEMS_BY_TYPE[item_type]["label"]
    rar = RARITIES[item["rarity"]]
    return f"{rar['emoji']} {emoji} {item['name']} ({label}, {rar['name']})"

def random_item_for_animation():
    item_type = random.choice([t for t in ITEMS_BY_TYPE if t != "token"])
    item = random.choice(ITEMS_BY_TYPE[item_type]["items"])
    return item, item_type

def format_vbucks(amount):
    return f"💰 {amount} V-Bucks"

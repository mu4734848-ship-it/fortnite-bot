"""База данных SQLite"""
import aiosqlite

DB_PATH = "fortnite_game.db"

async def init_db():
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("""
            CREATE TABLE IF NOT EXISTS users (
                user_id INTEGER PRIMARY KEY,
                username TEXT,
                balance INTEGER DEFAULT 200,
                free_cases INTEGER DEFAULT 3,
                total_cases INTEGER DEFAULT 0,
                total_upgrades INTEGER DEFAULT 0,
                total_won INTEGER DEFAULT 0,
                total_lost INTEGER DEFAULT 0,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        """)
        await db.execute("""
            CREATE TABLE IF NOT EXISTS inventory (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                item_name TEXT,
                item_type TEXT,
                rarity TEXT,
                price INTEGER,
                obtained_at TEXT DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(user_id)
            )
        """)
        await db.commit()

async def get_user(user_id: int, username: str = None):
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute("SELECT * FROM users WHERE user_id = ?", (user_id,)) as cur:
            row = await cur.fetchone()
        if row is None:
            await db.execute(
                "INSERT INTO users (user_id, username, free_cases) VALUES (?, ?, 3)",
                (user_id, username or "player")
            )
            await db.commit()
            async with db.execute("SELECT * FROM users WHERE user_id = ?", (user_id,)) as cur:
                row = await cur.fetchone()
        return dict(row)

async def update_balance(user_id: int, delta: int):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("UPDATE users SET balance = balance + ? WHERE user_id = ?", (delta, user_id))
        await db.commit()

async def use_free_case(user_id: int) -> bool:
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute("SELECT free_cases FROM users WHERE user_id = ?", (user_id,)) as cur:
            row = await cur.fetchone()
        if row and row["free_cases"] > 0:
            await db.execute("UPDATE users SET free_cases = free_cases - 1 WHERE user_id = ?", (user_id,))
            await db.commit()
            return True
        return False

async def add_case_stat(user_id: int):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("UPDATE users SET total_cases = total_cases + 1 WHERE user_id = ?", (user_id,))
        await db.commit()

async def add_upgrade_stat(user_id: int, won: bool):
    async with aiosqlite.connect(DB_PATH) as db:
        if won:
            await db.execute("UPDATE users SET total_upgrades = total_upgrades + 1, total_won = total_won + 1 WHERE user_id = ?", (user_id,))
        else:
            await db.execute("UPDATE users SET total_upgrades = total_upgrades + 1, total_lost = total_lost + 1 WHERE user_id = ?", (user_id,))
        await db.commit()

async def add_to_inventory(user_id: int, item: dict, item_type: str):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            "INSERT INTO inventory (user_id, item_name, item_type, rarity, price) VALUES (?, ?, ?, ?, ?)",
            (user_id, item["name"], item_type, item["rarity"], item["price"])
        )
        await db.commit()

async def get_inventory(user_id: int):
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute("SELECT * FROM inventory WHERE user_id = ? ORDER BY price DESC", (user_id,)) as cur:
            rows = await cur.fetchall()
        return [dict(r) for r in rows]

async def get_inventory_item(item_id: int, user_id: int):
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute("SELECT * FROM inventory WHERE id = ? AND user_id = ?", (item_id, user_id)) as cur:
            row = await cur.fetchone()
        return dict(row) if row else None

async def remove_inventory_item(item_id: int, user_id: int):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("DELETE FROM inventory WHERE id = ? AND user_id = ?", (item_id, user_id))
        await db.commit()

async def update_inventory_item_price(item_id: int, new_price: int):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("UPDATE inventory SET price = ? WHERE id = ?", (new_price, item_id))
        await db.commit()

async def sell_all_items(user_id: int):
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute("SELECT price FROM inventory WHERE user_id = ?", (user_id,)) as cur:
            rows = await cur.fetchall()
        if not rows:
            return 0, 0
        total = sum(r["price"] for r in rows)
        count = len(rows)
        await db.execute("DELETE FROM inventory WHERE user_id = ?", (user_id,))
        await db.execute("UPDATE users SET balance = balance + ? WHERE user_id = ?", (total, user_id))
        await db.commit()
        return count, total

async def get_top_players(limit: int = 10):
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute("SELECT user_id, username, balance FROM users ORDER BY balance DESC LIMIT ?", (limit,)) as cur:
            rows = await cur.fetchall()
        return [dict(r) for r in rows]

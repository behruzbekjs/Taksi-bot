import sqlite3
import os
from datetime import datetime, timedelta

DB_PATH = os.getenv("DB_PATH", "taksi_bot.db")

class Database:
    def __init__(self):
        self.conn = sqlite3.connect(DB_PATH, check_same_thread=False)
        self.conn.row_factory = sqlite3.Row
        self._create_tables()

    def _create_tables(self):
        cursor = self.conn.cursor()

        # Foydalanuvchilar jadvali
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                telegram_id INTEGER UNIQUE NOT NULL,
                name TEXT NOT NULL,
                username TEXT DEFAULT '',
                phone TEXT DEFAULT '',
                role TEXT NOT NULL DEFAULT 'client',
                status TEXT DEFAULT 'busy',
                subscription_end TEXT DEFAULT NULL,
                total_orders INTEGER DEFAULT 0,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # So'rovlar jadvali
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS requests (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                client_id INTEGER NOT NULL,
                address TEXT DEFAULT '',
                driver_id INTEGER DEFAULT NULL,
                status TEXT DEFAULT 'open',
                created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                closed_at TEXT DEFAULT NULL
            )
        """)

        self.conn.commit()

    # ─────────────────────────────────────────────
    # FOYDALANUVCHI METODLARI
    # ─────────────────────────────────────────────

    def create_user(self, telegram_id, name, username, role, phone=""):
        cursor = self.conn.cursor()
        cursor.execute("""
            INSERT OR IGNORE INTO users (telegram_id, name, username, role, phone)
            VALUES (?, ?, ?, ?, ?)
        """, (telegram_id, name, username, role, phone))
        self.conn.commit()

    def get_user(self, telegram_id):
        cursor = self.conn.cursor()
        cursor.execute("SELECT * FROM users WHERE telegram_id = ?", (telegram_id,))
        row = cursor.fetchone()
        return dict(row) if row else None

    def update_driver_status(self, telegram_id, status):
        cursor = self.conn.cursor()
        cursor.execute(
            "UPDATE users SET status = ? WHERE telegram_id = ?",
            (status, telegram_id)
        )
        self.conn.commit()

    def get_free_drivers(self):
        cursor = self.conn.cursor()
        cursor.execute("""
            SELECT * FROM users
            WHERE role = 'driver'
              AND status = 'free'
              AND subscription_end IS NOT NULL
              AND subscription_end >= date('now')
        """)
        return [dict(row) for row in cursor.fetchall()]

    def get_all_drivers(self):
        cursor = self.conn.cursor()
        cursor.execute("SELECT * FROM users WHERE role = 'driver'")
        return [dict(row) for row in cursor.fetchall()]

    def get_all_users(self):
        cursor = self.conn.cursor()
        cursor.execute("SELECT * FROM users")
        return [dict(row) for row in cursor.fetchall()]

    def increment_orders(self, telegram_id):
        cursor = self.conn.cursor()
        cursor.execute(
            "UPDATE users SET total_orders = total_orders + 1 WHERE telegram_id = ?",
            (telegram_id,)
        )
        self.conn.commit()

    # ─────────────────────────────────────────────
    # OBUNA METODLARI
    # ─────────────────────────────────────────────

    def activate_subscription(self, telegram_id, months=1):
        cursor = self.conn.cursor()
        # Mavjud obunani uzaytirish yoki yangi boshlash
        cursor.execute("SELECT subscription_end FROM users WHERE telegram_id = ?", (telegram_id,))
        row = cursor.fetchone()
        if row and row["subscription_end"] and row["subscription_end"] >= str(datetime.now().date()):
            current_end = datetime.strptime(row["subscription_end"], "%Y-%m-%d")
        else:
            current_end = datetime.now()
        new_end = current_end + timedelta(days=30 * months)
        cursor.execute(
            "UPDATE users SET subscription_end = ? WHERE telegram_id = ?",
            (new_end.strftime("%Y-%m-%d"), telegram_id)
        )
        self.conn.commit()

    def is_subscription_active(self, telegram_id):
        cursor = self.conn.cursor()
        cursor.execute(
            "SELECT subscription_end FROM users WHERE telegram_id = ?",
            (telegram_id,)
        )
        row = cursor.fetchone()
        if not row or not row["subscription_end"]:
            return False
        return row["subscription_end"] >= str(datetime.now().date())

    # ─────────────────────────────────────────────
    # SO'ROV METODLARI
    # ─────────────────────────────────────────────

    def create_request(self, client_id, address=""):
        cursor = self.conn.cursor()
        cursor.execute(
            "INSERT INTO requests (client_id, address) VALUES (?, ?)",
            (client_id, address)
        )
        self.conn.commit()
        return cursor.lastrowid

    def close_request(self, request_id, driver_id):
        cursor = self.conn.cursor()
        cursor.execute("""
            UPDATE requests
            SET status = 'closed', driver_id = ?, closed_at = CURRENT_TIMESTAMP
            WHERE id = ?
        """, (driver_id, request_id))
        self.conn.commit()

    # ─────────────────────────────────────────────
    # STATISTIKA
    # ─────────────────────────────────────────────

    def get_statistics(self):
        cursor = self.conn.cursor()

        cursor.execute("SELECT COUNT(*) as c FROM users WHERE role = 'client'")
        clients = cursor.fetchone()["c"]

        cursor.execute("SELECT COUNT(*) as c FROM users WHERE role = 'driver'")
        drivers = cursor.fetchone()["c"]

        cursor.execute("""
            SELECT COUNT(*) as c FROM users
            WHERE role = 'driver'
              AND subscription_end IS NOT NULL
              AND subscription_end >= date('now')
        """)
        active_subs = cursor.fetchone()["c"]

        cursor.execute("""
            SELECT COUNT(*) as c FROM requests
            WHERE date(created_at) = date('now')
        """)
        today_requests = cursor.fetchone()["c"]

        return {
            "clients": clients,
            "drivers": drivers,
            "active_subs": active_subs,
            "today_requests": today_requests
        }


db = Database()

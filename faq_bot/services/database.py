"""
services/database.py — SQLite: хранение истории диалогов.

Таблица dialogues:
  chat_id, user_id, username, message, sender, timestamp

sender ∈ {user, bot_faq, bot_gigachat, bot_negative, bot_error}
"""

import sqlite3
import logging
from datetime import datetime, timezone
from typing import Optional

from config import Config

logger = logging.getLogger(__name__)


def _connect() -> sqlite3.Connection:
    conn = sqlite3.connect(Config.DB_PATH, check_same_thread=False)
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA synchronous=NORMAL")
    return conn


def init_db() -> None:
    """Создаёт таблицу и индексы при первом запуске."""
    with _connect() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS dialogues (
                id        INTEGER PRIMARY KEY AUTOINCREMENT,
                chat_id   INTEGER NOT NULL,
                user_id   INTEGER NOT NULL,
                username  TEXT,
                message   TEXT NOT NULL,
                sender    TEXT NOT NULL,
                timestamp TEXT NOT NULL
            )
        """)
        conn.execute(
            "CREATE INDEX IF NOT EXISTS idx_dialogues_chat ON dialogues (chat_id)"
        )
        conn.commit()
    logger.info("БД инициализирована: %s", Config.DB_PATH)


def save_message(
    chat_id: int,
    user_id: int,
    username: Optional[str],
    message: str,
    sender: str,
) -> None:
    """Сохраняет одно сообщение в историю диалогов."""
    ts = datetime.now(timezone.utc).isoformat(timespec="seconds")
    try:
        with _connect() as conn:
            conn.execute(
                """
                INSERT INTO dialogues (chat_id, user_id, username, message, sender, timestamp)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (chat_id, user_id, username, message, sender, ts),
            )
            conn.commit()
    except sqlite3.Error:
        logger.exception("Ошибка записи в БД")

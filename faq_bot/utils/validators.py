"""
utils/validators.py — Валидация и очистка входящих сообщений.
"""

import re
from config import Config


def clean_message(text: str) -> str:
    """Убирает лишние пробелы и переносы строк."""
    return " ".join(text.split())


def is_too_long(text: str) -> bool:
    return len(text) > Config.MAX_MESSAGE_LENGTH


def contains_negative(text: str) -> bool:
    """True, если текст содержит маркеры негатива (регистронезависимо)."""
    lower = text.lower()
    return any(kw in lower for kw in Config.NEGATIVE_KEYWORDS)

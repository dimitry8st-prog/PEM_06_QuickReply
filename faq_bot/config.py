"""
config.py — Конфигурация бота.
Загружает переменные окружения из .env.
validate_config() вызывается явно из main.py, а не при импорте.
"""

import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

BASE_DIR = Path(__file__).parent


class Config:
    BOT_TOKEN: str = os.getenv("BOT_TOKEN", "")
    GIGACHAT_API_KEY: str = os.getenv("GIGACHAT_API_KEY", "")
    ADMIN_ID: int = int(os.getenv("ADMIN_ID", "0"))

    FAQ_FILE_PATH: str = str(BASE_DIR / "faq_data.txt")
    DB_PATH: str = str(BASE_DIR / "faq_bot.db")

    DISCLAIMER: str = (
        "⚠️ Я — автоматический помощник, могу ошибаться.\n"
        "При сложных вопросах обратитесь к оператору."
    )

    NEGATIVE_KEYWORDS: list[str] = [
        "плохо", "недоволен", "недовольна", "недовольны",
        "жалоба", "ужасно", "отвратительно", "разочарован",
        "разочарована", "бесит", "злит", "обман", "мошенничество",
        "тупо", "дурацк", "бред", "хрень",
    ]

    # Лимит для входящих сообщений от пользователя (не путать с лимитом Telegram 4096)
    MAX_MESSAGE_LENGTH: int = 1000

    SYSTEM_PROMPT: str = (
        "Ты — вежливый и компетентный помощник поддержки. "
        "Отвечай кратко, по делу, на русском языке. "
        "Если вопрос не связан с покупками, доставкой, оплатой, "
        "гарантией или товарами — скажи, что это выходит за рамки "
        "твоей компетенции, и предложи связаться с оператором."
    )


def validate_config() -> None:
    """Проверяет обязательные параметры. Вызывать из main.py до старта."""
    errors = []
    if not Config.BOT_TOKEN:
        errors.append("BOT_TOKEN не задан. Скопируйте .env.example → .env и заполните.")
    if not Config.GIGACHAT_API_KEY:
        errors.append(
            "GIGACHAT_API_KEY не задан. Получите на https://developers.sber.ru/gigachat"
        )
    if errors:
        raise ValueError("\n".join(errors))

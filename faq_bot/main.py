"""
main.py — Точка входа. Собирает Application и запускает polling.
"""

import logging
import sys

from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    CallbackQueryHandler,
    filters,
)

from config import Config, validate_config
from services.database import init_db
from services.faq_loader import load_faq
from services.gigachat_client import GigaChatClient
from handlers.start import (
    start_handler,
    help_handler,
    faq_handler,
    operator_handler,
)
from handlers.message import message_handler

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
    handlers=[
        logging.StreamHandler(sys.stdout),
    ],
)
logger = logging.getLogger(__name__)


def main() -> None:
    validate_config()
    init_db()

    faq_count = load_faq()
    logger.info("FAQ: загружено %d записей", faq_count)

    app = Application.builder().token(Config.BOT_TOKEN).build()

    app.add_handler(CommandHandler("start", start_handler))
    app.add_handler(CommandHandler("help",  help_handler))
    app.add_handler(CommandHandler("faq",   faq_handler))

    app.add_handler(CallbackQueryHandler(help_handler,     pattern="^help$"))
    app.add_handler(CallbackQueryHandler(faq_handler,      pattern="^faq$"))
    app.add_handler(CallbackQueryHandler(operator_handler, pattern="^operator$"))

    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, message_handler))

    logger.info("Бот запущен. Ожидаю сообщения...")
    app.run_polling(allowed_updates=["message", "callback_query"])

    GigaChatClient().close()


if __name__ == "__main__":
    main()

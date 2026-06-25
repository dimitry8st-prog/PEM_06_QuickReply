"""
handlers/message.py — Обработка текстовых сообщений пользователя.

Логика:
  1. Очистить и проверить сообщение
  2. Если негатив → предложить оператора
  3. Искать в FAQ → вернуть ответ если найден
  4. Иначе → запрос к GigaChat
  5. Если GigaChat не ответил → предложить оператора
  6. Сохранить оба сообщения (user + bot) в БД
"""

import logging

from telegram import Update
from telegram.ext import ContextTypes

from services.faq_loader import find_answer
from services.gigachat_client import GigaChatClient
from services.database import save_message
from utils.validators import clean_message, is_too_long, contains_negative
from handlers.keyboards import main_keyboard

logger = logging.getLogger(__name__)

_gigachat = GigaChatClient()

_OPERATOR_TEXT = (
    "😔 Понимаю ваше недовольство. Передаю вас оператору.\n\n"
    "📧 support@example.com\n"
    "📞 8-800-123-45-67 (бесплатно по РФ)\n"
    "🕐 Пн–Пт, 9:00–18:00 (МСК)"
)

_FALLBACK_TEXT = (
    "🤔 К сожалению, я не нашёл ответа на ваш вопрос.\n\n"
    "Обратитесь к оператору:\n"
    "📧 support@example.com\n"
    "📞 8-800-123-45-67 (бесплатно по РФ)"
)


async def message_handler(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Главный обработчик входящих текстовых сообщений."""
    if update.message is None or update.effective_user is None:
        return

    user = update.effective_user
    chat_id = update.effective_chat.id
    raw_text = update.message.text or ""

    text = clean_message(raw_text)

    # Пустое сообщение после очистки
    if not text:
        return

    # Слишком длинное сообщение — логируем, но не сохраняем в БД
    if is_too_long(text):
        await update.message.reply_text(
            "⚠️ Сообщение слишком длинное. Пожалуйста, сократите вопрос."
        )
        return

    # Логируем входящее сообщение
    save_message(
        chat_id=chat_id,
        user_id=user.id,
        username=user.username,
        message=text,
        sender="user",
    )

    # 1. Негатив → оператор
    if contains_negative(text):
        await update.message.reply_text(
            text=_OPERATOR_TEXT,
            reply_markup=main_keyboard(),
        )
        save_message(chat_id, user.id, user.username, _OPERATOR_TEXT, "bot_negative")
        return

    # Индикатор «печатает»
    await context.bot.send_chat_action(chat_id=chat_id, action="typing")

    # 2. Поиск в FAQ
    faq_answer = find_answer(text)
    if faq_answer:
        await update.message.reply_text(
            text=faq_answer,
            reply_markup=main_keyboard(),
        )
        save_message(chat_id, user.id, user.username, faq_answer, "bot_faq")
        return

    # 3. GigaChat
    gc_answer = await _gigachat.generate_answer(text)
    if gc_answer:
        await update.message.reply_text(
            text=gc_answer,
            reply_markup=main_keyboard(),
        )
        save_message(chat_id, user.id, user.username, gc_answer, "bot_gigachat")
        return

    # 4. Ничего не нашли → оператор
    await update.message.reply_text(
        text=_FALLBACK_TEXT,
        reply_markup=main_keyboard(),
    )
    save_message(chat_id, user.id, user.username, _FALLBACK_TEXT, "bot_error")

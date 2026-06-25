"""
handlers/start.py — /start, /help, /faq и inline-кнопки.

Исправления:
- parse_mode="Markdown" → parse_mode="HTML"
- update.message защищено от None при callback во всех хендлерах
- FAQ-список генерируется динамически из faq_loader, не захардкожен
- Клавиатура вынесена в handlers/keyboards.py
"""

from telegram import Update
from telegram.ext import ContextTypes

from config import Config
from handlers.keyboards import main_keyboard
from services.faq_loader import get_faq_questions


async def start_handler(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if update.message is None:
        return
    text = (
        f"👋 Здравствуйте! Я — бот-помощник.\n\n"
        f"{Config.DISCLAIMER}\n\n"
        "Напишите свой вопрос или воспользуйтесь кнопками ниже:"
    )
    await update.message.reply_text(text=text, reply_markup=main_keyboard())


async def help_handler(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    text = (
        "📖 <b>Справка</b>\n\n"
        "Этот бот отвечает на часто задаваемые вопросы:\n"
        "• Оформление заказа\n"
        "• Оплата и доставка\n"
        "• Возврат товаров\n"
        "• Гарантия\n"
        "• И другие\n\n"
        "Просто напишите ваш вопрос!\n\n"
        "⚠️ Если бот не сможет ответить — предложит связаться с оператором."
    )
    if update.callback_query:
        await update.callback_query.answer()
        await update.callback_query.edit_message_text(text=text, parse_mode="HTML")
    elif update.message:
        await update.message.reply_text(text=text, parse_mode="HTML")


async def faq_handler(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    questions = get_faq_questions()
    if questions:
        items = "\n".join(f"{i + 1}. {q}" for i, q in enumerate(questions))
    else:
        items = "Список вопросов пока не загружен."

    text = (
        f"❓ <b>Часто задаваемые вопросы:</b>\n\n"
        f"{items}\n\n"
        "Напишите свой вопрос — постараюсь ответить!"
    )
    if update.callback_query:
        await update.callback_query.answer()
        await update.callback_query.edit_message_text(text=text, parse_mode="HTML")
    elif update.message:
        await update.message.reply_text(text=text, parse_mode="HTML")


async def operator_handler(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    text = (
        "📧 <b>Связаться с оператором:</b>\n\n"
        "Email: support@example.com\n"
        "Телефон: 8-800-123-45-67 (бесплатно по РФ)\n"
        "Время работы: Пн–Пт, 9:00–18:00 (МСК)"
    )
    if update.callback_query:
        await update.callback_query.answer()
        await update.callback_query.edit_message_text(text=text, parse_mode="HTML")
    elif update.message:
        await update.message.reply_text(text=text, parse_mode="HTML")

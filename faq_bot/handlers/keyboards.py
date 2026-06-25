"""
handlers/keyboards.py — Общие клавиатуры.
Вынесены отдельно, чтобы избежать циклических импортов между start.py и message.py.
"""

from telegram import InlineKeyboardButton, InlineKeyboardMarkup


def main_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup([
        [
            InlineKeyboardButton("📋 Справка", callback_data="help"),
            InlineKeyboardButton("❓ FAQ",     callback_data="faq"),
        ],
        [
            InlineKeyboardButton("📧 Связаться с оператором", callback_data="operator"),
        ],
    ])

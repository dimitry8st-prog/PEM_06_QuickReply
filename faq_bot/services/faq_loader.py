"""
services/faq_loader.py — Загрузка FAQ и поиск по базе знаний.

Формат faq_data.txt:
    Вопрос: Как оформить заказ?
    Ответ: Перейдите в каталог...

    # Комментарий — игнорируется
    Вопрос: ...
    Ответ: ...
"""

import re
import logging
from pathlib import Path
from typing import Optional

from config import Config

logger = logging.getLogger(__name__)

# (вопрос оригинальный, вопрос в нижнем регистре, ответ)
_faq_entries: list[tuple[str, str, str]] = []


def load_faq(path: Optional[str] = None) -> int:
    """Загружает FAQ в память. Возвращает количество записей."""
    global _faq_entries
    faq_path = Path(path or Config.FAQ_FILE_PATH)

    if not faq_path.exists():
        logger.warning("Файл FAQ не найден: %s", faq_path)
        return 0

    entries: list[tuple[str, str, str]] = []
    pending_question: Optional[str] = None

    with faq_path.open(encoding="utf-8") as f:
        for raw in f:
            line = raw.strip()
            if not line or line.startswith("#"):
                continue
            lower = line.lower()
            if lower.startswith("вопрос:"):
                pending_question = line[len("вопрос:"):].strip()
            elif lower.startswith("ответ:") and pending_question:
                answer = line[len("ответ:"):].strip()
                if answer:
                    entries.append((pending_question, pending_question.lower(), answer))
                pending_question = None

    _faq_entries = entries
    logger.info("FAQ загружен: %d записей из %s", len(entries), faq_path)
    return len(entries)


def get_faq_questions() -> list[str]:
    """Возвращает список вопросов в оригинальном регистре."""
    return [q for q, _, _ in _faq_entries]


def find_answer(question: str, threshold: float = 0.35) -> Optional[str]:
    """
    Ищет ответ в FAQ по мере Жаккара (пересечение/объединение слов).
    Возвращает лучший ответ если score >= threshold, иначе None.
    """
    if not _faq_entries:
        return None

    query_tokens = _tokenize(question)
    if not query_tokens:
        return None

    query_set = set(query_tokens)
    best_score = 0.0
    best_answer: Optional[str] = None

    for _, faq_q_lower, answer in _faq_entries:
        faq_set = set(_tokenize(faq_q_lower))
        if not faq_set:
            continue
        score = len(query_set & faq_set) / len(query_set | faq_set)
        if score > best_score:
            best_score = score
            best_answer = answer

    if best_score >= threshold:
        logger.debug("FAQ hit (score=%.2f): %.80s", best_score, best_answer)
        return best_answer

    return None


def _tokenize(text: str) -> list[str]:
    """Нижний регистр, только слова длиной ≥ 3 символа."""
    return [w for w in re.split(r"\W+", text.lower()) if len(w) >= 3]

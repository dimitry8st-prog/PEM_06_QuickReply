"""
services/gigachat_client.py — Клиент GigaChat API.

- asyncio.get_running_loop() вместо устаревшего get_event_loop()
- messages передаются через pydantic-модели SDK (Chat, Messages)
- generate_answer возвращает None при ошибке, не делает raise
- Singleton хранит _gigachat как instance-атрибут
"""

import asyncio
import logging
from typing import Optional

from gigachat import GigaChat
from gigachat.models import Chat, Messages, MessagesRole

from config import Config

logger = logging.getLogger(__name__)


class GigaChatClient:
    _instance: Optional["GigaChatClient"] = None

    def __new__(cls) -> "GigaChatClient":
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self) -> None:
        if not hasattr(self, "_initialized"):
            self._initialized = True
            self._gigachat: Optional[GigaChat] = None

    def _get_client(self) -> GigaChat:
        """Лениво инициализирует и возвращает GigaChat-клиент."""
        if self._gigachat is None:
            logger.info("Инициализация GigaChat...")
            self._gigachat = GigaChat(
                credentials=Config.GIGACHAT_API_KEY,
                scope="GIGACHAT_API_PERS",
                verify_ssl_certs=False,
            )
            logger.info("GigaChat инициализирован")
        return self._gigachat

    async def generate_answer(self, question: str) -> Optional[str]:
        """
        Асинхронно запрашивает ответ у GigaChat.
        Возвращает текст ответа или None при любой ошибке.
        """
        try:
            client = self._get_client()

            payload = Chat(
                messages=[
                    Messages(role=MessagesRole.SYSTEM, content=Config.SYSTEM_PROMPT),
                    Messages(role=MessagesRole.USER, content=question),
                ]
            )

            loop = asyncio.get_running_loop()
            response = await loop.run_in_executor(
                None,
                lambda: client.chat(payload),
            )

            if response and response.choices:
                answer: str = response.choices[0].message.content
                logger.info("GigaChat ответ получен (%d символов)", len(answer))
                return answer

            logger.warning("GigaChat вернул пустой ответ")
            return None

        except Exception:
            logger.exception("Ошибка запроса к GigaChat")
            self._gigachat = None
            return None

    def close(self) -> None:
        """Закрывает HTTP-сессию GigaChat."""
        if self._gigachat is not None:
            try:
                self._gigachat.close()
                logger.info("GigaChat сессия закрыта")
            except Exception:
                logger.warning("Ошибка при закрытии GigaChat", exc_info=True)
            finally:
                self._gigachat = None

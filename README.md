# 🤖 FAQ-бот для Telegram

Telegram-бот поддержки на Python с поиском по базе знаний (FAQ) и резервным подключением к **GigaChat** (AI от Сбера). Хранит историю диалогов в SQLite.

---

## 📋 Содержание

- [Возможности](#возможности)
- [Архитектура](#архитектура)
- [Структура проекта](#структура-проекта)
- [Требования](#требования)
- [Быстрый старт](#быстрый-старт)
- [Конфигурация](#конфигурация)
- [База знаний FAQ](#база-знаний-faq)
- [Логика обработки сообщений](#логика-обработки-сообщений)
- [База данных](#база-данных)
- [Команды бота](#команды-бота)
- [Запуск в продакшене](#запуск-в-продакшене)
- [Расширение и доработка](#расширение-и-доработка)

---

## Возможности

- **Поиск по FAQ** — нечёткий поиск по базе вопрос/ответ (мера Жаккара), не требует точного совпадения
- **GigaChat fallback** — если FAQ не дал ответа, вопрос уходит в GigaChat API
- **Детектор негатива** — распознаёт недовольство и сразу предлагает оператора
- **История диалогов** — все сообщения пишутся в SQLite с меткой источника ответа
- **Inline-клавиатура** — кнопки «Справка», «FAQ», «Оператор» в каждом ответе
- **Валидация конфига** — бот не стартует с незаполненными токенами, сразу выдаёт понятную ошибку

---

## Архитектура

```
Пользователь
    │
    ▼
Telegram Bot API (python-telegram-bot)
    │
    ▼
handlers/message.py  ←── основная логика маршрутизации
    │
    ├─► utils/validators.py     — очистка, длина, негатив
    ├─► services/faq_loader.py  — поиск по FAQ (Жаккар)
    ├─► services/gigachat_client.py  — запрос к GigaChat API
    └─► services/database.py    — запись в SQLite
```

---

## Структура проекта

```
faq_bot/
├── main.py                   # Точка входа, сборка Application
├── config.py                 # Конфиг из .env, validate_config()
├── faq_data.txt              # База знаний (редактируется вручную)
├── requirements.txt
├── .env.example
│
├── handlers/
│   ├── __init__.py
│   ├── keyboards.py          # Общая inline-клавиатура
│   ├── start.py              # /start, /help, /faq, callback-кнопки
│   └── message.py            # Обработка текстовых сообщений
│
├── services/
│   ├── __init__.py
│   ├── database.py           # SQLite: init_db(), save_message()
│   ├── faq_loader.py         # load_faq(), find_answer(), get_faq_questions()
│   └── gigachat_client.py    # GigaChatClient (singleton, async)
│
└── utils/
    ├── __init__.py
    └── validators.py         # clean_message(), is_too_long(), contains_negative()
```

---

## Требования

- Python **3.10+**
- Telegram Bot Token — получить у [@BotFather](https://t.me/BotFather)
- GigaChat API Key — получить на [developers.sber.ru](https://developers.sber.ru/gigachat)

---

## Быстрый старт

### 1. Клонировать репозиторий

```bash
git clone https://github.com/your-org/faq-bot.git
cd faq-bot
```

### 2. Создать виртуальное окружение

```bash
python3 -m venv .venv
source .venv/bin/activate      # Linux / macOS
.venv\Scripts\activate         # Windows
```

### 3. Установить зависимости

```bash
pip install -r requirements.txt
```

### 4. Настроить окружение

```bash
cp .env
```

Открыть `.env` и заполнить:

```env
BOT_TOKEN=1234567890:AAFxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
GIGACHAT_API_KEY=ваш_ключ_от_sber
ADMIN_ID=0   # опционально
```

### 5. Запустить

```bash
python main.py
```

При первом запуске автоматически создаётся `faq_bot.db`.

---

## Конфигурация

Все настройки в `config.py`, значения берутся из `.env`.

| Параметр | Тип | Описание |
|---|---|---|
| `BOT_TOKEN` | str | Токен Telegram-бота (обязательно) |
| `GIGACHAT_API_KEY` | str | Ключ GigaChat API (обязательно) |
| `ADMIN_ID` | int | Telegram ID администратора (опционально) |
| `FAQ_FILE_PATH` | str | Путь к файлу базы знаний |
| `DB_PATH` | str | Путь к SQLite-базе |
| `MAX_MESSAGE_LENGTH` | int | Максимальная длина входящего сообщения (1000) |
| `NEGATIVE_KEYWORDS` | list | Ключевые слова детектора негатива |
| `SYSTEM_PROMPT` | str | Системный промпт для GigaChat |
| `DISCLAIMER` | str | Предупреждение в приветственном сообщении |

---

## База знаний FAQ

Файл `faq_data.txt` — простой текстовый формат, редактируется без программирования.

### Формат

```
# Комментарий — игнорируется
# Пустые строки тоже игнорируются

Вопрос: Как оформить заказ?
Ответ: Для оформления заказа выберите товар в каталоге...

Вопрос: Какие способы оплаты доступны?
Ответ: Мы принимаем банковские карты (Visa, MasterCard, МИР)...
```

### Правила

- Каждая пара `Вопрос:` / `Ответ:` — отдельная запись
- Строки начинаются с `Вопрос:` или `Ответ:` (регистр не важен)
- Строки с `#` и пустые строки игнорируются
- Порядок записей не важен

### Как работает поиск

Используется **мера Жаккара** (Jaccard similarity) по токенам:

```
score = |слова_запроса ∩ слова_вопроса| / |слова_запроса ∪ слова_вопроса|
```

- Токены: слова длиной ≥ 3 символа, нижний регистр
- Порог срабатывания: `0.35` (настраивается в вызове `find_answer`)
- Работает при опечатках и перефразировках — не требует точного совпадения

### Добавление новых записей

Добавьте пару в `faq_data.txt` и перезапустите бота. Изменения подхватываются при старте (`load_faq()` вызывается в `main.py`).

---

## Логика обработки сообщений

```
Входящее сообщение
        │
        ▼
   clean_message()          — убрать лишние пробелы/переносы
        │
        ▼
   is_too_long()?  ──Yes──► «Сократите вопрос»  [выход]
        │
        No
        ▼
   save_message(sender="user")
        │
        ▼
   contains_negative()  ──Yes──► Предложить оператора  [выход]
        │
        No
        ▼
   find_answer() (FAQ)  ──Hit──► Отправить FAQ-ответ  [выход]
        │
        Miss
        ▼
   GigaChatClient.generate_answer()  ──OK──► Отправить GigaChat-ответ  [выход]
        │
        Fail / None
        ▼
   Предложить оператора (fallback)
```

Каждый исходящий ответ бота сохраняется в БД с тегом источника:

| Тег | Источник |
|---|---|
| `bot_faq` | Найдено в FAQ |
| `bot_gigachat` | Ответил GigaChat |
| `bot_negative` | Сработал детектор негатива |
| `bot_error` | Ни FAQ, ни GigaChat не дали ответа |

---

## База данных

SQLite-файл `faq_bot.db` создаётся автоматически рядом с `main.py`.

### Схема таблицы `dialogues`

```sql
CREATE TABLE dialogues (
    id        INTEGER PRIMARY KEY AUTOINCREMENT,
    chat_id   INTEGER NOT NULL,   -- ID чата Telegram
    user_id   INTEGER NOT NULL,   -- ID пользователя
    username  TEXT,               -- @username (может быть NULL)
    message   TEXT NOT NULL,      -- текст сообщения
    sender    TEXT NOT NULL,      -- user | bot_faq | bot_gigachat | bot_negative | bot_error
    timestamp TEXT NOT NULL       -- ISO 8601 UTC, например 2024-01-15T10:30:00+00:00
);
```

### Просмотр истории (пример)

```bash
sqlite3 faq_bot.db "SELECT timestamp, username, sender, substr(message,1,60) FROM dialogues ORDER BY id DESC LIMIT 20;"
```

---

## Команды бота

| Команда | Описание |
|---|---|
| `/start` | Приветственное сообщение с клавиатурой |
| `/help` | Справка о возможностях бота |
| `/faq` | Список всех вопросов из базы знаний |

Inline-кнопки дублируют `/help`, `/faq` и показывают контакты оператора.

---

## Запуск в продакшене

### systemd (Linux)

Создать файл `/etc/systemd/system/faq-bot.service`:

```ini
[Unit]
Description=Telegram FAQ Bot
After=network.target

[Service]
Type=simple
User=www-data
WorkingDirectory=/opt/faq-bot
ExecStart=/opt/faq-bot/.venv/bin/python main.py
Restart=on-failure
RestartSec=10
EnvironmentFile=/opt/faq-bot/.env

[Install]
WantedBy=multi-user.target
```

```bash
sudo systemctl daemon-reload
sudo systemctl enable faq-bot
sudo systemctl start faq-bot
sudo journalctl -u faq-bot -f   # логи
```

### Docker

```dockerfile
FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
CMD ["python", "main.py"]
```

```bash
docker build -t faq-bot .
docker run -d --env-file .env --name faq-bot faq-bot
```

---

## Расширение и доработка

**Поменять базу знаний** — редактировать `faq_data.txt`, перезапустить бота.

**Изменить системный промпт GigaChat** — параметр `SYSTEM_PROMPT` в `config.py` или через `.env`.

**Добавить новые ключевые слова негатива** — список `NEGATIVE_KEYWORDS` в `config.py`.

**Подключить другой LLM** — реализовать тот же интерфейс (`generate_answer(question) -> Optional[str]`) в `services/` и поменять импорт в `handlers/message.py`.

**Уведомления администратору** — использовать `Config.ADMIN_ID` и `context.bot.send_message(Config.ADMIN_ID, ...)` в нужном месте обработчика.

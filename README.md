# 🤖 Telegram Bot Template

Шаблон для быстрого создания Telegram-ботов на **aiogram 3.x** с поддержкой разработки через LLM.

## Быстрый старт

### 1. Создать новый проект из шаблона

На GitHub нажмите **"Use this template"** → **"Create a new repository"**.

### 2. Клонировать и настроить

```bash
git clone https://github.com/<your-username>/<new-bot-name>.git
cd <new-bot-name>
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### 3. Настроить переменные окружения

```bash
cp .env.example .env
# Отредактируйте .env — вставьте токен от @BotFather
```

### 4. Запустить бота

```bash
python bot.py
```

## Деплой на Railway

1. Подключите репозиторий к [Railway](https://railway.app)
2. Добавьте переменную окружения `BOT_TOKEN` в настройках сервиса
3. Railway автоматически соберёт и запустит бота через `Dockerfile`

## Структура проекта

```
.
├── bot.py                   # Точка входа — запуск бота
├── handlers/                # Обработчики команд и сообщений
│   └── __init__.py
├── scripts/                 # Вспомогательные скрипты
│   └── lint_custom.py       # Кастомный линтер
├── tests/                   # Тесты (pytest)
│   └── test_lint_custom.py
├── docs/                    # Документация
│   ├── PRD.md               # Требования к продукту
│   └── architecture.md      # Архитектура
├── .windsurfrules           # Правила для LLM-ассистента
├── CLAUDE.md                # Карта проекта для LLM
├── features.json            # Трекер задач
├── Dockerfile               # Контейнеризация для Railway
├── railway.toml             # Конфигурация Railway
├── ruff.toml                # Конфигурация линтера
├── .pre-commit-config.yaml  # Pre-commit хуки
├── .env.example             # Шаблон переменных окружения
└── requirements.txt         # Зависимости Python
```

## Что настроено из коробки

- **aiogram 3.x** — асинхронный фреймворк для Telegram Bot API
- **Ruff** — линтер и форматтер (PEP 8, security, naming)
- **Pre-commit** — автоматические проверки перед коммитом
- **Кастомный линтер** — запрет однобуквенных переменных и хардкод-токенов
- **pytest** — тестирование
- **Docker + Railway** — деплой в один клик
- **LLM-контекст** — `.windsurfrules`, `CLAUDE.md`, `features.json` для разработки через ИИ

## Разработка через LLM

Шаблон оптимизирован для работы с LLM-ассистентами (Windsurf Cascade, Claude и др.):

| Файл | Назначение |
|------|------------|
| `.windsurfrules` | Правила и ограничения для ИИ |
| `CLAUDE.md` | Карта проекта — структура, стек, назначение файлов |
| `features.json` | Трекер задач, который LLM обновляет |
| `docs/PRD.md` | Шаблон ТЗ — заполните перед началом разработки |
| `docs/architecture.md` | Шаблон архитектуры |

### Рекомендуемый workflow

1. Заполните `docs/PRD.md` — опишите что должен делать бот
2. Обновите `docs/architecture.md` — опишите компоненты
3. Добавьте задачи в `features.json`
4. Разрабатывайте с LLM — он будет следовать правилам из `.windsurfrules`

## Стек

- **Python** 3.10+
- **aiogram** 3.x
- **python-dotenv** — конфигурация через `.env`
- **Ruff** — линтер
- **pytest + pytest-asyncio** — тестирование

## Лицензия

MIT

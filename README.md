# Tracker Habits — трекер полезных привычек

Бэкенд-часть SPA-приложения для трекера привычек по мотивам книги Джеймса Клира «Атомные привычки». Реализован на Django + Django REST Framework с JWT-авторизацией, интеграцией с Telegram-ботом и фоновыми задачами через Celery.

## Стек

- Python 3.11+
- Django 5.x
- Django REST Framework 3.15+
- djangorestframework-simplejwt (JWT)
- django-filter (фильтрация)
- drf-spectacular + drf-spectacular-sidecar (Swagger / ReDoc)
- celery + redis (фоновые задачи)
- kombu==5.6.2 (фикс бага Redis)
- pyTelegramBotAPI (telebot)
- PostgreSQL 14+
- psycopg2-binary
- python-dotenv (переменные окружения)

## Структура проекта

```
tracker_habits/
├── config/
│   ├── settings.py
│   ├── urls.py
│   ├── celery.py
│   ├── __init__.py
│   └── wsgi.py / asgi.py
├── users/
│   ├── migrations/
│   ├── models.py            # User (AbstractBaseUser + telegram_id)
│   ├── serializers.py       # UserSerializer, UserRegisterSerializer
│   ├── views.py             # UserRegisterAPIView, UserDetailAPIView, UserDestroyAPIView
│   ├── urls.py
│   ├── permissions.py       # IsProfileOwnerOrAdmin
│   ├── admin.py
│   └── tests.py
├── habits/
│   ├── migrations/
│   ├── models.py            # Habit
│   ├── serializers.py       # HabitSerializer
│   ├── views.py             # HabitViewSet
│   ├── urls.py
│   ├── paginators.py        # HabitPaginator (5 на страницу)
│   ├── permissions.py       # IsOwner
│   ├── validators.py        # 6 валидаторов
│   ├── admin.py
│   └── tests.py
├── telegram_bot/
│   ├── bot.py               # polling-бот
│   ├── services.py          # send_telegram_message
│   ├── tasks.py             # send_habit_reminders (Celery)
│   └── tests.py
├── .env                     # секреты — в .gitignore
├── .env.template            # шаблон переменных
├── .gitignore
├── manage.py
├── requirements.txt
└── README.md
```

## Требования

- **Python** 3.11+
- **PostgreSQL** 14+
- **Redis** (для Celery) — https://redis.io/download
- **Telegram-бот** — создать через `@BotFather`, получить токен
- **Прокси/VPN** для доступа к `api.telegram.org` (в РФ заблокирован)

## Быстрый старт

### 1. Клонировать репозиторий

```bash
git clone <url-репозитория>
cd tracker_habits
```

### 2. Виртуальное окружение

**Windows (PowerShell):**
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

**Linux / macOS:**
```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Установить зависимости

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

> `requirements.txt` должен быть в **UTF-8 без BOM**.

### 4. Создать базу данных PostgreSQL

```sql
CREATE DATABASE tracker_habits_db;
```

### 5. Настроить `.env`

Скопируйте шаблон:
```powershell
copy .env.template .env       # Windows
cp .env.template .env         # Linux/macOS
```

Заполните `.env`:
```env
SECRET_KEY=change-me-to-a-long-random-string
DEBUG=True

DB_NAME=tracker_habits_db
DB_USER=postgres
DB_PASSWORD=your_password
DB_HOST=127.0.0.1
DB_PORT=5432

TELEGRAM_BOT_TOKEN=1234567890:AAH...your_token
```

### 6. Миграции

```bash
python manage.py makemigrations
python manage.py migrate
```

### 7. Суперпользователь

```bash
python manage.py createsuperuser
```

Будут запрошены: `Email`, `First name`, `Last name`, `Password`.

### 8. Запуск (4–5 терминалов)

**Терминал 1 — Redis:**
```bash
redis-server
```

**Терминал 2 — Celery worker:**
```bash
celery -A config worker -l INFO --pool=solo
```

> На Windows — **обязательно** `--pool=solo` (Eventlet/Gevent глючат).
> Если ошибка `Write commands not allowed after non deterministic commands` — установите `kombu==5.6.2` (см. «Частые проблемы»).

**Терминал 3 — Celery beat (планировщик):**
```bash
celery -A config beat -l INFO
```

**Терминал 4 — Django:**
```bash
python manage.py runserver
```

**Терминал 5 — Telegram-бот (опционально):**
```bash
python telegram_bot/bot.py
```

> Бот требует прокси для `api.telegram.org` (в РФ заблокирован). См. раздел «Telegram».

- API: http://127.0.0.1:8000/
- Swagger: http://127.0.0.1:8000/api/docs/
- ReDoc: http://127.0.0.1:8000/api/redoc/
- Админка: http://127.0.0.1:8000/admin/

## Переменные окружения

| Переменная | Обязательна | Описание |
|---|---|---|
| `SECRET_KEY` | ✅ | секретный ключ Django |
| `DEBUG` | ⛔ | `True` / `False` |
| `DB_NAME` | ✅ | имя БД PostgreSQL |
| `DB_USER` | ✅ | пользователь БД |
| `DB_PASSWORD` | ✅ | пароль БД |
| `DB_HOST` | ✅ | хост PostgreSQL |
| `DB_PORT` | ✅ | порт PostgreSQL |
| `TELEGRAM_BOT_TOKEN` | ✅ (для бота) | токен от `@BotFather` |

`.env` **не коммитится**. В репозитории — только `.env.template`.

## Аутентификация (JWT)

| Метод | URL | Что делает |
|---|---|---|
| POST | `/users/token/` | получить `access` + `refresh` |
| POST | `/users/token/refresh/` | обновить `access` |
| POST | `/users/register/` | регистрация |

Все остальные эндпоинты требуют:
```
Authorization: Bearer <access_token>
```

**Пример логина:**
```http
POST /users/token/
Content-Type: application/json

{"email": "admin@example.com", "password": "testpass123"}
```

→ `200 OK`:
```json
{"access": "eyJ...", "refresh": "eyJ..."}
```

## API — эндпоинты

Базовый URL: `http://127.0.0.1:8000`

### Привычки (ViewSet)

| Метод | URL | Действие |
|---|---|---|
| GET | `/habits/` | список **своих** привычек (пагинация 5) |
| POST | `/habits/` | создать |
| GET | `/habits/{id}/` | получить (только свою) |
| PUT/PATCH | `/habits/{id}/` | обновить (только свою) |
| DELETE | `/habits/{id}/` | удалить (только свою) |
| GET | `/habits/public/` | список **публичных** привычек (только чтение) |

**Пример создания привычки:**
```http
POST /habits/
Authorization: Bearer <access>
Content-Type: application/json

{
    "place": "Дом",
    "time": "08:00:00",
    "action": "Зарядка",
    "is_pleasant": false,
    "linked_habit": null,
    "periodicity": 1,
    "reward": "Кофе",
    "duration": 60,
    "is_public": false
}
```

→ `201 Created`, `user` проставляется автоматически.

**Права:** владелец — полный доступ к своим; чужие — `404`; публичные — только `GET`.

### Профиль

| Метод | URL | Действие |
|---|---|---|
| GET | `/users/{id}/` | профиль (владелец или админ) |
| PUT/PATCH | `/users/{id}/` | обновить (владелец или админ) |
| DELETE | `/users/delete/{id}/` | удалить (только админ) |

`telegram_id` — **read-only** (привязка через бота, не через API).

### Пагинация

`?page=2`, `?page_size=10` (макс. 50). По умолчанию — 5 на страницу.

## Модели

### `User` (`users`)

`AbstractBaseUser` + `PermissionsMixin`. `USERNAME_FIELD = 'email'`. Поля: `email`, `first_name`, `last_name`, `telegram_id` (`BigIntegerField`, unique, nullable), `is_active`, `is_staff`.

### `Habit` (`habits`)

| Поле | Тип | Примечание |
|---|---|---|
| `user` | FK на `User` | `related_name='habits'` |
| `place` | `CharField(200)` | место |
| `time` | `TimeField` | время выполнения |
| `action` | `CharField(200)` | действие |
| `is_pleasant` | `BooleanField` | приятная? |
| `linked_habit` | FK на `self` | связанная (только для полезных) |
| `periodicity` | `PositiveIntegerField` | 1–7 дней |
| `reward` | `CharField(200)` | вознаграждение (только для полезных) |
| `duration` | `PositiveIntegerField` | ≤ 120 секунд |
| `is_public` | `BooleanField` | публичная? |
| `created_at` | `DateTimeField` | `auto_now_add` |

**Формат привычки:** `я буду [ДЕЙСТВИЕ] в [ВРЕМЯ] в [МЕСТО]`. В модели есть свойство `full_sentence` для красивого вывода.

## Валидаторы (6 штук)

1. Нельзя одновременно `reward` и `linked_habit`.
2. `duration ≤ 120` секунд.
3. `linked_habit` — только `is_pleasant=True`.
4. У `is_pleasant=True` нет `reward`/`linked_habit`.
5. `periodicity` — от 1 до 7.
6. «Не выполнять > 7 дней» — логика напоминаний (Celery).

Реализованы в `Habit.clean()` (для админки) и `HabitSerializer.validate()` (для API).

## Telegram-бот

### Настройка

1. Создайте бота через `@BotFather` → получите **токен**.
2. Добавьте в `.env`: `TELEGRAM_BOT_TOKEN=...`.
3. Запустите: `python telegram_bot/bot.py`.

### Привязка

Пользователь пишет боту `/start` → вводит **email** → бот находит `User` и сохраняет `telegram_id`.

### Напоминания

Celery beat **каждую минуту** запускает `send_habit_reminders`:
- Находит привычки с `time = текущая минута`, `telegram_id != None`, `is_pleasant = False`.
- Отправляет `⏰ Пора: {action} в {place}`.

### ⚠️ Блокировка `api.telegram.org` в РФ

Прямой доступ к Telegram API **заблокирован**. Варианты:
1. **Прокси** — `telebot.apihelper.proxy = {'https': 'http://127.0.0.1:8080'}` (Clash/v2rayN).
2. **Cloudflare-релей** — `tgwsapiproxy` / `andro-cfw`.
3. **Сервер вне РФ** — деплой бота на Railway/Render.

**Для проверки без прокси** — тесты с `mock` (см. ниже) и временная замена `send_telegram_message` на `print`.

### ⚠️ Если `python telegram_bot/bot.py` падает с `ModuleNotFoundError: No module named 'config'`

В **начало** `bot.py` добавьте:

```python
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR))
```

**До** `os.environ.setdefault(...)` и `django.setup()`.

## Документация API (Swagger / ReDoc)

Подключены `drf-spectacular` и `drf-spectacular-sidecar` (локальные файлы, без CDN).

- **Swagger UI:** http://127.0.0.1:8000/api/docs/
- **ReDoc:** http://127.0.0.1:8000/api/redoc/

**Почему sidecar:** `redoc@latest` (3.x) несовместим с `drf-spectacular` → `Uncaught SyntaxError: Cannot use 'import.meta' outside a module`. Sidecar раздаёт **стабильную** версию с вашего сервера, без CDN и CSP-проблем.

В `settings.py`:
```python
INSTALLED_APPS = [
    # ...
    'drf_spectacular',
    'drf_spectacular_sidecar',
]

SPECTACULAR_SETTINGS = {
    'TITLE': 'TrackerHabits API',
    'DESCRIPTION': 'Трекер привычек',
    'VERSION': '1.0.0',
    'SERVE_INCLUDE_SCHEMA': False,
    'REDOC_DIST': 'SIDECAR',
}
```

## Тесты

```bash
python manage.py test
```

Покрытие — **80%+** (`coverage run --source='.' manage.py test`).

| Приложение | Что покрыто |
|---|---|
| `users` | регистрация, логин (JWT), профиль (свой/чужой), `telegram_id` read-only |
| `habits` | CRUD (владелец/чужой/аноним), публичные, валидаторы (6), пагинация |
| `telegram_bot` | `send_habit_reminders` (mock `send_telegram_message`), фильтры по `time`/`telegram_id`/`is_pleasant` |

`telegram_bot` тесты **не требуют** прокси — `send_telegram_message` замокан через `@patch`.

## Запуск с чистого окружения

```bash
python -m venv .venv-test
.\.venv-test\Scripts\Activate.ps1     # Windows
pip install -r requirements.txt
copy .env.template .env
# заполнить .env
python manage.py migrate
python manage.py runserver
```

## Частые проблемы

### `ModuleNotFoundError: No module named 'packaging'`

```bash
pip install packaging
```

### `Write commands not allowed after non deterministic commands` (Redis + Celery)

Баг в `kombu` 5.7.0. Откат:

```bash
pip install kombu==5.6.2
```

Зафиксируйте в `requirements.txt`: `kombu==5.6.2`.

### `ModuleNotFoundError: No module named 'config'` при `python telegram_bot/bot.py`

Добавьте в **начало** `bot.py`:
```python
import sys
from pathlib import Path
BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR))
```

**До** `django.setup()`.

### `ConnectTimeout: api.telegram.org`

Блокировка в РФ. Используйте прокси (`telebot.apihelper.proxy`) или Cloudflare-релей.

### `Отправлено напоминаний: 0`

Проверьте:
1. `habit.time == текущая минута` (создайте привычку **сразу** перед запуском).
2. `user.telegram_id != None`.
3. `is_pleasant = False`.
4. `send_telegram_message` возвращает `True` (временно замените на `print`).

**Для проверки логики без Telegram** — замените в `telegram_bot/services.py`:
```python
def send_telegram_message(chat_id, text):
    print(f'[TELEGRAM → {chat_id}]: {text}')
    return True
```
И **перезапустите shell** (`exit()` → `python manage.py shell`), иначе старая версия закэширована.

### `Uncaught SyntaxError: Cannot use 'import.meta' outside a module` на `/api/redoc/`

`drf-spectacular` использует `redoc@latest` (3.x), несовместимый. Установите `drf-spectacular-sidecar` и `'REDOC_DIST': 'SIDECAR'` (см. «Документация API»). Альтернатива — `'REDOC_DIST': 'https://cdn.jsdelivr.net/npm/redoc@2.5.1/bundles/redoc.standalone.js'`.

### `ImproperlyConfigured: STATIC_URL`

Добавьте в `settings.py`:
```python
STATIC_URL = 'static/'
STATIC_ROOT = BASE_DIR / 'staticfiles'
```

### `No module named 'users'` при `python telegram_bot/bot.py`

См. «`ModuleNotFoundError: No module named 'config'`» — `sys.path.insert` **до** `django.setup()`.

## Полезные команды

```bash
# Миграции
python manage.py makemigrations
python manage.py migrate

# Суперпользователь
python manage.py createsuperuser

# Тесты
python manage.py test
coverage run --source='.' manage.py test
coverage report

# Celery
redis-server
celery -A config worker -l INFO --pool=solo
celery -A config beat -l INFO

# Бот
python telegram_bot/bot.py

# Shell
python manage.py shell
```

## Лицензия

Учебный проект. Свободное использование в образовательных целях.
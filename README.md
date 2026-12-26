# Tracker Habits — трекер полезных привычек

Бэкенд-часть SPA-приложения для трекера привычек по мотивам книги Джеймса Клира «Атомные привычки». Реализован на Django + Django REST Framework с JWT-авторизацией, интеграцией с Telegram-ботом, фоновыми задачами через Celery и полной контейнеризацией (Docker Compose + Nginx + CI/CD).

## Стек

- Python 3.13
- Django 6.0
- Django REST Framework
- djangorestframework-simplejwt (JWT)
- django-filter (фильтрация)
- drf-spectacular + drf-spectacular-sidecar (Swagger / ReDoc)
- celery + redis (фоновые задачи)
- kombu==5.7.0 (совместимость с Celery 5.7)
- pyTelegramBotAPI (telebot)
- PostgreSQL 16
- psycopg2-binary
- gunicorn (WSGI-сервер для продакшена)
- Nginx (reverse proxy, раздача статики)
- Docker / Docker Compose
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
│   ├── serializers.py
│   ├── views.py
│   ├── urls.py
│   ├── permissions.py
│   ├── admin.py
│   └── tests.py
├── habits/
│   ├── migrations/
│   ├── models.py            # Habit
│   ├── serializers.py
│   ├── views.py             # HabitViewSet
│   ├── urls.py
│   ├── paginators.py
│   ├── permissions.py
│   ├── validators.py
│   ├── admin.py
│   └── tests.py
├── telegram_bot/
│   ├── bot.py               # polling-бот
│   ├── services.py          # send_telegram_message (ленивая инициализация TeleBot)
│   ├── tasks.py             # send_habit_reminders (Celery)
│   └── tests.py
├── nginx/
│   ├── Dockerfile
│   └── nginx.conf
├── .github/
│   └── workflows/
│       └── deploy.yml       # CI/CD: lint → test → build → deploy
├── Dockerfile               # Django + gunicorn
├── docker-compose.yml       # web, nginx, db, redis, celery_worker, celery_beat, telegram_bot
├── .env                     # секреты — в .gitignore
├── .env.template            # шаблон переменных
├── .gitignore
├── manage.py
├── requirements.txt
└── README.md
```

## Требования

### Для локального запуска без Docker
- **Python** 3.13+
- **PostgreSQL** 14+
- **Redis** (для Celery)
- **Telegram-бот** — токен от `@BotFather`
- **Прокси/VPN** для `api.telegram.org` (в РФ заблокирован)

### Для запуска через Docker
- **Docker** и **Docker Compose** (Docker Desktop на Windows)

---

## Запуск через Docker Compose (рекомендуется)

Запускает все сервисы одной командой: Django (gunicorn), Nginx, PostgreSQL, Redis, Celery worker, Celery beat, Telegram-бот.

### 1. Клонировать репозиторий

```bash
git clone <url-репозитория>
cd tracker_habits
```

### 2. Создать `.env`

```powershell
copy .env.template .env       # Windows
cp .env.template .env         # Linux/macOS
```

Заполните `.env`:

```env
SECRET_KEY=change-me-to-a-long-random-string
DEBUG=False
ALLOWED_HOSTS=localhost,127.0.0.1,153.51.188.250

DB_NAME=tracker_habits_db
DB_USER=postgres
DB_PASSWORD=password_db
DB_HOST=db
DB_PORT=5432

POSTGRES_DB=tracker_habits_db
POSTGRES_USER=postgres
POSTGRES_PASSWORD=password_db

CELERY_BROKER_URL=redis://redis:6379/0
CELERY_RESULT_BACKEND=redis://redis:6379/1

TELEGRAM_BOT_TOKEN=1234567890:AAH...your_token
```

> **Важно:** `DB_HOST=db` (имя сервиса), `CELERY_BROKER_URL=redis://redis:6379/0` (имя сервиса `redis`). Значения `DB_*` и `POSTGRES_*` должны совпадать.

### 3. Запустить

```bash
docker compose up -d --build
```

### 4. Проверить

```bash
docker compose ps
curl.exe -I http://localhost/admin/
curl.exe -I http://localhost/static/admin/css/base.css
```

Ожидается: `302` для `/admin/`, `200` для `/static/...`.

### 5. Остановка

```bash
docker compose down        # остановить, данные сохраняются
docker compose down -v     # остановить и удалить данные
```

### Сервисы в `docker-compose.yml`

| Сервис | Назначение | Порты | Volumes |
|---|---|---|---|
| `web` | Django + gunicorn | `expose: 8000` (внутренний) | `.:/app`, `static_volume:/app/staticfiles` |
| `nginx` | Reverse proxy + статика | `80:80` (внешний) | `nginx/nginx.conf`, `static_volume` |
| `db` | PostgreSQL 16 | `expose: 5432` | `postgres_data` |
| `redis` | Брокер Celery | `expose: 6379` | — |
| `celery_worker` | Выполняет задачи | — | `.:/app` |
| `celery_beat` | Планировщик | — | `.:/app` |
| `telegram_bot` | Polling-бот | — | `.:/app` |

---

## Запуск без Docker (локально)

### 1. Виртуальное окружение

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1     # Windows
source .venv/bin/activate         # Linux/macOS
```

### 2. Установить зависимости

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

### 3. Создать БД PostgreSQL

```sql
CREATE DATABASE tracker_habits_db;
```

### 4. Настроить `.env`

Для локального запуска измените в `.env`:

```env
DB_HOST=127.0.0.1
CELERY_BROKER_URL=redis://localhost:6379/0
CELERY_RESULT_BACKEND=redis://localhost:6379/1
```

### 5. Миграции и суперпользователь

```bash
python manage.py migrate
python manage.py createsuperuser
```

### 6. Запуск (4–5 терминалов)

**Терминал 1 — Redis:**
```bash
redis-server
```

**Терминал 2 — Celery worker:**
```bash
celery -A config worker -l INFO --pool=solo
```

> На Windows — `--pool=solo`.

**Терминал 3 — Celery beat:**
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

- API: http://127.0.0.1:8000/
- Swagger: http://127.0.0.1:8000/api/docs/
- ReDoc: http://127.0.0.1:8000/api/redoc/
- Админка: http://127.0.0.1:8000/admin/

---

## Переменные окружения

| Переменная | Обязательна | Описание | Docker | Локально |
|---|---|---|---|---|
| `SECRET_KEY` | ✅ | секретный ключ Django | `django-insecure-...` | то же |
| `DEBUG` | ⛔ | `True` / `False` | `False` | `True` |
| `ALLOWED_HOSTS` | ✅ | разрешённые хосты | `localhost,127.0.0.1,153.51.188.250` | `localhost,127.0.0.1` |
| `DB_NAME` | ✅ | имя БД (Django) | `tracker_habits_db` | то же |
| `DB_USER` | ✅ | пользователь (Django) | `postgres` | то же |
| `DB_PASSWORD` | ✅ | пароль (Django) | `password_db` | то же |
| `DB_HOST` | ✅ | хост PostgreSQL | `db` | `127.0.0.1` |
| `DB_PORT` | ✅ | порт | `5432` | `5432` |
| `POSTGRES_DB` | ✅ (Docker) | имя БД (образ postgres) | `tracker_habits_db` | — |
| `POSTGRES_USER` | ✅ (Docker) | пользователь (образ postgres) | `postgres` | — |
| `POSTGRES_PASSWORD` | ✅ (Docker) | пароль (образ postgres) | `password_db` | — |
| `CELERY_BROKER_URL` | ✅ | брокер | `redis://redis:6379/0` | `redis://localhost:6379/0` |
| `CELERY_RESULT_BACKEND` | ✅ | результаты | `redis://redis:6379/1` | `redis://localhost:6379/1` |
| `TELEGRAM_BOT_TOKEN` | ✅ (для бота) | токен от `@BotFather` | `1234567890:AAH...` | то же |

`.env` **не коммитится**. В репозитории — только `.env.template`.

> **Экранирование `$` в `.env`:** если в `SECRET_KEY` есть `$`, Docker Compose пытается подставить переменную. Экранируйте как `$$` (например, `...$$b...`).

---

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

---

## API — эндпоинты

Базовый URL: `http://127.0.0.1:8000` (или `http://153.51.188.250` на сервере)

### Привычки (ViewSet)

| Метод | URL | Действие |
|---|---|---|
| GET | `/habits/` | список **своих** привычек (пагинация 5) |
| POST | `/habits/` | создать |
| GET | `/habits/{id}/` | получить (только свою) |
| PUT/PATCH | `/habits/{id}/` | обновить (только свою) |
| DELETE | `/habits/{id}/` | удалить (только свою) |
| GET | `/habits/public/` | список **публичных** привычек |

**Пример создания:**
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

`telegram_id` — **read-only**.

### Пагинация

`?page=2`, `?page_size=10` (макс. 50). По умолчанию — 5 на страницу.

---

## Модели

### `User` (`users`)
`AbstractBaseUser` + `PermissionsMixin`. `USERNAME_FIELD = 'email'`. Поля: `email`, `first_name`, `last_name`, `telegram_id`, `is_active`, `is_staff`.

### `Habit` (`habits`)
`user`, `place`, `time`, `action`, `is_pleasant`, `linked_habit`, `periodicity`, `reward`, `duration`, `is_public`, `created_at`. Свойство `full_sentence` → `Я буду [ДЕЙСТВИЕ] в [ВРЕМЯ] в [МЕСТО]`.

---

## Валидаторы (6 штук)

1. Нельзя одновременно `reward` и `linked_habit`.
2. `duration ≤ 120` секунд.
3. `linked_habit` — только `is_pleasant=True`.
4. У `is_pleasant=True` нет `reward`/`linked_habit`.
5. `periodicity` — от 1 до 7.
6. «Не выполнять > 7 дней» — логика напоминаний (Celery).

Реализованы в `Habit.clean()` и `HabitSerializer.validate()`.

---

## Telegram-бот

### Настройка
1. Создайте бота через `@BotFather` → токен.
2. Добавьте в `.env`: `TELEGRAM_BOT_TOKEN=...`.
3. Запустите: `python telegram_bot/bot.py` (локально) или `docker compose up -d telegram_bot`.

### Привязка
Пользователь пишет боту `/start` → вводит **email** → бот сохраняет `telegram_id`.

### Напоминания
Celery beat **каждую минуту** запускает `send_habit_reminders`:
- Находит привычки с `time = текущая минута`, `telegram_id != None`, `is_pleasant = False`.
- Отправляет `⏰ Пора: {habit.full_sentence}`.

### ⚠️ Блокировка `api.telegram.org` в РФ

Прямой доступ заблокирован. Варианты:
1. **Прокси** — `telebot.apihelper.proxy = {'https': 'http://host.docker.internal:8080'}` (в Docker) или `http://127.0.0.1:8080` (локально).
2. **Cloudflare-релей** — `tgwsapiproxy`.
3. **Сервер вне РФ**.

**Для проверки без прокси** — тесты с `mock` и временная замена `send_telegram_message` на `print`.

### ⚠️ Если `bot.py` падает с `ModuleNotFoundError: No config`
В **начало** `bot.py` добавьте:
```python
import sys
from pathlib import Path
BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR))
```
**До** `django.setup()`.

---

## Документация API (Swagger / ReDoc)

- **Swagger UI:** http://127.0.0.1:8000/api/docs/
- **ReDoc:** http://127.0.0.1:8000/api/redoc/

Подключены `drf-spectacular` и `drf-spectacular-sidecar` (`'REDOC_DIST': 'SIDECAR'`).

---

## Тесты

```bash
python manage.py test
```

Через Docker:
```bash
docker compose exec web python manage.py test
```

Покрытие — **80%+** (`coverage run --source='.' manage.py test`).

| Приложение | Что покрыто |
|---|---|
| `users` | регистрация, логин (JWT), профиль (свой/чужой), `telegram_id` read-only |
| `habits` | CRUD (владелец/чужой/аноним), публичные, валидаторы (6), пагинация |
| `telegram_bot` | `send_habit_reminders` (mock `send_telegram_message`), фильтры по `time`/`telegram_id`/`is_pleasant` |

---

## CI/CD (GitHub Actions)

Файл `.github/workflows/deploy.yml` содержит 4 job'а:

| Job | Что делает |
|---|---|
| `lint` | `flake8 . --exclude=migrations,venv,.venv --max-line-length=120` |
| `test` | Django-тесты с PostgreSQL и Redis (services в Actions) |
| `build` | `docker build` для `web` и `nginx` |
| `deploy` | SSH на сервер → `git pull` → `docker compose up -d --build` |

**Цепочка:** `lint` → `test` → `build` → `deploy`. Если любой job падает — следующие не запускаются (pipeline останавливается).

### Триггеры
- `push` в `main`, `develop`, ветку домашнего задания
- `pull_request` в `main`, `develop`

### GitHub Secrets
Настройте в **Settings → Secrets and variables → Actions → Secrets**:

| Secret | Значение |
|---|---|
| `SERVER_IP` | IP сервера (например, `153.51.188.250`) |
| `SSH_USER` | пользователь SSH (например, `pavlovskii`) |
| `SSH_KEY` | приватный SSH-ключ (полностью, с `-----BEGIN OPENSSH PRIVATE KEY-----` и `-----END OPENSSH PRIVATE KEY-----`) |

### Настройка SSH-доступа на сервере

**На сервере:**
```bash
ssh-keygen -t ed25519 -C "github-actions-deploy" -f ~/.ssh/github_deploy_key -N ""
cat ~/.ssh/github_deploy_key.pub >> ~/.ssh/authorized_keys
chmod 600 ~/.ssh/authorized_keys
cat ~/.ssh/github_deploy_key
```

Скопируйте **всё содержимое** `github_deploy_key` в Secret `SSH_KEY`.

---

## Деплой на удалённый сервер (Yandex Cloud)

### 1. Подготовка сервера

```bash
# Обновить систему
sudo apt update && sudo apt upgrade -y

# Установить Docker и Docker Compose (по официальной инструкции Docker)
# https://docs.docker.com/engine/install/ubuntu/

# Настроить фаервол
sudo ufw allow 22/tcp
sudo ufw allow 80/tcp
sudo ufw allow 443/tcp
sudo ufw enable
sudo ufw status

# Отключить системный Nginx (если он есть и мешает контейнерному)
sudo systemctl stop nginx
sudo systemctl disable nginx
```

### 2. Клонировать проект

```bash
mkdir -p /home/pavlovskii/app
cd /home/pavlovskii/app
git clone <url-репозитория> tracker_habits
cd tracker_habits
```

### 3. Создать `.env`

```bash
cp .env.template .env
nano .env
# заполнить: SECRET_KEY (экранировать $ как $$), DB_PASSWORD, POSTGRES_PASSWORD,
#            TELEGRAM_BOT_TOKEN, ALLOWED_HOSTS (включить IP сервера)
```

### 4. Запустить

```bash
docker compose up -d --build
docker compose ps
curl -I http://localhost/admin/
curl -I http://localhost/static/admin/css/base.css
```

### 5. Автоматический деплой

После настройки Secrets и workflow каждый `git push` в `develop`/`main` запускает `deploy` job, который:
- Подключается по SSH к серверу
- Переходит в `/home/pavlovskii/app/tracker_habits`
- Выполняет `git fetch`, `git checkout develop`, `git pull`
- Пересобирает и перезапускает контейнеры: `docker compose down && docker compose up -d --build`

### Полезные команды на сервере

```bash
# Логи
docker compose logs -f web
docker compose logs -f nginx
docker compose logs -f celery_worker

# Зайти в контейнер
docker compose exec web bash

# Применить миграции вручную
docker compose exec web python manage.py migrate

# Собрать статику
docker compose exec web python manage.py collectstatic --noinput

# Пересобрать без кэша
docker compose build --no-cache

# Очистить неиспользуемые образы/тома
docker system prune -af --volumes
df -h /
```

> **Внимание:** на диске 9 GB быстро заканчивается место. Регулярно выполняйте `docker system prune -af --volumes` или увеличьте диск в Yandex Cloud Console.

---

## Запуск с чистого окружения

### Через Docker
```bash
git clone <url-репозитория>
cd tracker_habits
copy .env.template .env
# заполнить .env
docker compose up -d --build
docker compose exec web python manage.py createsuperuser
```

### Локально
```bash
python -m venv .venv-test
.\.venv-test\Scripts\Activate.ps1     # Windows
pip install -r requirements.txt
copy .env.template .env
# заполнить .env (DB_HOST=127.0.0.1, CELERY_BROKER_URL=redis://localhost:6379/0)
python manage.py migrate
python manage.py runserver
```

---

## Частые проблемы

### `ModuleNotFoundError: No module named 'packaging'`
```bash
pip install packaging
```

### `ResolutionImpossible: celery 5.7.0 depends on kombu>=5.7.0`
В `requirements.txt` должен быть `kombu==5.7.0` (не `5.6.2`). `5.6.2` — для Celery 5.3.x.

### `The "b" variable is not set` (Docker Compose)
В `.env` есть `$b` (например, в `SECRET_KEY`). Экранируйте `$` как `$$`.

### `Bind for 0.0.0.0:80 failed: port is already allocated`
Порт 80 занят другим контейнером или системным Nginx. Проверьте:
```bash
sudo lsof -i :80
docker ps --filter "publish=80"
```
Остановите занявший процесс или измените порт в `docker-compose.yml` (`"8080:80"`).

### `no space left on device` при сборке
```bash
docker system prune -af --volumes
df -h /
```
Или увеличьте диск в Yandex Cloud.

### `ValueError: Token must contain a colon` (тесты)
`TeleBot(TELEGRAM_BOT_TOKEN)` создаётся при импорте `services.py`. В CI токен фиктивный. Решение — ленивая инициализация:
```python
_bot = None
def get_bot():
    global _bot
    if _bot is None:
        _bot = telebot.TeleBot(settings.TELEGRAM_BOT_TOKEN)
    return _bot
```
И в `send_telegram_message` использовать `get_bot().send_message(...)`.

### `E402 module level import not at top of file` (`bot.py`)
Импорты после `django.setup()` — добавьте `# noqa: E402` к каждой строке импорта.

### `F841 local variable 'response' is assigned to but never used`
Используйте `response` в `assertEqual` или уберите `response =`.

### `ModuleNotFoundError: No module named 'config'` (`bot.py`)
Добавьте `sys.path.insert(0, str(BASE_DIR))` **до** `django.setup()`.

### `ConnectTimeout: api.telegram.org`
Блокировка в РФ. Прокси (`telebot.apihelper.proxy`) или Cloudflare-релей.

### `Отправлено напоминаний: 0`
Проверьте: `habit.time == текущая минута`, `user.telegram_id != None`, `is_pleasant = False`, `send_telegram_message` возвращает `True`.

### `Uncaught SyntaxError: Cannot use 'import.meta'` на `/api/redoc/`
Установите `drf-spectacular-sidecar` и `'REDOC_DIST': 'SIDECAR'`.

### `ImproperlyConfigured: STATIC_URL`
```python
STATIC_URL = 'static/'
STATIC_ROOT = BASE_DIR / 'staticfiles'
```

---

## Полезные команды

```bash
# Миграции
python manage.py makemigrations
python manage.py migrate

# Суперпользователь
python manage.py createsuperuser

# Тесты
python manage.py test

# Celery (локально)
redis-server
celery -A config worker -l INFO --pool=solo
celery -A config beat -l INFO

# Бот
python telegram_bot/bot.py

# Docker
docker compose up -d --build
docker compose ps
docker compose logs -f web
docker compose exec web python manage.py migrate
docker compose down
```

## Лицензия

Учебный проект. Свободное использование в образовательных целях.
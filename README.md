# Сервис учёта заявок в службу поддержки

Принимает заявки от пользователей с указанием категории, ведёт их по статусам
(новая → в работе → закрыта), хранит переписку комментариями и рассчитывает срок
реакции. Для каждой категории задан норматив реакции; сервис формирует сводку по
открытым заявкам и доле нарушений.

Учебный сервис курсовой работы. Вариант 2, префикс `zueva_alina`.

## Требования

- Python 3.8+
- PostgreSQL 12+ (или Docker)
- k6 (для нагрузочного тестирования)

## Установка и запуск

```bash
git clone https://github.com/ZuevaAlinam/zueva_alina_support
cd zueva_alina_support

python3 -m venv venv
source venv/bin/activate           

pip install --upgrade pip
pip install -r requirements.txt

cp .env.example .env
# открой .env и укажи свой пароль от PostgreSQL

# Поднять базу (один из вариантов):
# A) локальный PostgreSQL:
sudo service postgresql start
sudo -u postgres psql -c "CREATE DATABASE zueva_alina;"
# B) через Docker:
docker compose up -d db

# Создать таблицы
python -c "from app.database import Base, engine; from app import models; Base.metadata.create_all(bind=engine)"

# Наполнить малым объёмом (300 заявок)
python -m scripts.seed_small

# Или рабочим объёмом (50 000 заявок), займёт 5–15 минут
python -m scripts.seed_large

<<<<<<< HEAD
# Запустить
uvicorn app.main:app --host 0.0.0.0 --port 8000
=======
# Запустить сервис
uvicorn app.main:app --host 0.0.0.0 --port 8000

## Переменные окружения

| Переменная | Назначение | Пример |
|---|---|---|
| `DATABASE_URL` | Подключение к базе данных | `postgresql://postgres:changeme@localhost:5432/zueva_alina` |
| `APP_PORT` | Порт сервиса | `8000` |
| `SECRET_KEY` | Ключ подписи сессионных cookie | `changeme` |

Пароли и ключи в репозиторий не коммитятся — в `.env.example` только примеры.
## Проверка работоспособности

1. Открой http://localhost:8000/login.
2. Войди как **`user0` / `demo`**.
3. Проверь экраны: `/tickets` (список), `/tickets/{id}` (карточка), `/summary` (сводка).

## Тесты

Запуск всех тестов одной командой:

```bash
pytest tests/ -v


### 4. Нагрузочное тестирование (ДЗ 2)
```markdown
## Нагрузочное тестирование (ДЗ 2)

Тесты на k6 находятся в каталоге `load/`:
- `load/mixed.js` — смешанный профиль по весам;
- `load/heavy.js` — только тяжёлая операция `GET /api/summary`;
- `load/run.sh` — скрипт запуска ступеней.

Перед запуском убедись, что база наполнена рабочим объёмом (`python -m scripts.seed_large`) и сервис запущен.

Запуск всех ступеней (1, 2, 4, 8, 16, 32 RPS):

```bash
cd load
chmod +x run.sh
./run.sh

Запуск одной ступени вручную (пример: 4 RPS, 30 секунд):

```bash
k6 run -e RATE=4 -e DURATION=30s -e BASE_URL=http://localhost:8000 load/mixed.js


### 5. Программный интерфейс (Контракт)
```markdown
## Программный интерфейс

| Метод и путь | Параметры | Ответ | Ошибки |
|---|---|---|---|
| `POST /api/auth/login` | `username, password` | `200 OK`, cookie `session` | `401` |
| `POST /api/auth/logout` | — | `204 No Content` | `401` |
| `GET /api/tickets` | `page, size, status, category_id` | `{"items": [...], "total": N}` | `401, 422` |
| `GET /api/tickets/{id}` | — | `{"ticket": {...}, "comments": [...]}` | `401, 404` |
| `POST /api/tickets` | `title, body, category_id` | `201 Created`, созданная заявка | `401, 404, 422` |
| `PATCH /api/tickets/{id}/status` | `status` | `200 OK`, обновлённая заявка | `401, 403, 404, 422` |
| `POST /api/tickets/{id}/comment` | `body` | `201 Created`, созданный комментарий | `401, 404` |
| `GET /api/summary` | `date_from, date_to` | `{"open_by_category": ..., "overdue_ratio": ...}` | `401, 422` |

## Структура проекта

```text
zueva_alina_support/
├── app/
│   ├── main.py            — маршруты
│   ├── config.py          — чтение .env
│   ├── database.py        — engine, сессии
│   ├── models.py          — модели SQLAlchemy
│   ├── schemas.py         — Pydantic-схемы
│   ├── auth.py            — сессии, хеширование пароля
│   ├── services/          — бизнес-логика
│   ├── templates/         — Jinja2-шаблоны
│   └── static/            — CSS
├── scripts/
│   ├── seed_small.py      — малое наполнение
│   └── seed_large.py      — рабочее наполнение
├── load/                  — нагрузочные тесты k6
│   ├── mixed.js
│   ├── heavy.js
│   └── run.sh
├── tests/                 — pytest
├── requirements.txt
├── Dockerfile
├── docker-compose.yml
├── .env.example
└── README.md
>>>>>>> fc52b70 (ДЗ 2)

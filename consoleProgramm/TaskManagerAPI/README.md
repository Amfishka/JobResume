# Task Manager API

Асинхронное REST API для управления задачами, разработанное на Python с использованием FastAPI, SQLAlchemy и PostgreSQL.

Проект построен с применением принципов SOLID и паттерна Repository. Бизнес-логика отделена от слоя хранения данных, что позволяет заменять реализацию репозитория без изменения `TaskService`.

Приложение поддерживает контейнеризацию с помощью Docker и Docker Compose, а управление схемой базы данных осуществляется через Alembic.

## Возможности API

- Создание задач.
- Получение списка всех задач.
- Получение задачи по идентификатору.
- Поиск задач по названию.
- Фильтрация задач по статусу выполнения.
- Сортировка задач по названию.
- Постраничное получение задач.
- Получение количества задач.
- Редактирование задач.
- Удаление задач.
- Изменение статуса выполнения задачи.
- Валидация входных данных с помощью Pydantic.
- Обработка ошибок с соответствующими HTTP-статусами.
- Асинхронное взаимодействие с PostgreSQL.

## Технологии

- **Python 3.13** — основной язык разработки.
- **FastAPI** — создание REST API.
- **Pydantic** — валидация входных и выходных данных.
- **SQLAlchemy 2.x** — асинхронная работа с базой данных и ORM.
- **PostgreSQL 17** — хранение данных.
- **asyncpg** — асинхронный драйвер PostgreSQL.
- **psycopg** — синхронный драйвер PostgreSQL для Alembic.
- **Alembic** — управление миграциями базы данных.
- **Docker** — контейнеризация приложения.
- **Docker Compose** — запуск API и базы данных.
- **pytest** — автоматическое тестирование.
- **pytest-asyncio** — тестирование асинхронного кода.
- **mypy** — статическая проверка типов.

## Архитектура

Проект разделён на несколько уровней:

- **API** — обработка HTTP-запросов, валидация данных и формирование ответов.
- **TaskService** — бизнес-логика приложения и проверка бизнес-правил.
- **TaskRepository** — интерфейс взаимодействия с хранилищем данных, определённый через `Protocol`.
- **PostgresTaskRepository** — асинхронная реализация работы с PostgreSQL через SQLAlchemy.
- **FakeRepository** — тестовая реализация репозитория, позволяющая проверять бизнес-логику без реальной базы данных.
- **Dependencies** — создание и внедрение зависимостей через FastAPI, управление сессиями базы данных.
- **Exception Handlers** — обработка исключений приложения и преобразование их в HTTP-ответы.

Такое разделение изолирует бизнес-логику от конкретной реализации базы данных и упрощает тестирование и дальнейшее расширение приложения.

Для работы с PostgreSQL используется асинхронный `AsyncSession`. Управление транзакциями осуществляется на уровне зависимостей приложения.

## Структура проекта

```text
TaskManagerAPI/
├── alembic/
│   ├── versions/
│   │   └── 5a6a37dbe9f4_create_tasks_table.py
│   ├── env.py
│   └── script.py.mako
├── task_manager/
│   ├── models/
│   │   ├── base.py
│   │   └── task_model.py
│   ├── api.py
│   ├── database.py
│   ├── dependencies.py
│   ├── postgres_repository.py
│   ├── task.py
│   ├── task_repository.py
│   └── task_service.py
├── my_exception/
│   └── task_exception.py
├── tests/
│   ├── conftest.py
│   ├── constants_for_fake.py
│   ├── test_api.py
│   ├── test_postgres_repository.py
│   ├── test_task.py
│   ├── test_task_service.py
│   └── test_transactions.py
├── alembic.ini
├── compose.yaml
├── dockerfile
├── logger.py
├── pyproject.toml
└── requirements.txt
```

## Запуск проекта

### Требования

- Установленный Docker.
- Установленный Docker Compose.

### Установка и запуск

1. Клонировать репозиторий:

```bash
git clone https://github.com/Amfishka/JobResume.git
```

2. Перейти в папку проекта:

```bash
cd JobResume/consoleProgramm/TaskManagerAPI
```

3. Создать файл конфигурации:

```bash
cp .env.example .env
```

Открыть `.env` и указать пароль PostgreSQL.

4. Запустить приложение:

```bash
docker compose up -d --build
```

Docker Compose запустит PostgreSQL и API. Контейнер API дождётся готовности базы данных, выполнит `alembic upgrade head` и только после успешного применения миграций запустит FastAPI.

### Проверка работы

Проверить работоспособность API можно через endpoint:

```http
GET http://localhost:8000/health
```

При успешном запуске API вернёт ответ со статусом `200 OK`.

Интерактивная документация Swagger доступна по адресу:

http://localhost:8000/docs

### Остановка приложения

```bash
docker compose down
```

Данные PostgreSQL сохраняются в Docker volume и не удаляются при обычной остановке контейнеров.

Чтобы удалить контейнеры вместе с данными базы данных:

```bash
docker compose down -v
```

**Внимание:** команда `-v` удаляет Docker volume с данными PostgreSQL.

## Переменные окружения

Для подключения к PostgreSQL используются следующие переменные:

| Переменная | Назначение | Пример |
|---|---|---|
| `DB_HOST` | Адрес PostgreSQL | `db` |
| `DB_PORT` | Порт PostgreSQL внутри Docker | `5432` |
| `DB_NAME` | Название базы данных | `task_manager` |
| `DB_USER` | Пользователь PostgreSQL | `task_user` |
| `DB_PASSWORD` | Пароль PostgreSQL | `your_password` |

Настройки Docker Compose хранятся в файле `.env`. Шаблон конфигурации — `.env.example`.

## База данных и миграции

Для хранения задач используется PostgreSQL. Взаимодействие с базой данных реализовано через SQLAlchemy 2.x с использованием асинхронного драйвера `asyncpg`.

Управление структурой базы данных осуществляется с помощью Alembic.

При запуске контейнера API автоматически выполняется:

```bash
alembic upgrade head
```

Команда применяет все неприменённые миграции. Если миграции завершились успешно, запускается FastAPI.

Новые миграции можно создавать командой:

```bash
alembic revision --autogenerate -m "migration description"
```

Применить миграции вручную:

```bash
alembic upgrade head
```

## Тестирование

В проекте используются модульные, интеграционные и API-тесты.

- `test_task.py` — тестирование доменной модели задачи.
- `test_task_service.py` — тестирование бизнес-логики с использованием FakeRepository.
- `test_postgres_repository.py` — тестирование работы репозитория с PostgreSQL.
- `test_api.py` — тестирование HTTP-эндпоинтов FastAPI.
- `test_transactions.py` — тестирование транзакций.

Для запуска тестов необходимо установить зависимости:

```bash
pip install -r requirements.txt
```

Запуск всех тестов:

```bash
python -m pytest -v
```

Для проверки типов:

```bash
mypy .
```

Тесты PostgreSQL-репозитория выполняются с использованием отдельной тестовой базы данных. Конфигурация тестового окружения хранится отдельно от основной конфигурации приложения.
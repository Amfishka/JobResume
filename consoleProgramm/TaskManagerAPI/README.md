# Task Manager API

REST API для управления задачами, разработанный на Python с использованием FastAPI и PostgreSQL.

Проект построен на принципах SOLID и паттерне Repository. Бизнес-логика отделена от работы с базой данных, что позволяет использовать разные реализации репозитория без изменения `TaskService`.

Приложение поддерживает контейнеризацию с помощью Docker и Docker Compose.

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

## Примеры запросов

### Создание задачи

POST /tasks

```json
{
    "title": "Изучить FastAPI",
    "description": "Разобраться с REST API",
    "completed": false
}
```
Ответ — 201 Created:
```json
{
    "id": 1,
    "title": "Изучить FastAPI",
    "description": "Разобраться с REST API",
    "completed": false
}
```

### Обновление задачи

PUT /tasks/1

```json
{
    "title": "Изучить FastAPI глубже",
    "description": "Разобраться с REST API и зависимостями"
}
```
Ответ — 200 OK:
```json
{
    "id": 1,
    "title": "Изучить FastAPI глубже",
    "description": "Разобраться с REST API и зависимостями",
    "completed": false
}
```

### Удаление задачи

DELETE /tasks/1

Ответ — `204 No Content`.

## Переменные окружения

Для подключения к PostgreSQL используются следующие переменные:

| Переменная | Назначение | Пример |
|---|---|---|
| DB_HOST | Адрес PostgreSQL | db |
| DB_PORT | Порт PostgreSQL | 5432 |
| DB_NAME | Название базы данных | task_manager |
| DB_USER | Пользователь PostgreSQL | task_user |
| DB_PASSWORD | Пароль PostgreSQL | your_password |

Настройки хранятся в файле `.env`.

Для создания конфигурации используется шаблон `.env.example`.

## Архитектура

Проект разделён на несколько уровней:

- **API** — обработка HTTP-запросов, валидация данных и формирование ответов.
- **TaskService** — бизнес-логика приложения.
- **TaskRepository** — интерфейс взаимодействия с хранилищем данных (`Protocol`).
- **PostgresTaskRepository** — реализация работы с PostgreSQL.
- **Dependencies** — создание и внедрение зависимостей через FastAPI.
- **Exception Handlers** — обработка исключений приложения и преобразование их в HTTP-ответы.

Такое разделение позволяет изолировать бизнес-логику от конкретной базы данных и упрощает тестирование приложения.

Для тестирования API используется `FakeRepository`, поэтому тесты не зависят от реальной базы данных.

## Структура проекта
.
├── compose.yaml
├── dockerfile
├── logger.py
├── my_exception/
│   ├── __init__.py
│   └── task_exception.py
├── README.md
├── requirements.txt
├── task_manager/
│   ├── __init__.py
│   ├── api.py
│   ├── dependencies.py
│   ├── postgres_repository.py
│   ├── task.py
│   ├── task_repository.py
│   └── task_service.py
└── tests/
    ├── __init__.py
    ├── conftest.py
    ├── constants_for_fake.py
    ├── test_api.py
    ├── test_postgres_repository.py
    ├── test_task.py
    └── test_task_service.py

## Технологии

- **Python 3.13** — основной язык разработки.
- **FastAPI** — создание REST API.
- **Pydantic** — валидация входных и выходных данных.
- **PostgreSQL** — хранение данных.
- **psycopg** — взаимодействие с PostgreSQL.
- **Docker** — контейнеризация приложения.
- **Docker Compose** — запуск API и базы данных.
- **pytest** — автоматическое тестирование.
- **mypy** — статическая проверка типов.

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
   Открыть .env и заменить your_password на свой пароль PostgreSQL.

4. Запустить приложение:

   ```bash
   docker compose up -d --build
   ```

Проверить работоспособность API можно через endpoint:

GET http://localhost:8000/health

При успешном запуске API вернёт ответ со статусом 200 OK.

После запуска API будет доступно по адресу:

[http://localhost:8000](http://localhost:8000)

Интерактивная документация Swagger:

[http://localhost:8000/docs](http://localhost:8000/docs)

### Остановка приложения

```bash
docker compose down
```

Данные PostgreSQL сохраняются в Docker volume и не удаляются при обычной остановке контейнеров.

## База данных

Для хранения задач API использует PostgreSQL. Взаимодействие с базой данных реализовано через `PostgresTaskRepository` с использованием библиотеки `psycopg`.

Таблица `tasks` создаётся автоматически при запуске приложения, если она ещё не существует.

Параметры подключения передаются через переменные окружения.

## Тестирование

Для запуска тестов необходимо установить зависимости проекта:

```bash
pip install -r requirements.txt
```

Запуск тестов:

```bash
python -m pytest -v
```

Для проверки типов:

```bash
mypy .
```

Для тестирования API используется FakeRepository, поэтому API-тесты не зависят от реальной базы данных.

Тесты PostgresTaskRepository выполняются с использованием отдельной тестовой базы PostgreSQL.
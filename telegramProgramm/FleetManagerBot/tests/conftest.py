
from datetime import datetime, timezone

import pytest
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker
from sqlalchemy.pool import NullPool

from app.database.models.models_database import Driver, User
from app.dto.payment import CreatePaymentDTO
from setting.config import settings
from app.constants import constants as cnst


# 1. Создаём Engine для тестов.
# Он управляет подключениями к PostgreSQL.
@pytest.fixture
async def test_engine():
    test_engine = create_async_engine(
        settings.database_url.set(drivername="postgresql+asyncpg"),
        poolclass=NullPool
    )

    try:
        # Передаём Engine другим фикстурам.
        yield test_engine
    finally:
        # После завершения теста освобождаем ресурсы Engine.
        await test_engine.dispose()


# 2. Открываем одно соединение с БД.
# На этом соединении создаём внешнюю транзакцию.
@pytest.fixture
async def connection(test_engine):
    async with test_engine.connect() as connection:

        # Начинаем внешнюю транзакцию.
        transaction = await connection.begin()

        try:
            # Передаём соединение следующим фикстурам.
            yield connection
        finally:
            # Отменяем все изменения теста.
            await transaction.rollback()


# 3. Создаём фабрику сессий.
# Важно: сессии будут использовать connection из пункта 2.
@pytest.fixture
def test_session_factory(connection):
    return async_sessionmaker(
        bind=connection,
        autoflush=False,
        expire_on_commit=False,

        # Сессия будет использовать SAVEPOINT,
        # а не завершать внешнюю транзакцию.
        join_transaction_mode="create_savepoint"
    )


# 4. Создаём основную сессию для теста.
@pytest.fixture
async def session(test_session_factory):
    async with test_session_factory() as session:
        yield session


# 5. Создаём тестового водителя.
@pytest.fixture
async def driver(session):
    test_driver = Driver(
        full_name="Тестовый водитель"
    )

    session.add(test_driver)
    await session.flush()

    return test_driver

@pytest.fixture
async def admin(session):
    test_admin = User(
        telegram_id = 1324456,
        full_name = "Тестовый админ",
        role = cnst.UserRole.Admin
    )
    session.add(test_admin)
    await session.flush()
    return test_admin

@pytest.fixture
def create_payment_dto(driver):
    tmp_create_payment_dto = CreatePaymentDTO(
        driver_id=driver.id,
        amount=3000,
        payment_date=datetime(2026, 12, 9, tzinfo=timezone.utc)
    )
    return tmp_create_payment_dto

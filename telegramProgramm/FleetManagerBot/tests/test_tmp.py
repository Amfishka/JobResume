import pytest
from sqlalchemy import text

from setting.config import settings
from app.database.session import get_session

def test_env():
    assert settings.db_host =="localhost"
    assert settings.db_port ==5432
    assert settings.db_name =="fleet_manager"
    assert settings.db_user =="fleet_user"

def test_database_url():
    assert settings.database_url.drivername == "postgresql+psycopg"
    assert settings.database_url.host == "localhost"
    assert settings.database_url.port == 5432
    assert settings.database_url.database == "fleet_manager"
    assert settings.database_url.username == "fleet_user"


@pytest.fixture
async def session():
    async with get_session() as session:
        yield session


async def test_db_connect_async(session):
    result = await session.execute(text("SELECT 1"))
    assert result.scalar_one_or_none() == 1



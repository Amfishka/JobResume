from setting.config import settings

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
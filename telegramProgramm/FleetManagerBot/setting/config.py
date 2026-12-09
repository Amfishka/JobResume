import os

from pydantic_settings import BaseSettings, SettingsConfigDict
from sqlalchemy import URL

class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=os.getenv("ENV_FILE", "setting/.env"),
        env_file_encoding="utf-8"
    )
    db_host: str
    db_port: int
    db_name: str
    db_user: str
    db_password: str
    tlg_token: str

    @property
    def database_url(self) -> URL:
        return URL.create(
            drivername="postgresql+psycopg",
            username=self.db_user,
            password=self.db_password,
            host=self.db_host,
            port=self.db_port,
            database=self.db_name
        )

settings = Settings() # type: ignore[call-arg]
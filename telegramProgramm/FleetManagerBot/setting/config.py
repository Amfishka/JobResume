from pydantic_settings import BaseSettings, SettingsConfigDict
from sqlalchemy import URL
from pydantic import computed_field

class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file="setting/.env",
        env_file_encoding="utf-8"
    )
    db_host: str
    db_port: int
    db_name: str
    db_user: str
    db_password: str
    tlg_token: str

    @computed_field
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

settings = Settings()
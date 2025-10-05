from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict


DOTENV = Path(__file__).resolve().parent.parent.parent / ".env"

class Config(BaseSettings):
    DB_URL: str
    SECRET_KEY: str
    ALGORITHM: str

    model_config = SettingsConfigDict(env_file=DOTENV)


config = Config()

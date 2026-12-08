from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

BACKEND_DIR = Path(__file__).resolve().parent.parent
PROJECT_DIR = BACKEND_DIR.parent


class Settings(BaseSettings):
    """Configurações lidas do arquivo backend/.env (ou de variáveis de ambiente)."""

    model_config = SettingsConfigDict(
        env_file=BACKEND_DIR / ".env",
        env_file_encoding="utf-8",
        extra="ignore",  # ignora outras variáveis que já existam no seu .env
    )

    # MongoDB
    mongo_uri: str = "mongodb://localhost:27017"
    mongo_db: str = "mecauto"
    mongo_collection: str = "diagnosticos"
    mongo_timeout_ms: int = 3000

    # Prolog
    swipl_path: str = "swipl"
    prolog_file: Path = PROJECT_DIR / "prolog" / "diagnostico.pl"
    prolog_timeout: float = 5.0

    # Front-end
    frontend_dir: Path = PROJECT_DIR / "frontend"
    # origens liberadas no CORS, separadas por vírgula (Live Server usa a porta 5500)
    cors_origins: str = "http://127.0.0.1:5500,http://localhost:5500"

    @property
    def cors_origins_lista(self) -> list[str]:
        return [o.strip() for o in self.cors_origins.split(",") if o.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()

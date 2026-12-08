from functools import lru_cache

from pymongo import MongoClient
from pymongo.collection import Collection

from config.settings import get_settings


@lru_cache
def get_client() -> MongoClient:
    """Cria o cliente uma única vez. A conexão de verdade só acontece na primeira operação."""
    settings = get_settings()
    return MongoClient(
        settings.mongo_uri,
        serverSelectionTimeoutMS=settings.mongo_timeout_ms,
    )


def get_collection() -> Collection:
    """Coleção de diagnósticos. Também é usada como dependência do FastAPI (e trocada nos testes)."""
    settings = get_settings()
    return get_client()[settings.mongo_db][settings.mongo_collection]


def fechar_conexao() -> None:
    if get_client.cache_info().currsize:
        get_client().close()
        get_client.cache_clear()

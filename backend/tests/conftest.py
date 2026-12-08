import mongomock
import pytest
from fastapi.testclient import TestClient

from database.mongo import get_collection
from main import app


@pytest.fixture
def colecao():
    """MongoDB falso em memória: os testes não precisam de um servidor Mongo rodando."""
    return mongomock.MongoClient()["mecauto_teste"]["diagnosticos"]


@pytest.fixture
def client(colecao):
    app.dependency_overrides[get_collection] = lambda: colecao
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()


@pytest.fixture
def payload_valido():
    return {
        "carro": "Gol 1.0",
        "ano": 2015,
        "sintomas": ["painel_fraco", "arranque_nao_gira"],
    }

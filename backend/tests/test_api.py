"""Testes da rota POST /diagnostico (Pydantic -> Prolog -> Mongo -> resposta)."""
import shutil

import pytest
from pymongo.errors import ServerSelectionTimeoutError

from schemas.models import Diagnostico

precisa_swipl = pytest.mark.skipif(shutil.which("swipl") is None, reason="swipl não está instalado")


@precisa_swipl
def test_fluxo_completo(client, colecao, payload_valido):
    resposta = client.post("/diagnostico", json=payload_valido)

    assert resposta.status_code == 200
    corpo = resposta.json()
    assert corpo["carro"] == "Gol 1.0"
    assert corpo["ano"] == 2015
    assert [d["defeito"] for d in corpo["diagnosticos"]] == ["bateria_descarregada"]
    assert set(corpo["diagnosticos"][0]) == {"defeito", "descricao", "solucao"}

    # gravou no Mongo e devolveu o id do registro
    assert colecao.count_documents({}) == 1
    salvo = colecao.find_one()
    assert corpo["id"] == str(salvo["_id"])
    assert salvo["carro"] == "Gol 1.0"
    assert salvo["sintomas"] == ["painel_fraco", "arranque_nao_gira"]
    assert salvo["diagnosticos"][0]["defeito"] == "bateria_descarregada"
    assert salvo["criado_em"] is not None


@precisa_swipl
def test_sem_defeito_identificado(client, colecao):
    resposta = client.post("/diagnostico", json={"carro": "Uno", "ano": 2010, "sintomas": ["motor_engasga"]})
    assert resposta.status_code == 200
    assert [d["defeito"] for d in resposta.json()["diagnosticos"]] == ["nao_identificado"]
    assert colecao.count_documents({}) == 1


@precisa_swipl
def test_dados_sao_limpos_antes_de_gravar(client, colecao):
    payload = {"carro": "  Gol 1.0 ", "ano": "2015", "sintomas": ["painel_fraco", "painel_fraco", "arranque_nao_gira"]}
    assert client.post("/diagnostico", json=payload).status_code == 200
    salvo = colecao.find_one()
    assert salvo["carro"] == "Gol 1.0"
    assert salvo["ano"] == 2015
    assert salvo["sintomas"] == ["painel_fraco", "arranque_nao_gira"]


@pytest.mark.parametrize(
    "mudanca, mensagem_esperada",
    [
        ({"carro": "   "}, "Informe o modelo do carro."),
        ({"carro": "x" * 61}, "Informe o modelo do carro (até 60 caracteres)."),
        ({"ano": 1800}, "Informe um ano válido, entre 1950 e"),
        ({"ano": "abc"}, "Informe um ano válido, entre 1950 e"),
        ({"sintomas": []}, "Selecione ao menos um sintoma válido."),
        ({"sintomas": ["abc"]}, "Selecione ao menos um sintoma válido."),
        ({"sintomas": ["painel_fraco", "painel_normal"]}, "Painel fraco e painel normal não podem ser informados juntos."),
        ({"sintomas": ["arranque_gira", "arranque_nao_gira"]}, "Arranque gira e arranque não gira não podem ser informados juntos."),
    ],
)
def test_dados_invalidos_dao_422_com_mensagem_em_portugues(client, colecao, payload_valido, mudanca, mensagem_esperada):
    payload = {**payload_valido, **mudanca}
    resposta = client.post("/diagnostico", json=payload)

    assert resposta.status_code == 422
    corpo = resposta.json()
    assert corpo["mensagem"].startswith(mensagem_esperada)
    assert "Value error" not in corpo["mensagem"]
    assert corpo["detail"]  # formato padrão do FastAPI continua disponível
    assert colecao.count_documents({}) == 0


def test_campo_ausente_da_422(client):
    resposta = client.post("/diagnostico", json={"carro": "Gol 1.0"})
    assert resposta.status_code == 422
    assert resposta.json()["mensagem"]


def test_json_quebrado_da_422(client):
    resposta = client.post("/diagnostico", content="{isso nao e json", headers={"Content-Type": "application/json"})
    assert resposta.status_code == 422
    assert resposta.json()["mensagem"]


def test_falha_no_prolog_da_500_e_nao_grava(client, colecao, payload_valido, monkeypatch):
    from services.prolog_service import PrologError

    def quebrado(_):
        raise PrologError("falhou")

    monkeypatch.setattr("routes.diagnostico.consultar_prolog", quebrado)
    resposta = client.post("/diagnostico", json=payload_valido)

    assert resposta.status_code == 500
    assert "base de conhecimento" in resposta.json()["detail"]
    assert colecao.count_documents({}) == 0


def test_mongo_fora_do_ar_ainda_devolve_o_diagnostico(client, payload_valido, monkeypatch):
    def prolog_falso(_):
        return [Diagnostico(defeito="bateria_descarregada", descricao="d", solucao="s")]

    def mongo_quebrado(*_args, **_kwargs):
        raise ServerSelectionTimeoutError("mongo fora do ar")

    monkeypatch.setattr("routes.diagnostico.consultar_prolog", prolog_falso)
    monkeypatch.setattr("routes.diagnostico.salvar_diagnostico", mongo_quebrado)

    resposta = client.post("/diagnostico", json=payload_valido)

    assert resposta.status_code == 200
    corpo = resposta.json()
    assert corpo["id"] is None
    assert corpo["diagnosticos"][0]["defeito"] == "bateria_descarregada"


def test_cors_libera_o_live_server(client):
    resposta = client.options(
        "/diagnostico",
        headers={
            "Origin": "http://127.0.0.1:5500",
            "Access-Control-Request-Method": "POST",
            "Access-Control-Request-Headers": "content-type",
        },
    )
    assert resposta.status_code == 200
    assert resposta.headers["access-control-allow-origin"] == "http://127.0.0.1:5500"

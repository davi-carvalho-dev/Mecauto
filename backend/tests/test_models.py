import pytest
from pydantic import ValidationError

from schemas.models import ModeloEntrada, SintomasProlog


def criar(**mudancas):
    dados = {"carro": "Gol 1.0", "ano": 2015, "sintomas": ["painel_fraco"]}
    dados.update(mudancas)
    return ModeloEntrada(**dados)


def test_entrada_valida():
    m = criar(sintomas=["painel_fraco", "arranque_nao_gira"])
    assert m.carro == "Gol 1.0"
    assert m.ano == 2015
    assert m.sintomas == [SintomasProlog.painel_fraco, SintomasProlog.arranque_nao_gira]


def test_carro_tem_espacos_removidos():
    assert criar(carro="  Gol 1.0  ").carro == "Gol 1.0"


@pytest.mark.parametrize("carro", ["", "   ", "a"])
def test_carro_vazio_ou_curto_e_rejeitado(carro):
    with pytest.raises(ValidationError):
        criar(carro=carro)


def test_carro_muito_longo_e_rejeitado():
    with pytest.raises(ValidationError):
        criar(carro="x" * 61)


def test_ano_como_texto_e_convertido():
    assert criar(ano="2015").ano == 2015


@pytest.mark.parametrize("ano", [1900, 3000, "abc", None])
def test_ano_invalido_e_rejeitado(ano):
    with pytest.raises(ValidationError):
        criar(ano=ano)


def test_sintoma_inexistente_e_rejeitado():
    with pytest.raises(ValidationError):
        criar(sintomas=["abc"])


def test_lista_de_sintomas_vazia_e_rejeitada():
    with pytest.raises(ValidationError):
        criar(sintomas=[])


def test_sintomas_repetidos_sao_removidos_mantendo_a_ordem():
    m = criar(sintomas=["arranque_nao_gira", "painel_fraco", "arranque_nao_gira", "painel_fraco"])
    assert m.sintomas == [SintomasProlog.arranque_nao_gira, SintomasProlog.painel_fraco]


@pytest.mark.parametrize(
    "sintomas, trecho_da_mensagem",
    [
        (["painel_fraco", "painel_normal"], "Painel fraco e painel normal"),
        (["arranque_gira", "arranque_nao_gira"], "Arranque gira e arranque não gira"),
        (["painel_normal", "motor_engasga", "painel_fraco"], "Painel fraco e painel normal"),
    ],
)
def test_sintomas_conflitantes_sao_rejeitados(sintomas, trecho_da_mensagem):
    with pytest.raises(ValidationError) as erro:
        criar(sintomas=sintomas)
    assert trecho_da_mensagem in str(erro.value)


@pytest.mark.parametrize(
    "sintomas",
    [
        ["painel_fraco", "arranque_nao_gira"],
        ["painel_normal", "arranque_gira"],
        ["painel_fraco"],
    ],
)
def test_combinacoes_sem_conflito_passam(sintomas):
    assert criar(sintomas=sintomas)

"""Testes com o SWI-Prolog de verdade. Se o swipl não estiver instalado, são pulados."""
import shutil
from concurrent.futures import ThreadPoolExecutor

import pytest

from schemas.models import SintomasProlog
from services.prolog_service import PrologError, consultar_prolog, verificar_prolog

pytestmark = pytest.mark.skipif(shutil.which("swipl") is None, reason="swipl não está instalado")


def defeitos(sintomas):
    return [d.defeito for d in consultar_prolog(sintomas)]


def test_ambiente_prolog_ok():
    assert verificar_prolog() is None


# um caso para cada um dos 10 defeitos da base de conhecimento
@pytest.mark.parametrize(
    "sintomas, esperado",
    [
        (["painel_fraco", "arranque_nao_gira"], "bateria_descarregada"),
        (["painel_normal", "arranque_nao_gira"], "motor_arranque"),
        (["arranque_gira", "motor_nao_pega", "sem_combustivel_no_motor"], "bomba_combustivel"),
        (["arranque_gira", "motor_engasga", "cheiro_combustivel"], "velas_ou_bobina"),
        (["bateria_descarrega_frequentemente", "painel_normal"], "alternador"),
        (["temperatura_alta", "luz_temperatura_acesa"], "arrefecimento"),
        (["luz_oleo_acesa", "nivel_oleo_baixo"], "oleo_baixo"),
        (["barulho_ao_frear", "ruido_metalico"], "pastilhas_freio"),
        (["pneu_visivelmente_murcho", "perda_pressao_pneu"], "pneu_murcho"),
        (["perda_potencia", "aumento_consumo"], "filtro_ar_sujo"),
    ],
)
def test_cada_defeito_e_diagnosticado(sintomas, esperado):
    assert defeitos(sintomas) == [esperado]


def test_devolve_descricao_e_solucao():
    d = consultar_prolog(["painel_fraco", "arranque_nao_gira"])[0]
    assert "bateria" in d.descricao.lower()
    assert "bateria" in d.solucao.lower()


def test_varios_defeitos_ao_mesmo_tempo():
    # o resultado/3 original devolvia só o primeiro; agora vêm todos
    resultado = defeitos(["painel_normal", "arranque_nao_gira", "bateria_descarrega_frequentemente"])
    assert resultado == ["motor_arranque", "alternador"]


def test_sem_correspondencia_devolve_nao_identificado():
    assert defeitos(["motor_engasga"]) == ["nao_identificado"]


def test_aceita_o_enum_e_texto():
    assert defeitos([SintomasProlog.painel_fraco, SintomasProlog.arranque_nao_gira]) == ["bateria_descarregada"]


def test_sintoma_fora_da_lista_e_barrado_antes_do_prolog():
    with pytest.raises(ValueError):
        consultar_prolog(["painel_fraco, halt"])


def test_lista_vazia_e_erro():
    with pytest.raises(PrologError):
        consultar_prolog([])


def test_consultas_simultaneas_nao_misturam_sintomas():
    """Cada consulta usa um processo próprio: sintomas de um usuário não vazam para outro."""
    casos = [
        (["painel_fraco", "arranque_nao_gira"], "bateria_descarregada"),
        (["luz_oleo_acesa", "nivel_oleo_baixo"], "oleo_baixo"),
        (["barulho_ao_frear", "ruido_metalico"], "pastilhas_freio"),
        (["perda_potencia", "aumento_consumo"], "filtro_ar_sujo"),
    ] * 5

    with ThreadPoolExecutor(max_workers=8) as pool:
        resultados = list(pool.map(lambda c: defeitos(c[0]), casos))

    assert resultados == [[esperado] for _, esperado in casos]


def test_swipl_inexistente_vira_prolog_error(monkeypatch):
    from config.settings import get_settings

    monkeypatch.setattr(get_settings(), "swipl_path", "swipl-que-nao-existe")
    with pytest.raises(PrologError):
        consultar_prolog(["painel_fraco"])

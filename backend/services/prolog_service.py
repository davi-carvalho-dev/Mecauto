import shutil
import subprocess
from collections.abc import Iterable

from config.settings import get_settings
from schemas.models import Diagnostico, SintomasProlog


class PrologError(Exception):
    """Qualquer falha ao consultar o Prolog (swipl ausente, timeout, erro de execução...)."""


def verificar_prolog() -> str | None:
    """Devolve uma mensagem de problema, ou None se tudo estiver certo. Usada na subida da API."""
    settings = get_settings()
    if shutil.which(settings.swipl_path) is None:
        return (
            f"SWI-Prolog não encontrado ('{settings.swipl_path}'). "
            "Instale o SWI-Prolog ou ajuste SWIPL_PATH no .env."
        )
    if not settings.prolog_file.is_file():
        return f"Arquivo Prolog não encontrado: {settings.prolog_file}"
    return None


def consultar_prolog(sintomas: Iterable[str]) -> list[Diagnostico]:
    """Envia os sintomas ao Prolog e devolve todos os diagnósticos encontrados.

    Cada chamada abre um processo `swipl` próprio e envia os sintomas pela entrada padrão
    (um por linha). Assim o estado dinâmico do Prolog nunca é compartilhado entre usuários,
    e o texto nunca é montado dentro de um comando.
    """
    settings = get_settings()

    # revalida: só entram nomes que existem no Enum (mesmo que alguém chame o serviço direto)
    nomes = [SintomasProlog(s).value for s in sintomas]
    if not nomes:
        raise PrologError("Nenhum sintoma informado.")

    comando = [
        settings.swipl_path,
        "-q",
        "-g", "main_api",
        "-t", "halt",
        str(settings.prolog_file),
    ]

    try:
        processo = subprocess.run(
            comando,
            input="\n".join(nomes) + "\n",
            capture_output=True,
            text=True,
            encoding="utf-8",
            timeout=settings.prolog_timeout,
            check=False,
        )
    except FileNotFoundError as erro:
        raise PrologError(f"SWI-Prolog não encontrado ('{settings.swipl_path}').") from erro
    except subprocess.TimeoutExpired as erro:
        raise PrologError("O Prolog demorou demais para responder.") from erro

    if processo.returncode != 0:
        raise PrologError(f"O Prolog terminou com erro ({processo.returncode}): {processo.stderr.strip()}")

    return _interpretar_saida(processo.stdout)


def _interpretar_saida(saida: str) -> list[Diagnostico]:
    diagnosticos = []
    for linha in saida.splitlines():
        if not linha.strip():
            continue
        partes = linha.split("\t", 2)
        if len(partes) != 3:
            raise PrologError(f"Resposta inesperada do Prolog: {linha!r}")
        defeito, descricao, solucao = partes
        diagnosticos.append(Diagnostico(defeito=defeito, descricao=descricao, solucao=solucao))

    if not diagnosticos:
        raise PrologError("O Prolog não devolveu nenhum resultado.")
    return diagnosticos

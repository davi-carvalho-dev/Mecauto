import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.encoders import jsonable_encoder
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles

from config.settings import get_settings
from database.mongo import fechar_conexao
from routes import diagnostico
from schemas.models import ANO_MAXIMO, ANO_MINIMO
from services.prolog_service import verificar_prolog

logger = logging.getLogger("mecauto")
settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI):
    problema = verificar_prolog()
    if problema:
        logger.warning("ATENÇÃO: %s", problema)
    yield
    fechar_conexao()


app = FastAPI(
    title="MECAUTO API",
    description="Diagnóstico de falhas de carro: Pydantic valida, Prolog decide, MongoDB registra.",
    version="1.0.0",
    lifespan=lifespan,
)

def _mensagem_amigavel(erro: dict) -> str:
    """Transforma um erro do Pydantic em uma frase em português para mostrar ao usuário."""
    if erro["type"] == "value_error":  # mensagens nossas (ModeloEntrada), já em português
        return erro["msg"].removeprefix("Value error, ")

    campo = erro["loc"][1] if len(erro["loc"]) > 1 else None
    if campo == "ano":
        return f"Informe um ano válido, entre {ANO_MINIMO} e {ANO_MAXIMO}."
    if campo == "carro":
        return "Informe o modelo do carro (até 60 caracteres)."
    if campo == "sintomas":
        return "Selecione ao menos um sintoma válido."
    return "Dados inválidos. Confira os campos e tente novamente."


@app.exception_handler(RequestValidationError)
async def tratar_erro_de_validacao(request: Request, exc: RequestValidationError):
    """422 com `mensagem` (pronta para exibir) e `detail` (formato padrão do FastAPI)."""
    erros = exc.errors()
    mensagens = list(dict.fromkeys(_mensagem_amigavel(e) for e in erros))
    return JSONResponse(
        status_code=422,
        content={
            "mensagem": mensagens[0] if mensagens else "Dados inválidos.",
            "mensagens": mensagens,
            "detail": jsonable_encoder(erros),
        },
    )


# Libera o front caso ele rode em outra porta (ex.: Live Server na 5500)
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_lista,
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)

app.include_router(diagnostico.router)

# Atalho para abrir a página inicial em http://127.0.0.1:8000/frontend/.
# O arquivo inicial do projeto se chama inicio.html, não index.html.
@app.get("/frontend", include_in_schema=False)
@app.get("/frontend/", include_in_schema=False)
def abrir_frontend():
    return RedirectResponse(url="/frontend/inicio.html")

# Os caminhos relativos /frontend/css/..., /frontend/js/... do HTML
# funcionam tanto servido pelo FastAPI quanto pelo Live Server.
if settings.frontend_dir.is_dir():
    app.mount("/frontend", StaticFiles(directory=settings.frontend_dir), name="frontend")

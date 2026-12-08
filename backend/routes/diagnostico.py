import logging

from fastapi import APIRouter, Depends, HTTPException
from pymongo.collection import Collection
from pymongo.errors import PyMongoError

from database.mongo import get_collection
from schemas.models import ModeloEntrada, RespostaDiagnostico
from services.historico_service import salvar_diagnostico
from services.prolog_service import PrologError, consultar_prolog

logger = logging.getLogger("mecauto")

router = APIRouter(tags=["Diagnóstico"])


@router.post("/diagnostico", response_model=RespostaDiagnostico)
def diagnosticar(
    entrada: ModeloEntrada,  # 1) o Pydantic valida aqui; se falhar, o FastAPI responde 422 sozinho
    colecao: Collection = Depends(get_collection),
) -> RespostaDiagnostico:
    # 2) Prolog (o "cérebro")
    try:
        diagnosticos = consultar_prolog(entrada.sintomas)
    except PrologError:
        logger.exception("Falha ao consultar o Prolog")
        raise HTTPException(
            status_code=500,
            detail="Não foi possível consultar a base de conhecimento. Tente novamente.",
        )

    # 3) MongoDB: se falhar, o usuário ainda recebe o diagnóstico (id fica None)
    id_registro = None
    try:
        id_registro = salvar_diagnostico(colecao, entrada, diagnosticos)
    except PyMongoError:
        logger.exception("Falha ao gravar no MongoDB; devolvendo o diagnóstico sem id")

    # 4) resposta para o front
    return RespostaDiagnostico(
        id=id_registro,
        carro=entrada.carro,
        ano=entrada.ano,
        diagnosticos=diagnosticos,
    )

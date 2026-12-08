from datetime import datetime, timezone

from pymongo.collection import Collection

from schemas.models import Diagnostico, ModeloEntrada


def salvar_diagnostico(
    colecao: Collection,
    entrada: ModeloEntrada,
    diagnosticos: list[Diagnostico],
) -> str:
    """Grava a consulta no MongoDB e devolve o id do documento como texto.

    O _id do Mongo é um ObjectId e não vira JSON sozinho, por isso o str().
    Pode levantar PyMongoError se o banco estiver fora do ar.
    """
    documento = {
        "carro": entrada.carro,
        "ano": entrada.ano,
        "sintomas": [s.value for s in entrada.sintomas],
        "diagnosticos": [d.model_dump() for d in diagnosticos],
        "criado_em": datetime.now(timezone.utc),
    }
    resultado = colecao.insert_one(documento)
    return str(resultado.inserted_id)

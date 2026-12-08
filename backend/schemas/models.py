from datetime import date
from enum import StrEnum, auto
from typing import Self

from pydantic import BaseModel, Field, field_validator, model_validator


class SintomasProlog(StrEnum):
    """Lista oficial de sintomas. Os nomes precisam ser idênticos aos do diagnostico.pl."""

    painel_fraco = auto()
    painel_normal = auto()
    arranque_gira = auto()
    arranque_nao_gira = auto()
    motor_nao_pega = auto()
    sem_combustivel_no_motor = auto()
    motor_engasga = auto()
    cheiro_combustivel = auto()
    bateria_descarrega_frequentemente = auto()
    temperatura_alta = auto()
    luz_temperatura_acesa = auto()
    luz_oleo_acesa = auto()
    nivel_oleo_baixo = auto()
    barulho_ao_frear = auto()
    ruido_metalico = auto()
    pneu_visivelmente_murcho = auto()
    perda_pressao_pneu = auto()
    perda_potencia = auto()
    aumento_consumo = auto()


ANO_MINIMO = 1950
ANO_MAXIMO = date.today().year + 1


# ---------- Entrada (o que o front envia) ----------
class ModeloEntrada(BaseModel):
    carro: str = Field(max_length=60)
    ano: int = Field(ge=ANO_MINIMO, le=ANO_MAXIMO)
    sintomas: list[SintomasProlog] = Field(min_length=1)

    @field_validator("carro")
    @classmethod
    def carro_validator(cls, value: str) -> str:
        value = value.strip()
        if len(value) < 2:
            raise ValueError("Informe o modelo do carro.")
        return value

    @field_validator("sintomas")
    @classmethod
    def sintomas_validator(cls, value: list[SintomasProlog]) -> list[SintomasProlog]:
        # remove repetidos mantendo a ordem em que chegaram
        return list(dict.fromkeys(value))

    @model_validator(mode="after")
    def checar_conflitos(self) -> Self:
        sintomas = set(self.sintomas)

        if {SintomasProlog.painel_fraco, SintomasProlog.painel_normal} <= sintomas:
            raise ValueError("Painel fraco e painel normal não podem ser informados juntos.")

        if {SintomasProlog.arranque_gira, SintomasProlog.arranque_nao_gira} <= sintomas:
            raise ValueError("Arranque gira e arranque não gira não podem ser informados juntos.")

        return self


# ---------- Saída (o que o back devolve) ----------
class Diagnostico(BaseModel):
    defeito: str
    descricao: str
    solucao: str


class RespostaDiagnostico(BaseModel):
    # id fica None se o MongoDB estiver fora do ar (o diagnóstico é devolvido mesmo assim)
    id: str | None = None
    carro: str
    ano: int
    diagnosticos: list[Diagnostico]

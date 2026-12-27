"""
"Formatos" de dados da API relacionados à agenda (períodos ocupados).
"""

from datetime import date
from typing import Optional

from pydantic import BaseModel, field_validator


class PeriodoOcupadoCriacao(BaseModel):
    data_inicio: date
    data_fim: date
    motivo: Optional[str] = None

    @field_validator("data_fim")
    @classmethod
    def data_fim_nao_pode_ser_antes_da_inicio(cls, data_fim, info):
        data_inicio = info.data.get("data_inicio")
        if data_inicio and data_fim < data_inicio:
            raise ValueError("A data final não pode ser antes da data inicial.")
        return data_fim


class PeriodoOcupadoResposta(BaseModel):
    id: int
    data_inicio: date
    data_fim: date
    motivo: Optional[str] = None

    class Config:
        from_attributes = True

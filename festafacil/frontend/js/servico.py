
"""
"Formatos" de dados da API relacionados a serviço (o que o fornecedor oferece).
"""

from typing import Optional

from pydantic import BaseModel


class ServicoCriacao(BaseModel):
    titulo: str
    descricao: Optional[str] = None
    preco: Optional[float] = None


class ServicoAtualizacao(BaseModel):
    titulo: Optional[str] = None
    descricao: Optional[str] = None
    preco: Optional[float] = None


class ServicoResposta(BaseModel):
    id: int
    titulo: str
    descricao: Optional[str] = None
    preco: Optional[float] = None

    class Config:
        from_attributes = True
"""
"Formatos" de dados da API pública (o que o cliente vê, sem precisar
estar logado). Mostra só o que é seguro mostrar publicamente.
"""

from typing import Optional

from pydantic import BaseModel

from schemas.agenda import PeriodoOcupadoResposta
from schemas.servico import ServicoResposta


class CategoriaResposta(BaseModel):
    id: int
    nome: str

    class Config:
        from_attributes = True


class FornecedorResumoPublico(BaseModel):
    """Usado na listagem (cards da home) — sem muito detalhe."""

    id: int
    nome: str
    cidade: Optional[str] = None
    plano: str
    categorias: list[CategoriaResposta] = []

    class Config:
        from_attributes = True


class FornecedorPerfilPublico(BaseModel):
    """Usado na página individual do fornecedor — com tudo."""

    id: int
    nome: str
    cidade: Optional[str] = None
    descricao: Optional[str] = None
    telefone: str
    plano: str
    categorias: list[CategoriaResposta] = []
    servicos: list[ServicoResposta] = []
    periodos_ocupados: list[PeriodoOcupadoResposta] = []

    class Config:
        from_attributes = True
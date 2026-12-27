
"""
"Formatos" de dados que entram e saem da API relacionados a fornecedor.
Isso é diferente do model (que é a tabela do banco): aqui a gente
decide o que a pessoa manda e o que a gente devolve pra ela.
"""

from typing import Optional

from schemas.publico import CategoriaResposta

from pydantic import BaseModel, EmailStr


class FornecedorCadastro(BaseModel):
    nome: str
    email: EmailStr
    senha: str
    telefone: str
    cidade: Optional[str] = None
    descricao: Optional[str] = None


class FornecedorLogin(BaseModel):
    email: EmailStr
    senha: str

class FornecedorAtualizacao(BaseModel):
    """Usado quando o fornecedor edita o próprio perfil no painel.
    Todos os campos são opcionais: só muda o que ela mandar."""

    nome: Optional[str] = None
    telefone: Optional[str] = None
    cidade: Optional[str] = None
    descricao: Optional[str] = None


class FornecedorResposta(BaseModel):
    """O que devolvemos depois do cadastro — nunca a senha, nem o hash dela."""

    id: int
    nome: str
    email: EmailStr
    aprovado: bool

    class Config:
        from_attributes = True  # permite montar a partir do model do SQLAlchemy


class FornecedorPerfilCompleto(BaseModel):
    """O que a própria fornecedora vê no painel dela — tudo que ela
    pode editar, mais o que é só informativo (plano, categorias, status
    de aprovação). Ainda assim nunca a senha/hash."""

    id: int
    nome: str
    email: EmailStr
    telefone: str
    cidade: Optional[str] = None
    descricao: Optional[str] = None
    plano: str
    aprovado: bool
    categorias: list[CategoriaResposta] = []

    class Config:
        from_attributes = True
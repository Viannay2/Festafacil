# Arquivo inicial do projeto FestaFácil



"""
Rotas públicas: o que o cliente vê sem precisar de login.

Regra de segurança importante: só mostramos fornecedor com
`aprovado=True`. Um cadastro recém-feito, ainda não aprovado por
Armindo, não aparece aqui de jeito nenhum — nem na listagem, nem
mesmo se alguém adivinhar o id dele direto na URL.
"""

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from database import get_db
from models.categoria import Categoria
from models.fornecedor import Fornecedor
from schemas.publico import CategoriaResposta, FornecedorPerfilPublico, FornecedorResumoPublico

router = APIRouter(prefix="/publico", tags=["publico"])


@router.get("/categorias", response_model=list[CategoriaResposta])
def listar_categorias(db: Session = Depends(get_db)):
    return db.query(Categoria).order_by(Categoria.nome).all()


@router.get("/fornecedores", response_model=list[FornecedorResumoPublico])
def listar_fornecedores(
    categoria_id: int | None = Query(default=None),
    db: Session = Depends(get_db),
):
    consulta = db.query(Fornecedor).filter(Fornecedor.aprovado.is_(True))

    if categoria_id is not None:
        consulta = consulta.filter(Fornecedor.categorias.any(Categoria.id == categoria_id))

    # fornecedores do plano "destaque" aparecem primeiro
    consulta = consulta.order_by((Fornecedor.plano == "destaque").desc(), Fornecedor.nome)

    return consulta.all()


@router.get("/fornecedores/{fornecedor_id}", response_model=FornecedorPerfilPublico)
def ver_fornecedor(fornecedor_id: int, db: Session = Depends(get_db)):
    fornecedor = (
        db.query(Fornecedor)
        .filter(Fornecedor.id == fornecedor_id, Fornecedor.aprovado.is_(True))
        .first()
    )
    if not fornecedor:
        raise HTTPException(status_code=404, detail="Fornecedor não encontrado.")
    return fornecedor
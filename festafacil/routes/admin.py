


"""
Rotas de administração: só o Armindo usa (aprovar/reprovar fornecedor).

Por enquanto não existe um "usuário admin" separado — é simples demais
pra isso ainda, já que só você vai usar. A proteção é uma chave secreta
enviada num cabeçalho da requisição (X-Admin-Key).
"""

import os

from fastapi import APIRouter, Depends, Header, HTTPException
from sqlalchemy.orm import Session

from database import get_db
from models.fornecedor import Fornecedor
from schemas.fornecedor import FornecedorPerfilCompleto, FornecedorResposta

router = APIRouter(prefix="/admin", tags=["admin"])

# Igual a SECRET_KEY do auth.py: vem de variável de ambiente no Render.
# O valor fixo aqui só serve pra testar no seu computador.
ADMIN_KEY = os.environ.get("ADMIN_KEY", "chave-so-para-testes-no-seu-computador")

router = APIRouter(prefix="/admin", tags=["admin"])

# ATENÇÃO: igual a SECRET_KEY do auth.py, isso tem que vir de uma
# variável de ambiente antes de publicar de verdade — nunca deixar
# escrito no código.
ADMIN_KEY = "troque-essa-chave-de-admin-tambem"


def verificar_admin(x_admin_key: str = Header(...)):
    if x_admin_key != ADMIN_KEY:
        raise HTTPException(status_code=401, detail="Chave de admin inválida.")


@router.get(
    "/fornecedores/pendentes",
    response_model=list[FornecedorPerfilCompleto],
    dependencies=[Depends(verificar_admin)],
)
def listar_pendentes(db: Session = Depends(get_db)):
    return db.query(Fornecedor).filter(Fornecedor.aprovado.is_(False)).all()


@router.post(
    "/fornecedores/{fornecedor_id}/aprovar",
    response_model=FornecedorResposta,
    dependencies=[Depends(verificar_admin)],
)
def aprovar_fornecedor(fornecedor_id: int, db: Session = Depends(get_db)):
    fornecedor = db.query(Fornecedor).filter(Fornecedor.id == fornecedor_id).first()
    if not fornecedor:
        raise HTTPException(status_code=404, detail="Fornecedor não encontrado.")

    fornecedor.aprovado = True
    db.commit()
    db.refresh(fornecedor)
    return fornecedor


@router.post(
    "/fornecedores/{fornecedor_id}/reprovar",
    response_model=FornecedorResposta,
    dependencies=[Depends(verificar_admin)],
)
def reprovar_fornecedor(fornecedor_id: int, db: Session = Depends(get_db)):
    """Tira a aprovação de um fornecedor (ex: se ele quebrar alguma regra depois)."""
    fornecedor = db.query(Fornecedor).filter(Fornecedor.id == fornecedor_id).first()
    if not fornecedor:
        raise HTTPException(status_code=404, detail="Fornecedor não encontrado.")

    fornecedor.aprovado = False
    db.commit()
    db.refresh(fornecedor)
    return fornecedor

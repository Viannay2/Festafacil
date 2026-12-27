"""
Painel do fornecedor: ver e editar o próprio perfil.

Toda rota aqui exige login (o parâmetro `fornecedor` vem do token,
via get_fornecedor_atual) — ninguém mexe no perfil de outra pessoa.
"""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from database import get_db
from models.fornecedor import Fornecedor
from models.agenda import PeriodoOcupado
from models.servico import Servico
from routes.auth import get_fornecedor_atual
from schemas.agenda import PeriodoOcupadoCriacao, PeriodoOcupadoResposta
from schemas.fornecedor import FornecedorAtualizacao, FornecedorPerfilCompleto
from schemas.servico import ServicoAtualizacao, ServicoCriacao, ServicoResposta, ServicoCriacao, ServicoResposta

router = APIRouter(prefix="/fornecedores", tags=["fornecedores"])


def _buscar_servico_do_fornecedor(servico_id: int, fornecedor: Fornecedor, db: Session) -> Servico:
    """Busca um serviço garantindo que ele é do fornecedor logado.
    Se for de outra pessoa (ou não existir), trata como "não encontrado"
    — nunca revela que o serviço existe mas é de outro dono."""
    servico = (
        db.query(Servico)
        .filter(Servico.id == servico_id, Servico.fornecedor_id == fornecedor.id)
        .first()
    )
    if not servico:
        raise HTTPException(status_code=404, detail="Serviço não encontrado.")
    return servico


@router.get("/me", response_model=FornecedorPerfilCompleto)
def meu_perfil(fornecedor: Fornecedor = Depends(get_fornecedor_atual)):
    return fornecedor


@router.put("/me", response_model=FornecedorPerfilCompleto)
def atualizar_perfil(dados: FornecedorAtualizacao,
    fornecedor: Fornecedor = Depends(get_fornecedor_atual),
    db: Session = Depends(get_db),
):
    # Só atualiza os campos que vieram preenchidos
    for campo, valor in dados.model_dump(exclude_unset=True).items():
        setattr(fornecedor, campo, valor)

    db.commit()
    db.refresh(fornecedor)
    return fornecedor


@router.get("/me/servicos", response_model=list[ServicoResposta])
def listar_meus_servicos(
    fornecedor: Fornecedor = Depends(get_fornecedor_atual),
    db: Session = Depends(get_db),
):
    return db.query(Servico).filter(Servico.fornecedor_id == fornecedor.id).all()


@router.post("/me/servicos", response_model=ServicoResposta)
def criar_servico(
    dados: ServicoCriacao,
    fornecedor: Fornecedor = Depends(get_fornecedor_atual),
    db: Session = Depends(get_db),
):
    servico = Servico(fornecedor_id=fornecedor.id, **dados.model_dump())
    db.add(servico)
    db.commit()
    db.refresh(servico)
    return servico


@router.put("/me/servicos/{servico_id}", response_model=ServicoResposta)
def atualizar_servico(
    servico_id: int,
    dados: ServicoAtualizacao,
    fornecedor: Fornecedor = Depends(get_fornecedor_atual),
    db: Session = Depends(get_db),
):
    servico = _buscar_servico_do_fornecedor(servico_id, fornecedor, db)

    for campo, valor in dados.model_dump(exclude_unset=True).items():
        setattr(servico, campo, valor)

    db.commit()
    db.refresh(servico)
    return servico


@router.delete("/me/servicos/{servico_id}", status_code=204)
def remover_servico(
    servico_id: int,
    fornecedor: Fornecedor = Depends(get_fornecedor_atual),
    db: Session = Depends(get_db),
):
    servico = _buscar_servico_do_fornecedor(servico_id, fornecedor, db)
    db.delete(servico)
    db.commit()


def _buscar_periodo_do_fornecedor(periodo_id: int, fornecedor: Fornecedor, db: Session) -> PeriodoOcupado:
    periodo = (
        db.query(PeriodoOcupado)
        .filter(PeriodoOcupado.id == periodo_id, PeriodoOcupado.fornecedor_id == fornecedor.id)
        .first()
    )
    if not periodo:
        raise HTTPException(status_code=404, detail="Período não encontrado.")
    return periodo


@router.get("/me/agenda", response_model=list[PeriodoOcupadoResposta])
def listar_minha_agenda(
    fornecedor: Fornecedor = Depends(get_fornecedor_atual),
    db: Session = Depends(get_db),
):
    return db.query(PeriodoOcupado).filter(PeriodoOcupado.fornecedor_id == fornecedor.id).all()


@router.post("/me/agenda", response_model=PeriodoOcupadoResposta)
def marcar_periodo_ocupado(
    dados: PeriodoOcupadoCriacao,
    fornecedor: Fornecedor = Depends(get_fornecedor_atual),
    db: Session = Depends(get_db),
):
    periodo = PeriodoOcupado(fornecedor_id=fornecedor.id, **dados.model_dump())
    db.add(periodo)
    db.commit()
    db.refresh(periodo)
    return periodo


@router.delete("/me/agenda/{periodo_id}", status_code=204)
def remover_periodo_ocupado(
    periodo_id: int,
    fornecedor: Fornecedor = Depends(get_fornecedor_atual),
    db: Session = Depends(get_db),
):
    periodo = _buscar_periodo_do_fornecedor(periodo_id, fornecedor, db)
    db.delete(periodo)
    db.commit()

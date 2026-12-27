# Arquivo inicial do projeto FestaFácil

"""
Model da tabela de fornecedores (as pessoas que oferecem serviço de festa).
"""

from sqlalchemy import Boolean, Column, ForeignKey, Integer, String, Table
from sqlalchemy.orm import relationship

from database import Base

# Tabela de associação: só existe pra ligar fornecedor <-> categoria.
# Um fornecedor pode estar em várias categorias, e uma categoria pode
# ter vários fornecedores (muitos-para-muitos).
fornecedor_categoria = Table(
    "fornecedor_categoria",
    Base.metadata,
    Column("fornecedor_id", Integer, ForeignKey("fornecedores.id"), primary_key=True),
    Column("categoria_id", Integer, ForeignKey("categorias.id"), primary_key=True),
)


class Fornecedor(Base):
    __tablename__ = "fornecedores"

    id = Column(Integer, primary_key=True, index=True)

    nome = Column(String(100), nullable=False)
    email = Column(String(120), unique=True, nullable=False)  # usado pra login
    senha_hash = Column(String(255), nullable=False)  # nunca guardamos senha pura

    telefone = Column(String(20), nullable=False)  # WhatsApp
    cidade = Column(String(80))
    descricao = Column(String(500))

    plano = Column(String(20), default="gratis", nullable=False)  # "gratis" ou "destaque"
    aprovado = Column(Boolean, default=False, nullable=False)  # só aparece público depois de aprovado

    # Lista das categorias que esse fornecedor atende (ex: Bolos, Decoração)
    categorias = relationship(
        "Categoria",
        secondary=fornecedor_categoria,
        backref="fornecedores",
    )

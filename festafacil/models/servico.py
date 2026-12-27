# Arquivo inicial do projeto FestaFácil

"""
Model da tabela de serviços (o que cada fornecedor oferece, com preço).

Um fornecedor pode ter vários serviços (ex: "Bolo simples" e "Bolo decorado"),
cada um com seu próprio preço.
"""

from sqlalchemy import Column, Float, ForeignKey, Integer, String
from sqlalchemy.orm import relationship

from database import Base


class Servico(Base):
    __tablename__ = "servicos"

    id = Column(Integer, primary_key=True, index=True)

    fornecedor_id = Column(Integer, ForeignKey("fornecedores.id"), nullable=False)

    titulo = Column(String(100), nullable=False)  # ex: "Bolo decorado"
    descricao = Column(String(500))
    preco = Column(Float)  # opcional: fornecedor pode deixar em branco

    # Acesso de volta: fornecedor.servicos -> lista de Servico
    fornecedor = relationship("Fornecedor", backref="servicos")

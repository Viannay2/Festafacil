# Arquivo inicial do projeto FestaFácil

"""
Model da tabela de categorias (Bolos, Decoração, Garçom, etc.).
"""

from sqlalchemy import Column, Integer, String

from database import Base


class Categoria(Base):
    __tablename__ = "categorias"

    id = Column(Integer, primary_key=True, index=True)
    nome = Column(String(60), unique=True, nullable=False)

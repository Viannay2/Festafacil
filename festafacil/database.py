"""
Conexão com o banco de dados.

No seu computador (desenvolvimento): usa SQLite, um arquivo só, sem
precisar instalar nada.

Quando publicado (Render + Supabase): a variável de ambiente
DATABASE_URL vem configurada lá com o endereço do banco Postgres do
Supabase, e a gente usa ela em vez do SQLite. O resto do projeto
(models, rotas) não muda nada — SQLAlchemy conversa com os dois do
mesmo jeito.
"""

import os

from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

DATABASE_URL = os.environ.get("DATABASE_URL", "sqlite:///./festafacil.db")

# O Supabase (e vários outros provedores) manda o endereço como
# "postgres://" ou "postgresql://", sem dizer qual driver Python usar
# pra falar com o banco. A gente instala o "psycopg2-binary"
# (requirements.txt), então precisamos deixar isso explícito — senão o
# SQLAlchemy tenta usar um driver diferente, que não está instalado.
if DATABASE_URL.startswith("postgres://"):
    DATABASE_URL = DATABASE_URL.replace("postgres://", "postgresql+psycopg2://", 1)
elif DATABASE_URL.startswith("postgresql://"):
    DATABASE_URL = DATABASE_URL.replace("postgresql://", "postgresql+psycopg2://", 1)

# "check_same_thread" só existe pro SQLite — no Postgres nem faz sentido.
eh_sqlite = DATABASE_URL.startswith("sqlite")
engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False} if eh_sqlite else {},
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Base é a classe da qual todos os models (Fornecedor, Categoria, etc.) herdam
Base = declarative_base()


def get_db():
    """
    Usada pelo FastAPI para abrir uma conexão por requisição
    e fechar automaticamente no final, mesmo se der erro.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

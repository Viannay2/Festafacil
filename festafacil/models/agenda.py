"""
Model da agenda: períodos em que o fornecedor já está ocupada
(marcado manualmente por ela mesma, sem reserva automática).
"""

from sqlalchemy import Column, Date, ForeignKey, Integer, String
from sqlalchemy.orm import relationship

from database import Base


class PeriodoOcupado(Base):
    __tablename__ = "periodos_ocupados"

    id = Column(Integer, primary_key=True, index=True)

    fornecedor_id = Column(Integer, ForeignKey("fornecedores.id"), nullable=False)

    data_inicio = Column(Date, nullable=False)
    data_fim = Column(Date, nullable=False)
    motivo = Column(String(200))  # opcional, ex: "Encomendas de Natal"

    # Acesso de volta: fornecedor.periodos_ocupados -> lista de PeriodoOcupado
    fornecedor = relationship("Fornecedor", backref="periodos_ocupados")

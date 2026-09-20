from sqlalchemy import Column, DateTime, Integer, String, func

from app.database.base import Base


class TransacaoPagamento(Base):
    __tablename__ = "transacoes_pagamento"

    id = Column(Integer, primary_key=True)
    usuario_id = Column(Integer, nullable=False, index=True)
    gateway = Column(String(50), nullable=False)
    tx_id = Column(String(255), unique=True, nullable=False, index=True)
    order_nsu = Column(String(255), nullable=True, index=True)
    meses = Column(Integer, nullable=False, default=1)
    data_criacao = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)

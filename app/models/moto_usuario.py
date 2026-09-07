from sqlalchemy import (
    Boolean,
    CheckConstraint,
    Column,
    DateTime,
    ForeignKey,
    Integer,
    String,
    UniqueConstraint,
    func,
)
from sqlalchemy.orm import relationship

from app.database.base import Base


class MotoUsuario(Base):
    __tablename__ = "motos_usuario"

    __table_args__ = (
        CheckConstraint(
            "(moto_versao_id IS NOT NULL AND marca_manual IS NULL AND modelo_manual IS NULL) "
            "OR "
            "(moto_versao_id IS NULL AND marca_manual IS NOT NULL AND modelo_manual IS NOT NULL)",
            name="ck_origem_moto"
        ),
        CheckConstraint(
            "origem_dados IN ('MANUAL', 'CATALOGO', 'WDAPI')",
            name="ck_motos_usuario_origem_dados",
        ),
        UniqueConstraint("usuario_id", "placa", name="uq_motos_usuario_usuario_placa"),
    )

    id = Column(Integer, primary_key=True)

    usuario_id = Column(Integer,
        ForeignKey("usuarios.id", ondelete="CASCADE"),
        nullable=False
    )

    moto_versao_id = Column(Integer,
        ForeignKey("motos_versoes.id"),
        nullable=True
    )

    marca_manual = Column(String(80), nullable=True)
    modelo_manual = Column(String(120), nullable=True)
    ano_manual = Column(Integer, nullable=True)
    placa = Column(String(7), nullable=True, index=True)
    origem_dados = Column(String(20), nullable=False, server_default="MANUAL", default="MANUAL")

    km_atual = Column(Integer, nullable=False, default=0)
    cor = Column(String(40), nullable=True)
    intervalo_troca_oleo_km = Column(Integer, nullable=False, server_default="1500", default=1500)

    # Varias motos podem estar ativas ao mesmo tempo; novas entram ativas por padrao
    ativa = Column(Boolean, nullable=False, server_default="true", default=True)

    situacao = Column(String(20), nullable=False, default="ATIVO", server_default="ATIVO")
    data = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)
    data_criacao = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    usuario = relationship("Usuario")
    moto_versao = relationship("MotoVersao")

"""Criação da tabela transacoes_pagamento para idempotencia

Revision ID: 0016_transacoes_pagamento
Revises: 0015_catalogo_mottu_2025_2026
Create Date: 2026-09-20
"""

from alembic import op
import sqlalchemy as sa


revision = "0016_transacoes_pagamento"
down_revision = "0015_catalogo_mottu_2025_2026"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "transacoes_pagamento",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("usuario_id", sa.Integer(), nullable=False),
        sa.Column("gateway", sa.String(length=50), nullable=False),
        sa.Column("tx_id", sa.String(length=255), nullable=False),
        sa.Column("order_nsu", sa.String(length=255), nullable=True),
        sa.Column("meses", sa.Integer(), nullable=False, server_default="1"),
        sa.Column("data_criacao", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
    )
    op.create_index("ix_transacoes_pagamento_tx_id", "transacoes_pagamento", ["tx_id"], unique=True)
    op.create_index("ix_transacoes_pagamento_usuario_id", "transacoes_pagamento", ["usuario_id"])
    op.create_index("ix_transacoes_pagamento_order_nsu", "transacoes_pagamento", ["order_nsu"])


def downgrade() -> None:
    op.drop_table("transacoes_pagamento")

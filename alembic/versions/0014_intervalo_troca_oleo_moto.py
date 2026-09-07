"""Campo intervalo_troca_oleo_km na tabela motos_usuario

Revision ID: 0014
Revises: 0013_plano_stripe_usuario
Create Date: 2026-09-07
"""

from alembic import op
import sqlalchemy as sa

revision = "0014_intervalo_troca_oleo_moto"
down_revision = "0013_plano_stripe_usuario"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column(
        "motos_usuario",
        sa.Column("intervalo_troca_oleo_km", sa.Integer(), nullable=False, server_default="1500")
    )


def downgrade() -> None:
    op.drop_column("motos_usuario", "intervalo_troca_oleo_km")

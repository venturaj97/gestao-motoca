"""Catálogo de motos expandido com Mottu, anos 2025/2026 e modelos populares

Revision ID: 0015_motos_catalogo_mottu_e_anos_2025_2026
Revises: 0014_intervalo_troca_oleo_moto
Create Date: 2026-09-07
"""

from alembic import op
import sqlalchemy as sa

revision = "0015_motos_catalogo_mottu_e_anos_2025_2026"
down_revision = "0014_intervalo_troca_oleo_moto"
branch_labels = None
depends_on = None

# Lista de modelos e versões para adicionar
CATALOGO_EXPANDIDO = [
    # ── MOTTU (TVS) ──
    {
        "marca": "Mottu",
        "modelo": "Sport 110i",
        "cilindrada_cc": 110,
        "versoes": [
            (ano, "GASOLINA", 65.0, 10.0) for ano in range(2020, 2027)
        ],
    },
    {
        "marca": "Mottu",
        "modelo": "Mottu-e (Elétrica)",
        "cilindrada_cc": 0,
        "versoes": [
            (ano, "ELETRICA", 50.0, 0.0) for ano in range(2022, 2027)
        ],
    },
    {
        "marca": "TVS",
        "modelo": "Sport 110i",
        "cilindrada_cc": 110,
        "versoes": [
            (ano, "GASOLINA", 65.0, 10.0) for ano in range(2020, 2027)
        ],
    },

    # ── HONDA: Anos 2025 e 2026 para modelos existentes ──
    {
        "marca": "Honda",
        "modelo": "CG 160 Start",
        "cilindrada_cc": 160,
        "versoes": [
            (2025, "FLEX", 41.0, 13.0),
            (2026, "FLEX", 41.0, 13.0),
        ],
    },
    {
        "marca": "Honda",
        "modelo": "CG 160 Fan",
        "cilindrada_cc": 160,
        "versoes": [
            (2025, "FLEX", 38.0, 13.0),
            (2026, "FLEX", 38.0, 13.0),
        ],
    },
    {
        "marca": "Honda",
        "modelo": "CG 160 Titan",
        "cilindrada_cc": 160,
        "versoes": [
            (2025, "FLEX", 37.0, 13.0),
            (2026, "FLEX", 37.0, 13.0),
        ],
    },
    {
        "marca": "Honda",
        "modelo": "CG 160 Cargo",
        "cilindrada_cc": 160,
        "versoes": [
            (2025, "FLEX", 36.0, 13.0),
            (2026, "FLEX", 36.0, 13.0),
        ],
    },
    {
        "marca": "Honda",
        "modelo": "Biz 125",
        "cilindrada_cc": 125,
        "versoes": [
            (2025, "FLEX", 45.0, 5.0),
            (2026, "FLEX", 45.0, 5.0),
        ],
    },
    {
        "marca": "Honda",
        "modelo": "Pop 110i",
        "cilindrada_cc": 110,
        "versoes": [
            (2025, "FLEX", 48.0, 4.2),
            (2026, "FLEX", 48.0, 4.2),
        ],
    },
    {
        "marca": "Honda",
        "modelo": "CB 300R",
        "cilindrada_cc": 300,
        "versoes": [
            (2025, "GASOLINA", 31.0, 13.5),
        ],
    },

    # ── HONDA: Novos modelos mais populares ──
    {
        "marca": "Honda",
        "modelo": "CG 150 Titan",
        "cilindrada_cc": 150,
        "versoes": [
            (ano, "FLEX" if ano >= 2009 else "GASOLINA", 36.0, 14.0) for ano in range(2004, 2016)
        ],
    },
    {
        "marca": "Honda",
        "modelo": "CG 150 Fan",
        "cilindrada_cc": 150,
        "versoes": [
            (ano, "FLEX", 37.0, 14.0) for ano in range(2009, 2016)
        ],
    },
    {
        "marca": "Honda",
        "modelo": "CG 125 Fan",
        "cilindrada_cc": 125,
        "versoes": [
            (ano, "GASOLINA", 42.0, 13.0) for ano in range(2005, 2019)
        ],
    },
    {
        "marca": "Honda",
        "modelo": "NXR 160 Bros",
        "cilindrada_cc": 160,
        "versoes": [
            (ano, "FLEX", 35.0, 12.0) for ano in range(2015, 2027)
        ],
    },
    {
        "marca": "Honda",
        "modelo": "NXR 150 Bros",
        "cilindrada_cc": 150,
        "versoes": [
            (ano, "FLEX" if ano >= 2009 else "GASOLINA", 33.0, 12.0) for ano in range(2006, 2015)
        ],
    },
    {
        "marca": "Honda",
        "modelo": "PCX 160",
        "cilindrada_cc": 160,
        "versoes": [
            (ano, "GASOLINA", 39.0, 8.0) for ano in range(2023, 2027)
        ],
    },
    {
        "marca": "Honda",
        "modelo": "PCX 150",
        "cilindrada_cc": 150,
        "versoes": [
            (ano, "GASOLINA", 38.0, 8.0) for ano in range(2014, 2023)
        ],
    },
    {
        "marca": "Honda",
        "modelo": "Elite 125",
        "cilindrada_cc": 125,
        "versoes": [
            (ano, "GASOLINA", 42.0, 6.0) for ano in range(2019, 2027)
        ],
    },
    {
        "marca": "Honda",
        "modelo": "CB 300F Twister",
        "cilindrada_cc": 300,
        "versoes": [
            (ano, "FLEX", 33.0, 14.1) for ano in range(2023, 2027)
        ],
    },
    {
        "marca": "Honda",
        "modelo": "CB 250F Twister",
        "cilindrada_cc": 250,
        "versoes": [
            (ano, "FLEX", 30.0, 16.5) for ano in range(2016, 2023)
        ],
    },
    {
        "marca": "Honda",
        "modelo": "XRE 190",
        "cilindrada_cc": 190,
        "versoes": [
            (ano, "FLEX", 32.0, 13.5) for ano in range(2016, 2027)
        ],
    },
    {
        "marca": "Honda",
        "modelo": "Sahara 300",
        "cilindrada_cc": 300,
        "versoes": [
            (ano, "FLEX", 29.0, 12.7) for ano in range(2024, 2027)
        ],
    },

    # ── YAMAHA: Anos 2025 e 2026 para existentes ──
    {
        "marca": "Yamaha",
        "modelo": "Factor 125",
        "cilindrada_cc": 125,
        "versoes": [
            (2025, "FLEX", 41.0, 12.0),
            (2026, "FLEX", 41.0, 12.0),
        ],
    },
    {
        "marca": "Yamaha",
        "modelo": "Factor 150",
        "cilindrada_cc": 150,
        "versoes": [
            (2025, "FLEX", 39.0, 12.0),
            (2026, "FLEX", 39.0, 12.0),
        ],
    },
    {
        "marca": "Yamaha",
        "modelo": "Fazer 250",
        "cilindrada_cc": 250,
        "versoes": [
            (2024, "FLEX", 27.0, 14.0),
            (2025, "FLEX", 27.0, 14.0),
            (2026, "FLEX", 27.0, 14.0),
        ],
    },

    # ── YAMAHA: Novos modelos populares ──
    {
        "marca": "Yamaha",
        "modelo": "Fazer 150",
        "cilindrada_cc": 150,
        "versoes": [
            (ano, "FLEX", 38.0, 15.2) for ano in range(2014, 2027)
        ],
    },
    {
        "marca": "Yamaha",
        "modelo": "Crosser 150",
        "cilindrada_cc": 150,
        "versoes": [
            (ano, "FLEX", 35.0, 12.0) for ano in range(2015, 2027)
        ],
    },
    {
        "marca": "Yamaha",
        "modelo": "NMAX 160",
        "cilindrada_cc": 160,
        "versoes": [
            (ano, "GASOLINA", 37.0, 7.1) for ano in range(2016, 2027)
        ],
    },
    {
        "marca": "Yamaha",
        "modelo": "Fluo 125",
        "cilindrada_cc": 125,
        "versoes": [
            (ano, "GASOLINA", 41.0, 4.2) for ano in range(2022, 2027)
        ],
    },
    {
        "marca": "Yamaha",
        "modelo": "Lander 250",
        "cilindrada_cc": 250,
        "versoes": [
            (ano, "FLEX", 28.0, 13.6) for ano in range(2015, 2027)
        ],
    },

    # ── HAOJUE ──
    {
        "marca": "Haojue",
        "modelo": "DK 150",
        "cilindrada_cc": 150,
        "versoes": [
            (ano, "GASOLINA", 38.0, 12.5) for ano in range(2018, 2025)
        ],
    },
    {
        "marca": "Haojue",
        "modelo": "DK 160",
        "cilindrada_cc": 160,
        "versoes": [
            (ano, "GASOLINA", 38.0, 12.5) for ano in range(2023, 2027)
        ],
    },
    {
        "marca": "Haojue",
        "modelo": "Chopper 150",
        "cilindrada_cc": 150,
        "versoes": [
            (ano, "GASOLINA", 37.0, 11.5) for ano in range(2018, 2027)
        ],
    },
    {
        "marca": "Haojue",
        "modelo": "Lindy 125",
        "cilindrada_cc": 125,
        "versoes": [
            (ano, "GASOLINA", 40.0, 5.5) for ano in range(2018, 2027)
        ],
    },

    # ── SHINERAY ──
    {
        "marca": "Shineray",
        "modelo": "Worker 125",
        "cilindrada_cc": 125,
        "versoes": [
            (ano, "GASOLINA", 40.0, 14.0) for ano in range(2021, 2027)
        ],
    },
    {
        "marca": "Shineray",
        "modelo": "Phoenix 125",
        "cilindrada_cc": 125,
        "versoes": [
            (ano, "GASOLINA", 42.0, 8.0) for ano in range(2021, 2027)
        ],
    },
    {
        "marca": "Shineray",
        "modelo": "Jet 125",
        "cilindrada_cc": 125,
        "versoes": [
            (ano, "GASOLINA", 42.0, 5.0) for ano in range(2020, 2027)
        ],
    },

    # ── BAJAJ ──
    {
        "marca": "Bajaj",
        "modelo": "Dominar 160",
        "cilindrada_cc": 160,
        "versoes": [
            (ano, "GASOLINA", 38.0, 12.0) for ano in range(2023, 2027)
        ],
    },
    {
        "marca": "Bajaj",
        "modelo": "Dominar 200",
        "cilindrada_cc": 200,
        "versoes": [
            (ano, "GASOLINA", 35.0, 12.0) for ano in range(2023, 2027)
        ],
    },
]


def upgrade() -> None:
    conn = op.get_bind()

    # Tabelas auxiliares para reflexão
    motos_modelos = sa.Table(
        "motos_modelos",
        sa.MetaData(),
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("marca", sa.String(80)),
        sa.Column("modelo", sa.String(120)),
        sa.Column("cilindrada_cc", sa.Integer),
        sa.Column("ativo", sa.Boolean),
    )

    motos_versoes = sa.Table(
        "motos_versoes",
        sa.MetaData(),
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("moto_modelo_id", sa.Integer),
        sa.Column("ano", sa.Integer),
        sa.Column("tipo_combustivel", sa.String(20)),
        sa.Column("consumo_medio_km_l", sa.Numeric),
        sa.Column("capacidade_tanque_l", sa.Numeric),
        sa.Column("ativo", sa.Boolean),
    )

    for item in CATALOGO_EXPANDIDO:
        marca = item["marca"]
        modelo = item["modelo"]
        cilindrada = item["cilindrada_cc"]

        # Busca ou insere modelo
        s = sa.select(motos_modelos.c.id).where(
            motos_modelos.c.marca == marca,
            motos_modelos.c.modelo == modelo,
        )
        modelo_id = conn.execute(s).scalar_one_or_none()

        if not modelo_id:
            ins = motos_modelos.insert().values(
                marca=marca,
                modelo=modelo,
                cilindrada_cc=cilindrada,
                ativo=True,
            )
            res = conn.execute(ins)
            # Obter id inserido
            s = sa.select(motos_modelos.c.id).where(
                motos_modelos.c.marca == marca,
                motos_modelos.c.modelo == modelo,
            )
            modelo_id = conn.execute(s).scalar_one()

        # Insere versões se não existirem
        for ano, combustivel, consumo, tanque in item["versoes"]:
            s_v = sa.select(motos_versoes.c.id).where(
                motos_versoes.c.moto_modelo_id == modelo_id,
                motos_versoes.c.ano == ano,
            )
            versao_id = conn.execute(s_v).scalar_one_or_none()

            if not versao_id:
                ins_v = motos_versoes.insert().values(
                    moto_modelo_id=modelo_id,
                    ano=ano,
                    tipo_combustivel=combustivel,
                    consumo_medio_km_l=consumo,
                    capacidade_tanque_l=tanque,
                    ativo=True,
                )
                conn.execute(ins_v)


def downgrade() -> None:
    # Remoção das motos adicionadas nesta migração caso necessário
    pass

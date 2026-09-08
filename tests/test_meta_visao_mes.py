from datetime import date
from decimal import Decimal

# pyrefly: ignore [missing-import]
import pytest

from app.schemas.categoria import CategoriaCriar
from app.schemas.lancamento import LancamentoCriar
from app.schemas.meta import MetaCriar
from app.schemas.moto import MotoUsuarioCriar
from app.schemas.usuario import UsuarioCriar
from app.services.categoria_service import criar_categoria
from app.services.lancamento_service import criar_lancamento
from app.services.meta_service import criar_meta, listar_alertas_metas
from app.services.moto_service import criar_moto_usuario
from app.services.usuario_service import criar_usuario
from app.services.visao_mes_service import obter_visao_mes


def _criar_contexto_base(db_session):
    usuario = criar_usuario(
        db_session,
        UsuarioCriar(nome="Usuario Meta", email="meta@test.com", senha="senha123"),
    )
    criar_moto_usuario(
        db_session,
        MotoUsuarioCriar(
            usuario_id=usuario.id,
            marca_manual="HONDA",
            modelo_manual="CG",
            ano_manual=2024,
            km_atual=1000,
            cor="Preta",
        ),
    )

    categoria_ganho = criar_categoria(
        db_session,
        usuario.id,
        CategoriaCriar(nome="Corridas", tipo="GANHO"),
    )
    categoria_despesa = criar_categoria(
        db_session,
        usuario.id,
        CategoriaCriar(nome="Combustivel Teste", tipo="DESPESA", grupo_despesa="ABASTECIMENTO"),
    )
    return usuario, categoria_ganho, categoria_despesa


def test_alerta_meta_ganho_atingida(db_session):
    usuario, categoria_ganho, _ = _criar_contexto_base(db_session)
    hoje = date.today()

    criar_meta(
        db_session,
        usuario.id,
        MetaCriar(
            nome="Meta ganho mensal",
            tipo="GANHO",
            periodo="MENSAL",
            valor_meta=Decimal("1000.00"),
        ),
    )

    criar_lancamento(
        db_session,
        LancamentoCriar(
            usuario_id=usuario.id,
            categoria_id=categoria_ganho.id,
            tipo="GANHO",
            valor=Decimal("1200.00"),
            periodo="DIARIO",
            data_lancamento=hoje,
        ),
    )

    alertas = listar_alertas_metas(db_session, usuario.id, data_ref=hoje)
    assert len(alertas) == 1
    assert alertas[0]["status"] == "atingida"
    assert alertas[0]["tipo"] == "GANHO"


def test_alerta_meta_despesa_estourada(db_session):
    usuario, _, categoria_despesa = _criar_contexto_base(db_session)
    hoje = date.today()

    criar_meta(
        db_session,
        usuario.id,
        MetaCriar(
            nome="Limite despesas mensal",
            tipo="DESPESA",
            periodo="MENSAL",
            valor_meta=Decimal("300.00"),
        ),
    )

    criar_lancamento(
        db_session,
        LancamentoCriar(
            usuario_id=usuario.id,
            categoria_id=categoria_despesa.id,
            tipo="DESPESA",
            valor=Decimal("350.00"),
            data_lancamento=hoje,
        ),
    )

    alertas = listar_alertas_metas(db_session, usuario.id, data_ref=hoje)
    assert len(alertas) == 1
    assert alertas[0]["status"] == "estourada"
    assert alertas[0]["tipo"] == "DESPESA"


def test_visao_mes_consolidada(db_session):
    usuario, categoria_ganho, categoria_despesa = _criar_contexto_base(db_session)
    hoje = date.today()

    criar_meta(
        db_session,
        usuario.id,
        MetaCriar(
            nome="Meta ganho mensal",
            tipo="GANHO",
            periodo="MENSAL",
            valor_meta=Decimal("2000.00"),
        ),
    )
    criar_meta(
        db_session,
        usuario.id,
        MetaCriar(
            nome="Limite despesa mensal",
            tipo="DESPESA",
            periodo="MENSAL",
            valor_meta=Decimal("700.00"),
        ),
    )

    criar_lancamento(
        db_session,
        LancamentoCriar(
            usuario_id=usuario.id,
            categoria_id=categoria_ganho.id,
            tipo="GANHO",
            valor=Decimal("900.00"),
            periodo="DIARIO",
            data_lancamento=hoje,
        ),
    )
    criar_lancamento(
        db_session,
        LancamentoCriar(
            usuario_id=usuario.id,
            categoria_id=categoria_despesa.id,
            tipo="DESPESA",
            valor=Decimal("300.00"),
            data_lancamento=hoje,
        ),
    )

    visao = obter_visao_mes(
        db_session,
        usuario_id=usuario.id,
        ano=hoje.year,
        mes=hoje.month,
    )

    assert visao["ganho"]["total_periodo"] == Decimal("900.00")
    assert visao["despesa"]["total_periodo"] == Decimal("300.00")
    assert visao["saldo_mes"] == Decimal("600.00")
    assert len(visao["metas_ativas"]) == 2
    assert len(visao["alertas_mensais"]) == 2
    assert len(visao["resumo_executivo"]) > 0


def test_criar_meta_tipo_invalido(db_session):
    usuario, _, _ = _criar_contexto_base(db_session)

    with pytest.raises(ValueError):
        criar_meta(
            db_session,
            usuario.id,
            MetaCriar(
                nome="Meta invalida",
                tipo="OUTRO",
                periodo="MENSAL",
                valor_meta=Decimal("100.00"),
            ),
        )


def test_inteligencia_ganhos_por_categoria_e_app_campeao(db_session):
    from sqlalchemy import select
    from app.models.categoria import Categoria
    from app.services.inteligencia_service import obter_inteligencia_resumo

    usuario, _, _ = _criar_contexto_base(db_session)
    hoje = date.today()

    cat_ifood = db_session.execute(
        select(Categoria).where(Categoria.usuario_id == usuario.id, Categoria.nome == "iFood")
    ).scalar_one()
    cat_uber = db_session.execute(
        select(Categoria).where(Categoria.usuario_id == usuario.id, Categoria.nome == "Uber Moto")
    ).scalar_one()

    # iFood: R$ 300
    criar_lancamento(
        db_session,
        LancamentoCriar(
            usuario_id=usuario.id,
            categoria_id=cat_ifood.id,
            tipo="GANHO",
            valor=Decimal("300.00"),
            periodo="DIARIO",
            data_lancamento=hoje,
        ),
    )
    # Uber Moto: R$ 100
    criar_lancamento(
        db_session,
        LancamentoCriar(
            usuario_id=usuario.id,
            categoria_id=cat_uber.id,
            tipo="GANHO",
            valor=Decimal("100.00"),
            periodo="DIARIO",
            data_lancamento=hoje,
        ),
    )

    resumo = obter_inteligencia_resumo(
        db_session,
        usuario_id=usuario.id,
        ano=hoje.year,
        mes=hoje.month,
    )

    assert "ganhos_por_categoria" in resumo
    assert len(resumo["ganhos_por_categoria"]) == 2
    # App campeão deve ser iFood (R$ 300 > R$ 100)
    assert resumo["app_campeao"] is not None
    assert resumo["app_campeao"]["categoria_nome"] == "iFood"
    assert resumo["app_campeao"]["total"] == Decimal("300.00")
    assert resumo["app_campeao"]["percentual"] == 75.0

    assert resumo["ganhos_por_categoria"][1]["categoria_nome"] == "Uber Moto"
    assert resumo["ganhos_por_categoria"][1]["percentual"] == 25.0

    # Verifica se gerou insight para o campeão
    insights = resumo["insights"]
    assert any("iFood é seu app campeão" in i for i in insights)

import pytest
from datetime import date
from sqlalchemy.orm import Session

from app.models.usuario import Usuario
from app.models.moto_usuario import MotoUsuario
from app.models.manutencao import Manutencao
from app.models.lancamento import Lancamento
from app.models.categoria import Categoria
from app.schemas.moto import MotoUsuarioCriar, MotoUsuarioAtualizar, MotoAtualizarKmEntrada
from app.services.moto_service import (
    criar_moto_usuario,
    atualizar_moto_usuario,
    atualizar_km_rapido,
    obter_historico_km,
    registrar_historico_km,
)
from app.services.categoria_service import listar_categorias
from app.core.security import gerar_hash_senha


@pytest.fixture
def usuario_teste(db_session: Session) -> Usuario:
    usuario = Usuario(
        nome="Piloto Teste",
        email="piloto_teste_c@motoca.com",
        senha=gerar_hash_senha("senha123"),
        email_confirmado=True,
        plano="FREE",
    )
    db_session.add(usuario)
    db_session.commit()
    db_session.refresh(usuario)
    return usuario


@pytest.fixture
def usuario_pro(db_session: Session) -> Usuario:
    usuario = Usuario(
        nome="Piloto PRO",
        email="piloto_pro_c@motoca.com",
        senha=gerar_hash_senha("senha123"),
        email_confirmado=True,
        plano="PRO",
    )
    db_session.add(usuario)
    db_session.commit()
    db_session.refresh(usuario)
    return usuario


def test_moto_intervalo_troca_oleo_padrao_e_personalizado(db_session: Session, usuario_teste: Usuario):
    """Testa que uma moto criada recebe intervalo default de 1500 km e pode ser personalizada."""
    dados = MotoUsuarioCriar(
        usuario_id=usuario_teste.id,
        marca_manual="Honda",
        modelo_manual="CG 160 Fan",
        ano_manual=2024,
        km_atual=5000,
        cor="Vermelha",
    )
    moto = criar_moto_usuario(db_session, dados)
    assert moto.intervalo_troca_oleo_km == 1500

    # Atualiza para 2000 km
    atualizacao = MotoUsuarioAtualizar(
        intervalo_troca_oleo_km=2000,
    )
    moto_atualizada = atualizar_moto_usuario(db_session, usuario_teste.id, moto.id, atualizacao)
    assert moto_atualizada.intervalo_troca_oleo_km == 2000


def test_calculo_previsao_troca_oleo_dentro_do_prazo(db_session: Session, usuario_teste: Usuario):
    """Testa o cálculo da previsão quando a troca está dentro do prazo."""
    dados = MotoUsuarioCriar(
        usuario_id=usuario_teste.id,
        marca_manual="Yamaha",
        modelo_manual="Factor 150",
        ano_manual=2023,
        km_atual=10000,
        cor="Preta",
    )
    moto = criar_moto_usuario(db_session, dados)
    moto.intervalo_troca_oleo_km = 1500
    db_session.commit()

    # Registra última troca de óleo aos 10.000 km via atualizar_km_rapido
    dados_oleo = MotoAtualizarKmEntrada(
        km_atual=10000,
        trocou_oleo=True,
        valor_oleo=45.0,
        oficina="Oficina Yamalube",
    )
    atualizar_km_rapido(db_session, usuario_teste.id, dados_oleo)

    lanc = db_session.query(Lancamento).filter(Lancamento.usuario_id == usuario_teste.id).first()
    assert lanc is not None
    assert lanc.dia_semana is not None
    assert lanc.periodo is None

    # Piloto roda até 10.800 km
    registrar_historico_km(db_session, usuario_teste.id, moto.id, km=10800)

    resumo = obter_historico_km(db_session, usuario_teste.id, moto.id)
    # Próxima troca aos 10.000 + 1.500 = 11.500 km.
    # Como está em 10.800 km, faltam exatamente 700 km.
    assert resumo["previsao_troca_oleo_km"] == 700


def test_calculo_previsao_troca_oleo_vencida(db_session: Session, usuario_teste: Usuario):
    """Testa que quando a moto ultrapassa o intervalo, a distância restante fica negativa (vencida)."""
    dados = MotoUsuarioCriar(
        usuario_id=usuario_teste.id,
        marca_manual="Honda",
        modelo_manual="Biz 125",
        ano_manual=2022,
        km_atual=20000,
        cor="Branca",
    )
    moto = criar_moto_usuario(db_session, dados)
    moto.intervalo_troca_oleo_km = 1000  # Intervalo de 1.000 km
    db_session.commit()

    dados_oleo = MotoAtualizarKmEntrada(
        km_atual=20000,
        trocou_oleo=True,
        valor_oleo=40.0,
        oficina="Oficina Mobil",
    )
    atualizar_km_rapido(db_session, usuario_teste.id, dados_oleo)

    # Piloto roda até 21.150 km (ultrapassou 150 km)
    registrar_historico_km(db_session, usuario_teste.id, moto.id, km=21150)

    resumo = obter_historico_km(db_session, usuario_teste.id, moto.id)
    # Próxima troca era aos 21.000 km. Faltam 21.000 - 21.150 = -150 km.
    assert resumo["previsao_troca_oleo_km"] == -150


def test_categorias_padrao_incluem_aplicativos(db_session: Session, usuario_teste: Usuario):
    """Verifica que as categorias padrão contemplam os principais apps de entregador."""
    todas_categorias = listar_categorias(db_session, usuario_teste.id)

    nomes = {cat.nome for cat in todas_categorias}
    assert "iFood" in nomes
    assert "Uber Moto" in nomes
    assert "99Moto" in nomes
    assert "Rappi" in nomes
    assert "Zé Delivery" in nomes
    assert "Particular" in nomes
    assert "Passageiro" in nomes


def test_diferenciacao_plano_free_vs_pro(usuario_teste: Usuario, usuario_pro: Usuario):
    """Valida o status do plano para checagens de acesso aos recursos PRO (Exportação e Notificações)."""
    assert usuario_teste.plano == "FREE"
    assert usuario_pro.plano == "PRO"

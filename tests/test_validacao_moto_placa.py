import pytest
from app.services.moto_service import validar_veiculo_e_moto


def test_validar_moto_completa_xre300():
    consulta = {
        "placa_consultada": "KYX5G31",
        "extra_disponivel": True,
        "fipe_disponivel": True,
        "fipe_melhor_correspondencia": {
            "tipo_modelo": 2,
            "texto_marca": "HONDA",
            "texto_modelo": "XRE 300",
        },
        "dados": {
            "marca": "HONDA",
            "modelo": "XRE 300",
            "segmento": "Moto",
            "extra": {
                "tipo_veiculo": "Motocicleta",
                "segmento": "Moto",
            },
        },
    }
    valido, motivo = validar_veiculo_e_moto(consulta)
    assert valido is True
    assert motivo == ""


def test_rejeitar_carro_completo_crossfox():
    consulta = {
        "placa_consultada": "INT8C36",
        "extra_disponivel": True,
        "fipe_disponivel": True,
        "fipe_melhor_correspondencia": {
            "tipo_modelo": 1,
            "texto_marca": "VW - VolksWagen",
            "texto_modelo": "CROSSFOX",
        },
        "dados": {
            "marca": "VW",
            "modelo": "CROSSFOX",
            "extra": {
                "tipo_veiculo": "Automovel",
                "segmento": "Auto",
            },
        },
    }
    valido, motivo = validar_veiculo_e_moto(consulta)
    assert valido is False
    assert "digite a placa de uma moto" in motivo.lower()


def test_rejeitar_carro_gol_com_segmento_null():
    consulta = {
        "placa_consultada": "KUV8F92",
        "extra_disponivel": True,
        "fipe_disponivel": True,
        "fipe_melhor_correspondencia": {
            "tipo_modelo": 1,
            "texto_marca": "VW - VolksWagen",
            "texto_modelo": "Gol 1.6",
        },
        "dados": {
            "marca": "VW",
            "modelo": "GOL 1.0",
            "segmento": None,
            "extra": {
                "tipo_veiculo": "Automovel",
                "segmento": "Auto",
            },
        },
    }
    valido, motivo = validar_veiculo_e_moto(consulta)
    assert valido is False
    assert "digite a placa de uma moto" in motivo.lower()


def test_validar_moto_sem_fipe_e_sem_extra_cg160():
    consulta = {
        "placa_consultada": "TTY4G26",
        "extra_disponivel": False,
        "fipe_disponivel": False,
        "fipe_melhor_correspondencia": None,
        "dados": {
            "marca": "HONDA",
            "modelo": "CG 160 START",
            "segmento": None,
            "extra": {},
            "fipe": {},
        },
    }
    valido, motivo = validar_veiculo_e_moto(consulta)
    assert valido is True
    assert motivo == ""


def test_rejeitar_carro_sem_fipe_e_sem_extra_marca_exclusiva_carro():
    consulta = {
        "placa_consultada": "ABC1D23",
        "extra_disponivel": False,
        "fipe_disponivel": False,
        "fipe_melhor_correspondencia": None,
        "dados": {
            "marca": "FIAT",
            "modelo": "ARGO 1.0",
            "segmento": None,
            "extra": {},
            "fipe": {},
        },
    }
    valido, motivo = validar_veiculo_e_moto(consulta)
    assert valido is False
    assert "não é uma moto" in motivo.lower()


def test_rejeitar_caminhao_por_fipe():
    consulta = {
        "placa_consultada": "CAM1234",
        "extra_disponivel": False,
        "fipe_disponivel": True,
        "fipe_melhor_correspondencia": {
            "tipo_modelo": 3,
            "texto_marca": "SCANIA",
            "texto_modelo": "R 450",
        },
        "dados": {
            "marca": "SCANIA",
            "modelo": "R 450",
            "extra": {},
        },
    }
    valido, motivo = validar_veiculo_e_moto(consulta)
    assert valido is False
    assert "digite a placa de uma moto" in motivo.lower()


@pytest.mark.anyio
async def test_endpoint_consulta_placa_rejeita_carro(client, monkeypatch):
    from tests.test_api_endpoints import _criar_usuario_logado
    headers = await _criar_usuario_logado(client, "test_placa_carro@test.com")

    # Mock da chamada externa da WDAPI retornando um automóvel
    from app.services import moto_service

    def mock_consultar(placa: str):
        return {
            "placa_consultada": placa,
            "extra_disponivel": True,
            "fipe_disponivel": True,
            "fipe_melhor_correspondencia": {
                "tipo_modelo": 1,
                "texto_marca": "VW",
                "texto_modelo": "GOL",
            },
            "dados": {
                "marca": "VW",
                "modelo": "GOL",
                "extra": {
                    "tipo_veiculo": "Automovel",
                    "segmento": "Auto",
                },
            },
        }

    monkeypatch.setattr(moto_service, "consultar_dados_veiculo_por_placa", mock_consultar)

    resposta = await client.get("/motos/consulta-placa/KUV8F92", headers=headers)
    assert resposta.status_code == 422
    assert "digite a placa de uma moto" in resposta.json()["detail"].lower()


@pytest.mark.anyio
async def test_endpoint_consulta_placa_aceita_moto(client, monkeypatch):
    from tests.test_api_endpoints import _criar_usuario_logado
    headers = await _criar_usuario_logado(client, "test_placa_moto@test.com")

    from app.services import moto_service

    def mock_consultar(placa: str):
        return {
            "placa_consultada": placa,
            "extra_disponivel": True,
            "fipe_disponivel": True,
            "fipe_melhor_correspondencia": {
                "tipo_modelo": 2,
                "texto_marca": "HONDA",
                "texto_modelo": "XRE 300",
            },
            "dados": {
                "marca": "HONDA",
                "modelo": "XRE 300",
                "segmento": "Moto",
                "extra": {
                    "tipo_veiculo": "Motocicleta",
                    "segmento": "Moto",
                },
            },
        }

    monkeypatch.setattr(moto_service, "consultar_dados_veiculo_por_placa", mock_consultar)

    resposta = await client.get("/motos/consulta-placa/KYX5G31", headers=headers)
    assert resposta.status_code == 200
    assert resposta.json()["placa_consultada"] == "KYX5G31"


def test_obter_historico_km_com_filtro_ano_mes(db_session):
    from datetime import datetime, timezone
    from app.models.usuario import Usuario
    from app.models.moto_usuario import MotoUsuario
    from app.models.moto_historico_km import MotoHistoricoKm
    from app.services.moto_service import obter_historico_km

    usuario = Usuario(nome="Test KM", email="test_km_mes@test.com", senha="hash")
    db_session.add(usuario)
    db_session.flush()

    moto = MotoUsuario(usuario_id=usuario.id, marca_manual="Honda", modelo_manual="CG 160", km_atual=12000, ativa=True)
    db_session.add(moto)
    db_session.flush()

    # Registros em Agosto de 2026
    reg1 = MotoHistoricoKm(usuario_id=usuario.id, moto_usuario_id=moto.id, km=10000, origem="MANUAL", data_criacao=datetime(2026, 8, 1, 10, 0, tzinfo=timezone.utc))
    reg2 = MotoHistoricoKm(usuario_id=usuario.id, moto_usuario_id=moto.id, km=11000, origem="MANUAL", data_criacao=datetime(2026, 8, 15, 10, 0, tzinfo=timezone.utc))

    # Registro em Setembro de 2026
    reg3 = MotoHistoricoKm(usuario_id=usuario.id, moto_usuario_id=moto.id, km=12000, origem="MANUAL", data_criacao=datetime(2026, 9, 1, 10, 0, tzinfo=timezone.utc))

    db_session.add_all([reg1, reg2, reg3])
    db_session.commit()

    # Consultar para Agosto 2026
    res_agosto = obter_historico_km(db_session, usuario.id, moto.id, ano=2026, mes=8)
    assert res_agosto["km_mes"] == 1000  # 11000 - 10000
    assert res_agosto["media_dia"] == 71.4  # 1000 / 14 dias

    # Consultar para Setembro 2026
    res_setembro = obter_historico_km(db_session, usuario.id, moto.id, ano=2026, mes=9)
    assert res_setembro["km_mes"] == 1000  # 12000 - 11000 (do mês anterior)


from unittest.mock import MagicMock, patch
import pytest

from app.core.config import settings


async def _criar_usuario_logado(client, email: str = "assinatura@test.com") -> dict[str, str]:
    resposta_usuario = await client.post(
        "/usuarios",
        json={"nome": "Usuario Assinatura", "email": email, "senha": "senha123"},
    )
    assert resposta_usuario.status_code == 201

    resposta_login = await client.post(
        "/auth/login",
        json={"email": email, "senha": "senha123"},
    )
    assert resposta_login.status_code == 200

    token = resposta_login.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


@pytest.mark.anyio
async def test_obter_precos_assinatura(client):
    resposta = await client.get("/assinaturas/precos")
    assert resposta.status_code == 200
    data = resposta.json()
    assert "mensal" in data
    assert "anual" in data
    assert "stripe_publishable_key" in data


@pytest.mark.anyio
async def test_obter_status_assinatura_usuario_free(client):
    headers = await _criar_usuario_logado(client, email="status_free@test.com")
    resposta = await client.get("/assinaturas/status", headers=headers)
    assert resposta.status_code == 200
    data = resposta.json()
    assert data["plano"] == "FREE"
    assert data["em_trial"] is True
    assert data["dias_trial_restantes"] <= 7


@pytest.mark.anyio
async def test_criar_checkout_session_embedded_com_sucesso(client):
    headers = await _criar_usuario_logado(client, email="checkout_success@test.com")

    # Garante que temos um price_id válido nas settings de teste
    settings.stripe_price_mensal = "price_mensal_test_123"

    mock_customer = MagicMock()
    mock_customer.id = "cus_test_123"

    mock_session = MagicMock()
    mock_session.client_secret = "cs_test_secret_123456"
    mock_session.url = "http://testserver/embedded"

    with patch("stripe.Customer.create", return_value=mock_customer), \
         patch("stripe.checkout.Session.create", return_value=mock_session):
        resposta = await client.post(
            "/assinaturas/checkout",
            headers=headers,
            json={"price_id": "price_mensal_test_123"},
        )

        assert resposta.status_code == 200
        data = resposta.json()
        assert data["client_secret"] == "cs_test_secret_123456"


@pytest.mark.anyio
async def test_criar_checkout_origem_dinamica_mobile(client):
    headers = await _criar_usuario_logado(client, email="checkout_mobile@test.com")
    headers["Origin"] = "https://minha-aplicacao.trycloudflare.com"

    settings.stripe_price_mensal = "price_mensal_test_123"
    settings.stripe_payment_method_configuration = "pmc_test_123"

    mock_customer = MagicMock()
    mock_customer.id = "cus_test_mobile"

    mock_session = MagicMock()
    mock_session.client_secret = "cs_test_secret_mobile"
    mock_session.url = "https://minha-aplicacao.trycloudflare.com/embedded"

    with patch("stripe.Customer.create", return_value=mock_customer), \
         patch("stripe.checkout.Session.create", return_value=mock_session) as mock_create_session:
        resposta = await client.post(
            "/assinaturas/checkout",
            headers=headers,
            json={"price_id": "price_mensal_test_123"},
        )

        assert resposta.status_code == 200
        call_kwargs = mock_create_session.call_args.kwargs
        assert "https://minha-aplicacao.trycloudflare.com/plano" in call_kwargs["return_url"]
        assert call_kwargs["payment_method_configuration"] == "pmc_test_123"


@pytest.mark.anyio
async def test_criar_checkout_preco_invalido_retorna_400(client):
    headers = await _criar_usuario_logado(client, email="checkout_invalid@test.com")
    resposta = await client.post(
        "/assinaturas/checkout",
        headers=headers,
        json={"price_id": "price_invalido_xyz"},
    )
    assert resposta.status_code == 400
    assert "Plano invalido" in resposta.json()["detail"]


@pytest.mark.anyio
async def test_cancelar_assinatura_sem_subscription_ativa_retorna_400(client):
    headers = await _criar_usuario_logado(client, email="cancel_no_sub@test.com")
    resposta = await client.post("/assinaturas/cancelar", headers=headers)
    assert resposta.status_code == 400
    assert "Nenhuma assinatura ativa" in resposta.json()["detail"]


@pytest.mark.anyio
async def test_cancelar_assinatura_com_sucesso(client, db_session):
    headers = await _criar_usuario_logado(client, email="cancel_success@test.com")

    # Simular assinatura ativa no usuário
    from app.models.usuario import Usuario
    user = db_session.query(Usuario).filter_by(email="cancel_success@test.com").first()
    user.stripe_subscription_id = "sub_test_999"
    user.plano = "PRO"
    db_session.commit()

    with patch("stripe.Subscription.modify") as mock_modify:
        resposta = await client.post("/assinaturas/cancelar", headers=headers)
        assert resposta.status_code == 200
        assert "Assinatura sera cancelada" in resposta.json()["mensagem"]
        mock_modify.assert_called_once_with("sub_test_999", cancel_at_period_end=True)


@pytest.mark.anyio
async def test_criar_checkout_infinitepay(client):
    headers = await _criar_usuario_logado(client, email="infinitepay_checkout@test.com")
    resposta = await client.post(
        "/assinaturas/checkout/infinitepay",
        headers=headers,
        json={"plano": "pix_avulso"},
    )
    assert resposta.status_code == 200
    data = resposta.json()
    assert "checkout_url" in data
    assert "order_nsu" in data


@pytest.mark.anyio
async def test_webhook_infinitepay_ativa_plano_pro(client, db_session):
    headers = await _criar_usuario_logado(client, email="webhook_infpay@test.com")
    from app.models.usuario import Usuario
    user = db_session.query(Usuario).filter_by(email="webhook_infpay@test.com").first()
    assert user.plano == "FREE"

    order_nsu = f"user_{user.id}_12345678"
    payload = {
        "invoice_slug": "inv_test_123",
        "amount": 990,
        "paid_amount": 990,
        "capture_method": "pix",
        "transaction_nsu": "tx_test_999",
        "order_nsu": order_nsu,
    }

    resposta = await client.post("/assinaturas/webhook/infinitepay", json=payload)
    assert resposta.status_code == 200
    assert resposta.json() == {"success": True, "message": None}

    db_session.refresh(user)
    assert user.plano == "PRO"
    assert user.plano_expira_em is not None


@pytest.mark.anyio
async def test_gerar_pix_direto(client):
    headers = await _criar_usuario_logado(client, email="pix_direto@test.com")
    resposta = await client.post(
        "/assinaturas/pix/gerar",
        headers=headers,
        json={"plano": "pix_avulso"},
    )
    assert resposta.status_code == 200
    data = resposta.json()
    assert "qr_code_text" in data
    assert "qr_code_url" in data
    assert "order_nsu" in data
    assert data["valor_formatado"] == "R$ 9,99"


@pytest.mark.anyio
async def test_checar_pix_status(client, db_session):
    headers = await _criar_usuario_logado(client, email="pix_check@test.com")
    from app.models.usuario import Usuario
    user = db_session.query(Usuario).filter_by(email="pix_check@test.com").first()

    # Primeiro checagem em conta FREE
    resp1 = await client.post(
        "/assinaturas/pix/checar",
        headers=headers,
        json={"order_nsu": f"user_{user.id}_9999"},
    )
    assert resp1.status_code == 200
    assert resp1.json()["pago"] is False

    # Simular ativação PRO
    user.plano = "PRO"
    db_session.commit()

    resp2 = await client.post(
        "/assinaturas/pix/checar",
        headers=headers,
        json={"order_nsu": f"user_{user.id}_9999"},
    )
    assert resp2.status_code == 200
    assert resp2.json()["pago"] is True
    assert resp2.json()["plano"] == "PRO"


@pytest.mark.anyio
async def test_usuario_criado_com_7_dias_trial_expira_em(client, db_session):
    from datetime import datetime, timezone
    from app.models.usuario import Usuario

    headers = await _criar_usuario_logado(client, email="trial_expira@test.com")
    user = db_session.query(Usuario).filter_by(email="trial_expira@test.com").first()

    assert user.plano == "FREE"
    assert user.plano_expira_em is not None

    exp = user.plano_expira_em.replace(tzinfo=timezone.utc) if user.plano_expira_em.tzinfo is None else user.plano_expira_em
    dias_restantes = (exp - datetime.now(timezone.utc)).total_seconds() / 86400
    assert 6.9 <= dias_restantes <= 7.1

    resp = await client.get("/assinaturas/status", headers=headers)
    assert resp.status_code == 200
    data = resp.json()
    assert data["em_trial"] is True
    assert data["dias_trial_restantes"] == 7


@pytest.mark.anyio
async def test_ativar_plano_pro_acumula_saldo_trial_restante(client, db_session):
    from datetime import datetime, timedelta, timezone
    from app.models.usuario import Usuario
    from app.services.assinatura_service import ativar_plano_pro

    headers = await _criar_usuario_logado(client, email="trial_acumula@test.com")
    user = db_session.query(Usuario).filter_by(email="trial_acumula@test.com").first()

    # Define que ele ainda tem exatamente 5 dias restantes de trial
    agora = datetime.now(timezone.utc)
    user.plano_expira_em = agora + timedelta(days=5)
    db_session.commit()

    # Assina plano mensal (30 dias)
    periodo_fim_ts = int((agora + timedelta(days=30)).timestamp())
    ativar_plano_pro(db_session, user.id, "sub_acumula_teste", periodo_fim_ts)

    db_session.refresh(user)
    assert user.plano == "PRO"

    # O novo plano deve expirar em aproximadamente 35 dias (30 dias do plano + 5 dias restantes de trial)
    exp = user.plano_expira_em.replace(tzinfo=timezone.utc) if user.plano_expira_em.tzinfo is None else user.plano_expira_em
    dias_totais = (exp - agora).total_seconds() / 86400
    assert 34.8 <= dias_totais <= 35.2


@pytest.mark.anyio
async def test_criar_portal_cliente_com_sucesso(client, db_session):
    headers = await _criar_usuario_logado(client, email="portal_user@test.com")

    mock_portal = MagicMock()
    mock_portal.url = "https://billing.stripe.com/p/session/test_session_123"

    mock_customer = MagicMock()
    mock_customer.id = "cus_portal_test"

    with patch("stripe.Customer.create", return_value=mock_customer), \
         patch("stripe.billing_portal.Session.create", return_value=mock_portal):
        resp = await client.post("/assinaturas/portal", headers=headers)
        assert resp.status_code == 200
        data = resp.json()
        assert data["portal_url"] == "https://billing.stripe.com/p/session/test_session_123"


@pytest.mark.anyio
async def test_status_assinatura_infinitepay_sem_renovacao_automatica(client, db_session):
    from datetime import datetime, timedelta, timezone
    from app.models.usuario import Usuario

    headers = await _criar_usuario_logado(client, email="inf_user@test.com")
    user = db_session.query(Usuario).filter_by(email="inf_user@test.com").first()

    # Simula ativação via InfinitePay
    user.plano = "PRO"
    user.stripe_subscription_id = "infinitepay_tx_999888"
    user.plano_expira_em = datetime.now(timezone.utc) + timedelta(days=30)
    db_session.commit()

    resp = await client.get("/assinaturas/status", headers=headers)
    assert resp.status_code == 200
    data = resp.json()

    assert data["plano"] == "PRO"
    assert data["gateway"] == "infinitepay"
    assert data["recorrente"] is False
    assert data["stripe_subscription_id"] is None
    assert data["cancel_at_period_end"] is False

    # Tentar abrir portal Stripe para conta InfinitePay deve falhar com 400
    resp_portal = await client.post("/assinaturas/portal", headers=headers)
    assert resp_portal.status_code == 400
    assert "InfinitePay" in resp_portal.json()["detail"]


@pytest.mark.anyio
async def test_renovacao_infinitepay_adiciona_mes_calendario(client, db_session):
    from datetime import datetime, timezone
    from app.models.usuario import Usuario
    from app.services.assinatura_service import confirmar_retorno_infinitepay

    headers = await _criar_usuario_logado(client, email="cal_renovacao@test.com")
    user = db_session.query(Usuario).filter_by(email="cal_renovacao@test.com").first()

    # Define que o plano vencia no futuro em 01/10/2027
    data_inicio = datetime(2027, 10, 1, 12, 0, 0, tzinfo=timezone.utc)
    user.plano = "PRO"
    user.plano_expira_em = data_inicio
    user.stripe_subscription_id = "infinitepay_tx_old"
    db_session.commit()

    # Faz novo pagamento de 1 mês via InfinitePay
    res = confirmar_retorno_infinitepay(db_session, user, order_nsu=f"user_{user.id}_123", plano="mensal")
    assert res["sucesso"] is True

    db_session.refresh(user)
    # Como outubro tem 31 dias, somando 1 mês calendário DEVE dar 01/11/2027 (e NÃO 31/10/2027)
    assert user.plano_expira_em.year == 2027
    assert user.plano_expira_em.month == 11
    assert user.plano_expira_em.day == 1
    assert user.plano_expira_em.hour == 12


@pytest.mark.anyio
async def test_confirmar_retorno_infinitepay_idempotente_evita_mes_infinito(client, db_session):
    from datetime import datetime, timezone
    from app.models.usuario import Usuario
    from app.services.assinatura_service import confirmar_retorno_infinitepay

    headers = await _criar_usuario_logado(client, email="idempotente_refresh@test.com")
    user = db_session.query(Usuario).filter_by(email="idempotente_refresh@test.com").first()

    data_base = datetime(2027, 10, 1, 12, 0, 0, tzinfo=timezone.utc)
    user.plano = "PRO"
    user.plano_expira_em = data_base
    db_session.commit()

    order_nsu_teste = f"user_{user.id}_repete"
    tx_nsu_teste = "tx_unica_998877"

    # Primeira chamada: deve processar e adicionar 1 mês (para 01/11/2027)
    res1 = confirmar_retorno_infinitepay(
        db_session, user, order_nsu=order_nsu_teste, transaction_nsu=tx_nsu_teste, plano="mensal"
    )
    assert res1["sucesso"] is True
    assert res1["ja_processado"] is False

    db_session.refresh(user)
    expiracao_apos_primeira = user.plano_expira_em
    assert expiracao_apos_primeira.year == 2027
    assert expiracao_apos_primeira.month == 11
    assert expiracao_apos_primeira.day == 1

    # Chamadas subsequentes (simulando 5 refreshes na página com a mesma URL de retorno):
    for _ in range(5):
        res_repete = confirmar_retorno_infinitepay(
            db_session, user, order_nsu=order_nsu_teste, transaction_nsu=tx_nsu_teste, plano="mensal"
        )
        assert res_repete["sucesso"] is True
        assert res_repete["ja_processado"] is True

        db_session.refresh(user)
        assert user.plano_expira_em == expiracao_apos_primeira


@pytest.mark.anyio
async def test_webhook_stripe_checkout_avulso_anual_ativa_12_meses(client, db_session):
    from app.models.usuario import Usuario

    headers = await _criar_usuario_logado(client, email="pix_anual@test.com")
    user = db_session.query(Usuario).filter_by(email="pix_anual@test.com").first()

    mock_event = {
        "type": "checkout.session.completed",
        "data": {
            "object": {
                "id": "cs_test_pix_anual_123",
                "customer": "cus_test_pix_anual",
                "subscription": None,
                "amount_total": 11990,
                "payment_method_types": ["pix"],
                "metadata": {
                    "usuario_id": str(user.id),
                    "price_id": settings.stripe_price_pix_avulso_anual,
                },
            }
        }
    }

    with patch("app.routers.assinaturas.processar_webhook_event", return_value=mock_event):
        res = await client.post(
            "/assinaturas/webhook",
            headers={"stripe-signature": "sig_test"},
            content=b"dummy_payload",
        )
        assert res.status_code == 200

    db_session.refresh(user)
    assert user.plano == "PRO"
    assert user.plano_expira_em is not None








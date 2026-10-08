"""Serviço de integração com Stripe para assinaturas PRO."""

from datetime import datetime, timedelta, timezone

import stripe
from sqlalchemy.orm import Session

from app.core.config import settings
from app.models.usuario import Usuario

stripe.api_key = settings.stripe_secret_key


def _obter_ou_criar_customer(db: Session, usuario: Usuario) -> str:
    """Retorna o stripe_customer_id do usuario, criando se necessario."""
    if usuario.stripe_customer_id:
        try:
            stripe.Customer.retrieve(usuario.stripe_customer_id)
            return usuario.stripe_customer_id
        except stripe.error.InvalidRequestError:
            # Customer não existe no Stripe (ex: criado em modo de teste ou removido)
            usuario.stripe_customer_id = None
            db.commit()

    customer = stripe.Customer.create(
        email=usuario.email,
        name=usuario.nome,
        metadata={"usuario_id": str(usuario.id)},
    )

    usuario.stripe_customer_id = customer.id
    db.commit()
    return customer.id


def _tratar_erro_stripe(err: Exception, price_id: str | None = None) -> None:
    """Converte exceções do Stripe em HTTPExceptions claras e amigáveis ao usuário."""
    from fastapi import HTTPException
    import logging

    logger = logging.getLogger("app.services.assinatura_service")
    logger.error(f"[Stripe Erro Checkout] {type(err).__name__}: {err}")

    if isinstance(err, HTTPException):
        raise err

    if isinstance(err, stripe.error.AuthenticationError):
        raise HTTPException(
            status_code=500,
            detail="Erro de autenticação com o provedor de pagamentos (Stripe). Verifique a chave de API no servidor."
        )

    err_str = str(err).lower()
    if "is not available to be purchased because its product is not active" in err_str:
        raise HTTPException(
            status_code=400,
            detail="O plano selecionado não está ativo ou foi arquivado no Stripe. Atualize as configurações de preços."
        )
    if "no such price" in err_str:
        raise HTTPException(
            status_code=400,
            detail=f"O plano configurado ({price_id or 'preço'}) não foi encontrado na sua conta Stripe ativa."
        )

    if isinstance(err, stripe.error.InvalidRequestError):
        msg = getattr(err, "user_message", None) or str(err)
        raise HTTPException(
            status_code=400,
            detail=f"Erro na requisição com o Stripe: {msg}"
        )

    if isinstance(err, stripe.error.StripeError):
        raise HTTPException(
            status_code=502,
            detail="O serviço de pagamentos da Stripe está temporariamente inacessível. Tente novamente em instantes."
        )

    raise HTTPException(
        status_code=500,
        detail="Erro interno ao inicializar o checkout. Tente novamente em instantes."
    )


def criar_checkout_session(db: Session, usuario: Usuario, price_id: str, origin: str | None = None) -> dict:
    """Cria uma Stripe Checkout Session (suporta assinatura recorrente e pagamento avulso/Pix)."""
    from fastapi import HTTPException
    import logging

    logger = logging.getLogger("app.services.assinatura_service")
    customer_id = _obter_ou_criar_customer(db, usuario)

    base_url = (origin or settings.frontend_url).rstrip("/")

    # Verificar o tipo de preço no Stripe (recorrente ou avulso)
    is_recurring = True
    try:
        price_obj = stripe.Price.retrieve(price_id)
        if price_obj.get("type") == "one_time":
            is_recurring = False
    except Exception:
        pass

    is_live_key = settings.stripe_secret_key.startswith("sk_live_")
    is_http = base_url.startswith("http://") and not base_url.startswith("https://")
    usar_hosted = is_http and is_live_key

    params = {
        "customer": customer_id,
        "ui_mode": "hosted" if usar_hosted else "embedded",
        "mode": "subscription" if is_recurring else "payment",
        "line_items": [{"price": price_id, "quantity": 1}],
        "allow_promotion_codes": True,
    }

    if usar_hosted:
        params["success_url"] = f"{base_url}/plano?assinatura=sucesso&session_id={{CHECKOUT_SESSION_ID}}"
        params["cancel_url"] = f"{base_url}/plano?assinatura=cancelada"
    else:
        params["return_url"] = f"{base_url}/plano?assinatura=sucesso&session_id={{CHECKOUT_SESSION_ID}}"

    if is_recurring:
        params["subscription_data"] = {"metadata": {"usuario_id": str(usuario.id)}}
    else:
        params["payment_intent_data"] = {"metadata": {"usuario_id": str(usuario.id), "price_id": price_id}}
        params["metadata"] = {"usuario_id": str(usuario.id), "price_id": price_id}

    pm_config = settings.stripe_payment_method_configuration.strip()
    if pm_config and pm_config.startswith("pmc_"):
        params["payment_method_configuration"] = pm_config

    try:
        session = stripe.checkout.Session.create(**params)
    except stripe.error.InvalidRequestError as err:
        err_str = str(err)
        # Se houver erro de payment_method_configuration inexistente/inválida, remove e tenta novamente
        if "payment_method_configuration" in err_str and "payment_method_configuration" in params:
            params.pop("payment_method_configuration", None)
            try:
                session = stripe.checkout.Session.create(**params)
            except Exception as retry_err:
                _tratar_erro_stripe(retry_err, price_id)
        # Se houver erro de customer inexistente (ex: vindo de teste), recria o customer e retenta
        elif "no such customer" in err_str.lower():
            usuario.stripe_customer_id = None
            db.commit()
            params["customer"] = _obter_ou_criar_customer(db, usuario)
            try:
                session = stripe.checkout.Session.create(**params)
            except Exception as retry_err:
                _tratar_erro_stripe(retry_err, price_id)
        else:
            _tratar_erro_stripe(err, price_id)
    except Exception as err:
        _tratar_erro_stripe(err, price_id)

    return {
        "client_secret": session.client_secret,
        "checkout_url": session.url
    }


def processar_webhook_event(payload: bytes, sig_header: str) -> dict:
    """Processa um evento de webhook do Stripe."""
    event = stripe.Webhook.construct_event(
        payload, sig_header, settings.stripe_webhook_secret
    )
    return event


import calendar


def adicionar_meses_calendario(dt: datetime, meses: int = 1) -> datetime:
    """Adiciona meses respeitando o calendário (ex: 01/10 + 1 mês = 01/11, 31/01 + 1 mês = 28/02)."""
    ano = dt.year + (dt.month + meses - 1) // 12
    mes = (dt.month + meses - 1) % 12 + 1
    dia = min(dt.day, calendar.monthrange(ano, mes)[1])
    return dt.replace(year=ano, month=mes, day=dia)


def ativar_plano_pro(
    db: Session,
    usuario_id: int,
    subscription_id: str | None,
    current_period_end: int | None = None,
    meses: int | None = None,
) -> None:
    """Marca o usuario como PRO com data de expiracao no calendario, acumulando vigencia existente."""
    from sqlalchemy import select

    usuario = db.execute(select(Usuario).where(Usuario.id == usuario_id)).scalar_one_or_none()
    if not usuario:
        return

    usuario.plano = "PRO"
    usuario.stripe_subscription_id = subscription_id

    agora = datetime.now(timezone.utc)
    is_infinitepay = bool(subscription_id and "infinitepay" in subscription_id.lower())

    if meses is not None and meses > 0:
        data_base = agora
        if usuario.plano_expira_em:
            exp_atual = usuario.plano_expira_em
            if exp_atual.tzinfo is None:
                exp_atual = exp_atual.replace(tzinfo=timezone.utc)
            if exp_atual > agora:
                data_base = exp_atual
        nova_expiracao = adicionar_meses_calendario(data_base, meses)
    elif is_infinitepay:
        qte_meses = 12 if (current_period_end and current_period_end - int(agora.timestamp()) > 100 * 86400) else 1
        data_base = agora
        if usuario.plano_expira_em:
            exp_atual = usuario.plano_expira_em
            if exp_atual.tzinfo is None:
                exp_atual = exp_atual.replace(tzinfo=timezone.utc)
            if exp_atual > agora:
                data_base = exp_atual
        nova_expiracao = adicionar_meses_calendario(data_base, qte_meses)
    elif current_period_end:
        nova_expiracao = datetime.fromtimestamp(current_period_end, tz=timezone.utc)
        if usuario.plano_expira_em:
            exp_atual = usuario.plano_expira_em
            if exp_atual.tzinfo is None:
                exp_atual = exp_atual.replace(tzinfo=timezone.utc)
            if exp_atual > agora:
                segundos_restantes = (exp_atual - agora).total_seconds()
                nova_expiracao = nova_expiracao + timedelta(seconds=segundos_restantes)
    else:
        nova_expiracao = adicionar_meses_calendario(agora, 1)

    usuario.plano_expira_em = nova_expiracao
    db.commit()


def desativar_plano_pro(db: Session, usuario_id: int) -> None:
    """Retorna o usuario para o plano FREE."""
    from sqlalchemy import select

    usuario = db.execute(select(Usuario).where(Usuario.id == usuario_id)).scalar_one_or_none()
    if not usuario:
        return

    usuario.plano = "FREE"
    usuario.plano_expira_em = None
    usuario.stripe_subscription_id = None
    db.commit()


def registrar_e_ativar_transacao_se_inedita(
    db: Session,
    usuario_id: int,
    gateway: str,
    tx_id: str,
    order_nsu: str | None = None,
    meses: int = 1,
) -> bool:
    """Verifica se a transação já foi processada antes (idempotência). Retorna True se ativou, False se já existia."""
    from sqlalchemy import select, or_
    from app.models.transacao_pagamento import TransacaoPagamento
    import logging

    logger = logging.getLogger("app.services.assinatura_service")

    # 1. Checa se essa tx_id ou order_nsu já foi registrada
    condicoes = [TransacaoPagamento.tx_id == tx_id]
    if order_nsu:
        condicoes.append(TransacaoPagamento.order_nsu == order_nsu)

    stmt = select(TransacaoPagamento).where(or_(*condicoes))
    ja_existe = db.execute(stmt).scalars().first()
    if ja_existe:
        logger.info(
            f"[IDEMPOTÊNCIA] Transação {tx_id} (order={order_nsu}) já foi processada para o usuário {ja_existe.usuario_id}. "
            "Ignorando repetição para evitar duplicação indevida de dias."
        )
        return False

    # 2. Checa se o próprio usuário já está com este subscription_id ativo
    u = db.execute(select(Usuario).where(Usuario.id == usuario_id)).scalar_one_or_none()
    if u and u.stripe_subscription_id == f"{gateway}_{tx_id}":
        logger.info(
            f"[IDEMPOTÊNCIA] Usuário {usuario_id} já está com o subscription_id {gateway}_{tx_id} ativo. "
            "Ignorando repetição."
        )
        return False

    # 3. Registra a nova transação
    transacao = TransacaoPagamento(
        usuario_id=usuario_id,
        gateway=gateway,
        tx_id=tx_id,
        order_nsu=order_nsu,
        meses=meses,
    )
    db.add(transacao)

    # 4. Ativa o plano somando os meses
    ativar_plano_pro(db, usuario_id, f"{gateway}_{tx_id}", meses=meses)
    return True


def cancelar_assinatura_stripe(subscription_id: str) -> None:
    """Cancela uma assinatura no Stripe (ao final do periodo)."""
    stripe.Subscription.modify(
        subscription_id,
        cancel_at_period_end=True,
    )


def criar_portal_session(db: Session, usuario: Usuario, origin: str | None = None) -> dict:
    """Cria uma sessão do Stripe Customer Portal para o cliente gerenciar ou cancelar assinatura."""
    from fastapi import HTTPException

    customer_id = _obter_ou_criar_customer(db, usuario)
    base_url = (origin or settings.frontend_url).rstrip("/")
    return_url = f"{base_url}/plano"

    try:
        session = stripe.billing_portal.Session.create(
            customer=customer_id,
            return_url=return_url,
        )
        return {"portal_url": session.url}
    except stripe.error.InvalidRequestError as err:
        error_msg = str(err)
        if "customer portal" in error_msg.lower() or "not active" in error_msg.lower() or "configuration" in error_msg.lower():
            raise HTTPException(
                status_code=400,
                detail="O Customer Portal precisa ser ativado no seu Stripe Dashboard (Configurações > Billing > Customer portal)."
            )
        raise HTTPException(status_code=400, detail=error_msg)



def obter_usuario_id_de_subscription(subscription: dict) -> int | None:
    """Extrai o usuario_id dos metadados de uma subscription."""
    metadata = subscription.get("metadata", {})
    uid = metadata.get("usuario_id")
    if uid:
        try:
            return int(uid)
        except (ValueError, TypeError):
            pass

    # Fallback: buscar pelo customer_id
    return None


def obter_usuario_por_customer_id(db: Session, customer_id: str) -> Usuario | None:
    """Busca um usuario pelo stripe_customer_id."""
    from sqlalchemy import select

    return db.execute(
        select(Usuario).where(Usuario.stripe_customer_id == customer_id)
    ).scalar_one_or_none()


def confirmar_retorno_checkout(
    db: Session,
    usuario: Usuario,
    session_id: str | None = None,
    order_nsu: str | None = None,
    transaction_nsu: str | None = None,
    plano: str | None = None,
) -> dict:
    """Confirma a ativação do plano PRO quando o usuário retorna da tela de checkout (Stripe ou legado)."""
    import logging

    logger = logging.getLogger("app.services.assinatura_service")
    target_user_id = usuario.id
    target_tx_id = session_id or transaction_nsu or order_nsu or "return_checkout"
    meses = 12 if (plano == "anual" or (order_nsu and "anual" in str(order_nsu))) else 1
    gateway = "stripe"

    # Se recebemos um session_id do Stripe (cs_...), verificamos o status na API do Stripe
    if session_id and session_id.startswith("cs_"):
        try:
            sess = stripe.checkout.Session.retrieve(session_id)
            if sess.get("subscription"):
                sub_id = sess["subscription"]
                sub = stripe.Subscription.retrieve(sub_id)
                ativar_plano_pro(db, target_user_id, sub_id, sub.get("current_period_end"))
                return {"sucesso": True, "plano": "PRO", "meses": 1, "dias": 30, "ja_processado": False}
            elif sess.get("payment_status") in ("paid", "no_payment_required") or sess.get("status") == "complete":
                amount_total = sess.get("amount_total") or 0
                if amount_total >= 10000:
                    meses = 12
                ativou = registrar_e_ativar_transacao_se_inedita(
                    db=db,
                    usuario_id=target_user_id,
                    gateway="stripe",
                    tx_id=session_id,
                    order_nsu=order_nsu,
                    meses=meses,
                )
                return {
                    "sucesso": True,
                    "plano": "PRO",
                    "meses": meses,
                    "dias": 365 if meses == 12 else 30,
                    "ja_processado": not ativou,
                }
        except Exception as e:
            logger.warning(f"[Confirmar Retorno Checkout] Erro ao consultar session no Stripe: {e}")

    # Fallback para transações legadas
    if "infinitepay" in str(target_tx_id).lower() or (order_nsu and "infinitepay" in str(order_nsu).lower()):
        gateway = "infinitepay"

    ativou = registrar_e_ativar_transacao_se_inedita(
        db=db,
        usuario_id=target_user_id,
        gateway=gateway,
        tx_id=target_tx_id,
        order_nsu=order_nsu,
        meses=meses,
    )

    msg_log = f"[PAGAMENTO RETORNO] usuario_id={target_user_id}, tx_id={target_tx_id}, gateway={gateway}, ativou_novo={ativou}, meses={meses}"
    logger.info(msg_log)

    return {
        "sucesso": True,
        "plano": "PRO",
        "meses": meses,
        "dias": 365 if meses == 12 else 30,
        "ja_processado": not ativou,
    }


# Alias para compatibilidade reversa com chamadas legadas
confirmar_retorno_infinitepay = confirmar_retorno_checkout






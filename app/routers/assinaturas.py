"""Rotas de assinatura PRO (Stripe)."""

import math
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, Header, HTTPException, Request
from sqlalchemy.orm import Session

from app.core.config import settings
from app.database.session import get_db
from app.dependencies import get_usuario_logado
from app.models.usuario import Usuario
from app.schemas.assinatura import (
    AssinaturaStatusResposta,
    ChecarPixEntrada,
    ChecarPixResposta,
    CheckoutInfinitepayResposta,
    CheckoutResposta,
    CriarCheckoutEntrada,
    CriarCheckoutInfinitepayEntrada,
    CriarPixDiretoEntrada,
    PixDiretoResposta,
    PortalClienteResposta,
)
from app.services.assinatura_service import (
    ativar_plano_pro,
    cancelar_assinatura_stripe,
    checar_status_pix,
    confirmar_retorno_infinitepay,
    criar_checkout_infinitepay,
    criar_checkout_session,
    criar_portal_session,
    desativar_plano_pro,
    gerar_pix_direto,
    obter_usuario_id_de_subscription,
    obter_usuario_por_customer_id,
    processar_webhook_event,
    processar_webhook_infinitepay,
    registrar_e_ativar_transacao_se_inedita,
)



router = APIRouter(prefix="/assinaturas", tags=["assinaturas"])


@router.post("/checkout", response_model=CheckoutResposta)
def rota_criar_checkout(
    dados: CriarCheckoutEntrada,
    request: Request,
    db: Session = Depends(get_db),
    usuario: Usuario = Depends(get_usuario_logado),
):
    """Cria uma sessão de checkout do Stripe e retorna a URL."""
    if dados.price_id and dados.price_id.startswith("prod_"):
        raise HTTPException(
            status_code=400,
            detail=f"O ID '{dados.price_id}' configurado é um ID de Produto (prod_). Por favor, use o ID do Preço (price_...) gerado dentro desse produto no Stripe."
        )

    prices_validos = [
        settings.stripe_price_mensal,
        settings.stripe_price_anual,
        settings.stripe_price_pix_avulso,
        settings.stripe_price_pix_avulso_anual,
    ]
    prices_validos = [p for p in prices_validos if p]
    if dados.price_id not in prices_validos:
        raise HTTPException(status_code=400, detail="Plano invalido")

    # Extrair origem real da requisição (necessário para celular via IP local ou túnel Cloudflare)
    origin_header = request.headers.get("origin") or request.headers.get("referer")
    request_origin = None
    if origin_header:
        from urllib.parse import urlparse
        parsed = urlparse(origin_header)
        request_origin = f"{parsed.scheme}://{parsed.netloc}"

    res = criar_checkout_session(db, usuario, dados.price_id, origin=request_origin)
    return CheckoutResposta(
        client_secret=res["client_secret"],
        checkout_url=res.get("checkout_url")
    )


@router.get("/status", response_model=AssinaturaStatusResposta)
def rota_status_assinatura(
    db: Session = Depends(get_db),
    usuario: Usuario = Depends(get_usuario_logado),
):
    """Retorna o status da assinatura do usuario."""
    em_trial = False
    dias_trial_restantes = 0
    agora = datetime.now(timezone.utc)
    cancel_at_period_end = False
    recorrente = False
    gateway = None

    raw_sub = (usuario.stripe_subscription_id or "").strip()
    is_infinitepay = "infinitepay" in raw_sub.lower()

    if is_infinitepay:
        gateway = "infinitepay"
        recorrente = False
        sub_id = None
    elif raw_sub.startswith("sub_"):
        gateway = "stripe"
        recorrente = True
        sub_id = raw_sub
    else:
        gateway = "stripe" if usuario.stripe_customer_id else None
        recorrente = False
        sub_id = None

    # Se não for InfinitePay e não tem sub_id salvo, verifica se há assinatura ativa no Stripe
    if not is_infinitepay and not sub_id and usuario.stripe_customer_id:
        try:
            import stripe as stripe_lib
            subs = stripe_lib.Subscription.list(customer=usuario.stripe_customer_id, limit=1)
            if subs and subs.data:
                sub_id = subs.data[0].id
                usuario.stripe_subscription_id = sub_id
                gateway = "stripe"
                recorrente = True
                db.commit()
        except Exception:
            pass

    if sub_id:
        try:
            import stripe as stripe_lib
            sub = stripe_lib.Subscription.retrieve(sub_id)
            if sub.get("cancel_at_period_end"):
                cancel_at_period_end = True
                recorrente = False
            if sub.get("status") in ("canceled", "unpaid", "incomplete_expired"):
                desativar_plano_pro(db, usuario.id)
                usuario.plano = "FREE"
                usuario.stripe_subscription_id = None
                sub_id = None
                recorrente = False
        except Exception:
            pass

    # Se for PRO avulso (InfinitePay ou Pix avulso) e a vigência expirou
    if usuario.plano == "PRO" and not recorrente and usuario.plano_expira_em:
        exp = usuario.plano_expira_em
        if exp.tzinfo is None:
            exp = exp.replace(tzinfo=timezone.utc)
        if exp < agora:
            desativar_plano_pro(db, usuario.id)
            usuario.plano = "FREE"
            usuario.stripe_subscription_id = None
            is_infinitepay = False
            gateway = None

    if usuario.plano == "FREE":
        if usuario.plano_expira_em:
            exp = usuario.plano_expira_em
            if exp.tzinfo is None:
                exp = exp.replace(tzinfo=timezone.utc)
            if exp > agora:
                em_trial = True
                segundos = (exp - agora).total_seconds()
                dias_trial_restantes = min(7, max(1, math.ceil(segundos / 86400)))
        elif usuario.data_criacao:
            dt_criacao = usuario.data_criacao
            if dt_criacao.tzinfo is None:
                dt_criacao = dt_criacao.replace(tzinfo=timezone.utc)
            dias = (agora - dt_criacao).days
            if dias <= 7:
                em_trial = True
                dias_trial_restantes = max(0, 7 - dias)

    return AssinaturaStatusResposta(
        plano=usuario.plano,
        plano_expira_em=usuario.plano_expira_em,
        stripe_subscription_id=sub_id,
        em_trial=em_trial,
        dias_trial_restantes=dias_trial_restantes,
        stripe_publishable_key=settings.stripe_publishable_key,
        cancel_at_period_end=cancel_at_period_end,
        gateway=gateway,
        recorrente=recorrente,
    )


@router.post("/cancelar")
def rota_cancelar_assinatura(
    usuario: Usuario = Depends(get_usuario_logado),
):
    """Cancela a assinatura PRO (encerra ao final do periodo pago)."""
    raw_sub = (usuario.stripe_subscription_id or "").strip()
    if not raw_sub or not raw_sub.startswith("sub_"):
        raise HTTPException(status_code=400, detail="Nenhuma assinatura ativa no Stripe")

    cancelar_assinatura_stripe(raw_sub)
    return {"mensagem": "Assinatura sera cancelada ao final do periodo atual."}


@router.post("/portal", response_model=PortalClienteResposta)
def rota_criar_portal_cliente(
    request: Request,
    db: Session = Depends(get_db),
    usuario: Usuario = Depends(get_usuario_logado),
):
    """Cria uma sessão do Stripe Customer Portal para o usuário gerenciar ou cancelar sua assinatura."""
    raw_sub = (usuario.stripe_subscription_id or "").strip()
    if "infinitepay" in raw_sub.lower():
        raise HTTPException(
            status_code=400,
            detail="Sua assinatura foi ativada via InfinitePay (Pix) e não possui gerenciamento no Stripe."
        )

    origin_header = request.headers.get("origin") or request.headers.get("referer")
    request_origin = None
    if origin_header:
        from urllib.parse import urlparse
        parsed = urlparse(origin_header)
        request_origin = f"{parsed.scheme}://{parsed.netloc}"

    res = criar_portal_session(db, usuario, origin=request_origin)
    return PortalClienteResposta(portal_url=res["portal_url"])


@router.post("/checkout/infinitepay", response_model=CheckoutInfinitepayResposta)
def rota_criar_checkout_infinitepay(
    dados: CriarCheckoutInfinitepayEntrada,
    request: Request,
    db: Session = Depends(get_db),
    usuario: Usuario = Depends(get_usuario_logado),
):
    """Cria um link de checkout da InfinitePay (Pix / Cartão)."""
    origin_header = request.headers.get("origin") or request.headers.get("referer")
    request_origin = None
    if origin_header:
        from urllib.parse import urlparse
        parsed = urlparse(origin_header)
        request_origin = f"{parsed.scheme}://{parsed.netloc}"

    res = criar_checkout_infinitepay(db, usuario, dados.plano, origin=request_origin)
    return CheckoutInfinitepayResposta(
        checkout_url=res["checkout_url"],
        order_nsu=res.get("order_nsu"),
    )


@router.get("/precos")
def rota_listar_precos():
    """Retorna os IDs de preço e dados de checkout para o frontend."""
    pix_mensal_price = settings.stripe_price_pix_avulso or settings.stripe_price_mensal
    pix_anual_price = settings.stripe_price_pix_avulso_anual or settings.stripe_price_anual
    return {
        "mensal": {
            "price_id": settings.stripe_price_mensal,
            "valor": "R$ 14,90/mês",
        },
        "anual": {
            "price_id": settings.stripe_price_anual,
            "valor": "R$ 119,90/ano (~R$ 9,99/mês)",
        },
        "pix_mensal": {
            "price_id": pix_mensal_price,
            "valor": "R$ 14,90 (30 dias via Pix)",
        },
        "pix_anual": {
            "price_id": pix_anual_price,
            "valor": "R$ 119,90 (1 ano via Pix)",
        },
        "stripe_publishable_key": settings.stripe_publishable_key,
    }



@router.post("/webhook")
async def rota_stripe_webhook(
    request: Request,
    stripe_signature: str = Header(alias="stripe-signature"),
    db: Session = Depends(get_db),
):
    """Recebe eventos do Stripe via webhook."""
    payload = await request.body()

    try:
        event = processar_webhook_event(payload, stripe_signature)
    except Exception:
        raise HTTPException(status_code=400, detail="Webhook inválido")

    event_type = event["type"]
    data_obj = event["data"]["object"]

    if event_type == "checkout.session.completed":
        subscription_id = data_obj.get("subscription")
        if subscription_id:
            # Assinatura Recorrente
            import stripe as stripe_lib
            sub = stripe_lib.Subscription.retrieve(subscription_id)
            usuario_id = obter_usuario_id_de_subscription(sub)

            if not usuario_id:
                customer_id = data_obj.get("customer")
                u = obter_usuario_por_customer_id(db, customer_id)
                if u:
                    usuario_id = u.id

            if usuario_id:
                ativar_plano_pro(db, usuario_id, subscription_id, sub["current_period_end"])
        else:
            # Pagamento Avulso (Pix ou Cartão Avulso)
            metadata = data_obj.get("metadata", {})
            usuario_id = metadata.get("usuario_id")
            if not usuario_id:
                customer_id = data_obj.get("customer")
                u = obter_usuario_por_customer_id(db, customer_id)
                if u:
                    usuario_id = u.id
            else:
                try:
                    usuario_id = int(usuario_id)
                except (ValueError, TypeError):
                    usuario_id = None

            if usuario_id:
                session_id = data_obj.get("id") or f"stripe_session_{usuario_id}"
                price_id = metadata.get("price_id")
                amount_total = data_obj.get("amount_total") or 0
                is_anual = (
                    price_id in (settings.stripe_price_anual, settings.stripe_price_pix_avulso_anual)
                    or amount_total >= 10000
                )
                meses = 12 if is_anual else 1
                registrar_e_ativar_transacao_se_inedita(
                    db,
                    usuario_id=usuario_id,
                    tx_id=session_id,
                    gateway="stripe",
                    meses=meses,
                )

    elif event_type == "invoice.payment_succeeded":
        subscription_id = data_obj.get("subscription")
        if subscription_id:
            import stripe as stripe_lib
            sub = stripe_lib.Subscription.retrieve(subscription_id)
            usuario_id = obter_usuario_id_de_subscription(sub)

            if not usuario_id:
                customer_id = data_obj.get("customer")
                u = obter_usuario_por_customer_id(db, customer_id)
                if u:
                    usuario_id = u.id

            if usuario_id:
                ativar_plano_pro(db, usuario_id, subscription_id, sub["current_period_end"])

    elif event_type in (
        "customer.subscription.deleted",
        "customer.subscription.paused",
    ):
        subscription_id = data_obj.get("id")
        usuario_id = obter_usuario_id_de_subscription(data_obj)

        if not usuario_id:
            customer_id = data_obj.get("customer")
            u = obter_usuario_por_customer_id(db, customer_id)
            if u:
                usuario_id = u.id

        if usuario_id:
            desativar_plano_pro(db, usuario_id)

    elif event_type == "customer.subscription.updated":
        subscription_id = data_obj.get("id")
        usuario_id = obter_usuario_id_de_subscription(data_obj)

        if not usuario_id:
            customer_id = data_obj.get("customer")
            u = obter_usuario_por_customer_id(db, customer_id)
            if u:
                usuario_id = u.id

        if usuario_id:
            status = data_obj.get("status")
            if status in ("canceled", "unpaid", "incomplete_expired"):
                desativar_plano_pro(db, usuario_id)
            elif status == "active":
                period_end = data_obj.get("current_period_end")
                if period_end:
                    ativar_plano_pro(db, usuario_id, subscription_id, period_end)

    return {"status": "ok"}


@router.post("/webhook/infinitepay")
async def rota_infinitepay_webhook(
    request: Request,
    db: Session = Depends(get_db),
):
    """Recebe notificações de pagamento da InfinitePay via Webhook."""
    from fastapi.responses import JSONResponse

    try:
        payload = await request.json()
    except Exception:
        return JSONResponse(
            status_code=400,
            content={"success": False, "message": "Payload JSON inválido"},
        )

    res = processar_webhook_infinitepay(db, payload)
    if not res.get("success"):
        return JSONResponse(
            status_code=400,
            content={"success": False, "message": res.get("message", "Erro ao processar webhook")},
        )

    return {"success": True, "message": None}


@router.post("/pix/gerar", response_model=PixDiretoResposta)
def rota_gerar_pix_direto(
    dados: CriarPixDiretoEntrada,
    request: Request,
    db: Session = Depends(get_db),
    usuario: Usuario = Depends(get_usuario_logado),
):
    """Gera dados do QR Code e código Copia e Cola do Pix para exibição nativa no app."""
    origin_header = request.headers.get("origin") or request.headers.get("referer")
    request_origin = None
    if origin_header:
        from urllib.parse import urlparse
        parsed = urlparse(origin_header)
        request_origin = f"{parsed.scheme}://{parsed.netloc}"

    res = gerar_pix_direto(db, usuario, dados.plano, origin=request_origin)
    return PixDiretoResposta(
        qr_code_text=res["qr_code_text"],
        qr_code_url=res["qr_code_url"],
        order_nsu=res["order_nsu"],
        valor_formatado=res["valor_formatado"],
        expires_at=res.get("expires_at"),
        checkout_url_fallback=res.get("checkout_url_fallback"),
    )


@router.post("/pix/checar", response_model=ChecarPixResposta)
def rota_checar_pix(
    dados: ChecarPixEntrada,
    db: Session = Depends(get_db),
    usuario: Usuario = Depends(get_usuario_logado),
):
    """Checa o status de pagamento do Pix para o order_nsu."""
    res = checar_status_pix(db, usuario, dados.order_nsu)
    return ChecarPixResposta(
        pago=res["pago"],
        plano=res["plano"],
    )


@router.post("/confirmar-retorno")
def rota_confirmar_retorno(
    request: Request,
    db: Session = Depends(get_db),
    usuario: Usuario = Depends(get_usuario_logado),
):
    """Confirma a ativacao do plano PRO quando o usuario retorna do checkout."""
    order_nsu = request.query_params.get("order_nsu")
    transaction_nsu = request.query_params.get("transaction_nsu") or request.query_params.get("slug")
    res = confirmar_retorno_infinitepay(db, usuario, order_nsu=order_nsu, transaction_nsu=transaction_nsu)
    return res




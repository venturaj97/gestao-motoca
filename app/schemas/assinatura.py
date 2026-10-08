from datetime import datetime
from typing import Optional

from pydantic import BaseModel


class CriarCheckoutEntrada(BaseModel):
    price_id: str


class CheckoutResposta(BaseModel):
    client_secret: Optional[str] = None
    checkout_url: Optional[str] = None


class ConfirmarRetornoResposta(BaseModel):
    sucesso: bool
    plano: str
    meses: int = 1
    dias: int = 30
    ja_processado: bool = False



class AssinaturaStatusResposta(BaseModel):
    plano: str
    plano_expira_em: Optional[datetime] = None
    stripe_subscription_id: Optional[str] = None
    em_trial: bool = False
    dias_trial_restantes: int = 0
    stripe_publishable_key: str = ""
    cancel_at_period_end: bool = False
    gateway: Optional[str] = None
    recorrente: bool = False


class PortalClienteResposta(BaseModel):
    portal_url: str


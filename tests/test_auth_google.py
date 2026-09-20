"""Testes do fluxo de autenticação com Google (Google Identity Services)."""
from unittest.mock import patch
import pytest
from httpx import AsyncClient
from sqlalchemy.orm import Session

from app.models.usuario import Usuario
from app.core.security import gerar_hash_senha


@pytest.mark.anyio
async def test_login_google_token_invalido(client: AsyncClient):
    """Token fraudulento ou expirado deve ser rejeitado com 401."""
    with patch("google.oauth2.id_token.verify_oauth2_token", side_effect=ValueError("Token invalid")):
        resp = await client.post("/auth/google", json={"credential": "token_falso_123"})
        assert resp.status_code == 401
        assert "Token do Google inválido" in resp.json()["detail"]


@pytest.mark.anyio
async def test_login_google_usuario_novo(client: AsyncClient, db_session: Session):
    """Usuário inédito do Google deve ser cadastrado automaticamente com email confirmado."""
    email_teste = "motoboy_google_novo@gmail.com"

    mock_id_info = {
        "email": email_teste,
        "name": "Piloto Google Teste",
        "sub": "google_uid_123456",
        "email_verified": True,
    }

    with patch("google.oauth2.id_token.verify_oauth2_token", return_value=mock_id_info):
        resp = await client.post("/auth/google", json={"credential": "google_token_valido_novo"})
        assert resp.status_code == 200
        dados = resp.json()
        assert "access_token" in dados
        assert "refresh_token" in dados
        assert dados["token_type"] == "bearer"

    # Confere no banco de dados da sessão de teste
    usuario_criado = db_session.query(Usuario).filter(Usuario.email == email_teste).first()
    assert usuario_criado is not None
    assert usuario_criado.nome == "Piloto Google Teste"
    assert usuario_criado.email_confirmado is True
    assert usuario_criado.plano == "FREE"


@pytest.mark.anyio
async def test_login_google_usuario_existente(client: AsyncClient, db_session: Session):
    """Usuário já existente deve autenticar normalmente e ter email_confirmado atualizado para True."""
    email_teste = "motoboy_google_existente@gmail.com"

    usuario_existente = Usuario(
        nome="Piloto Antigo",
        email=email_teste,
        senha=gerar_hash_senha("senha123456"),
        email_confirmado=False,
        plano="FREE",
    )
    db_session.add(usuario_existente)
    db_session.commit()
    db_session.refresh(usuario_existente)

    mock_id_info = {
        "email": email_teste,
        "name": "Piloto Antigo Atualizado",
        "sub": "google_uid_999999",
        "email_verified": True,
    }

    with patch("google.oauth2.id_token.verify_oauth2_token", return_value=mock_id_info):
        resp = await client.post("/auth/google", json={"credential": "google_token_valido_existente"})
        assert resp.status_code == 200
        dados = resp.json()
        assert "access_token" in dados
        assert "refresh_token" in dados

    db_session.refresh(usuario_existente)
    assert usuario_existente.email_confirmado is True

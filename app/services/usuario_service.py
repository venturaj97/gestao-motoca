from datetime import datetime, timedelta, timezone
from sqlalchemy.orm import Session
from sqlalchemy import select

from app.models.usuario import Usuario
from app.schemas.usuario import UsuarioCriar
from app.core.security import gerar_hash_senha, verificar_senha
from app.services.categoria_service import garantir_categorias_iniciais_usuario


def criar_usuario(db: Session, dados: UsuarioCriar) -> Usuario:
    email_normalizado = dados.email.lower()

    # valida email unico
    existe = db.execute(select(Usuario).where(Usuario.email == email_normalizado)).scalar_one_or_none()
    if existe:
        raise ValueError("email_ja_cadastrado")

    senha_bytes = dados.senha.encode("utf-8")
    if len(senha_bytes) > 72:
        raise ValueError("senha_maior_que_72_bytes")

    agora = datetime.now(timezone.utc)
    usuario = Usuario(
        nome=dados.nome,
        email=email_normalizado,
        senha=gerar_hash_senha(dados.senha),
        plano="FREE",
        plano_expira_em=agora + timedelta(days=7),
    )

    db.add(usuario)
    db.flush()
    garantir_categorias_iniciais_usuario(db, usuario.id)
    db.commit()
    db.refresh(usuario)
    return usuario


def autenticar_usuario(db: Session, email: str, senha: str) -> Usuario:
    email_normalizado = email.lower()
    usuario = db.execute(
        select(Usuario).where(Usuario.email == email_normalizado)
    ).scalar_one_or_none()

    if not usuario:
        raise ValueError("credenciais_invalidas")

    if not verificar_senha(senha, usuario.senha):
        raise ValueError("credenciais_invalidas")

    return usuario


def autenticar_ou_criar_usuario_google(db: Session, email: str, nome: str) -> Usuario:
    """Busca o usuario pelo email do Google ou cria uma nova conta com email_confirmado=True."""
    import secrets

    email_normalizado = email.strip().lower()
    usuario = db.execute(
        select(Usuario).where(Usuario.email == email_normalizado)
    ).scalar_one_or_none()

    if usuario:
        if not usuario.email_confirmado:
            usuario.email_confirmado = True
            db.commit()
            db.refresh(usuario)
        return usuario

    agora = datetime.now(timezone.utc)
    senha_aleatoria = secrets.token_urlsafe(24)
    novo_usuario = Usuario(
        nome=nome.strip() or "Piloto",
        email=email_normalizado,
        senha=gerar_hash_senha(senha_aleatoria),
        email_confirmado=True,
        plano="FREE",
        plano_expira_em=agora + timedelta(days=7),
    )
    db.add(novo_usuario)
    db.flush()
    garantir_categorias_iniciais_usuario(db, novo_usuario.id)
    db.commit()
    db.refresh(novo_usuario)
    return novo_usuario


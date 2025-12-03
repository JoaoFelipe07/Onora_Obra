import logging
from typing import Optional

from app.core.config import settings
from app.core.security import hash_password, verify_password
from app.models.database import SessionLocal
from app.models.models import User

logger = logging.getLogger(__name__)


def _normalise_email(email: str) -> str:
    return email.strip().lower()


def _resolve_password_hash(plain_password: Optional[str], password_hash: Optional[str]) -> Optional[str]:
    if password_hash:
        return password_hash
    if plain_password:
        return hash_password(plain_password)
    return None


def ensure_initial_admin() -> None:
    email = settings.initial_admin_email
    if not email:
        return

    provided_plain = settings.initial_admin_password
    provided_hash = settings.initial_admin_password_hash
    password_hash = _resolve_password_hash(provided_plain, provided_hash)
    if not password_hash:
        logger.warning('INITIAL_ADMIN_EMAIL definido, mas nenhuma senha ou hash foi fornecido; ignorando criação do admin.')
        return

    normalised_email = _normalise_email(email)
    desired_name = settings.initial_admin_name or 'Admin Demo'

    with SessionLocal() as session:
        user = session.query(User).filter(User.email == normalised_email).first()
        if user:
            updates = []
            if user.name != desired_name:
                user.name = desired_name
                updates.append('nome')
            if not user.is_active:
                user.is_active = True
                updates.append('ativo')
            if not user.is_superuser:
                user.is_superuser = True
                updates.append('permissão')
            if provided_plain:
                if not verify_password(provided_plain, user.hashed_password):
                    user.hashed_password = hash_password(provided_plain)
                    updates.append('senha')
            elif provided_hash and user.hashed_password != provided_hash:
                user.hashed_password = provided_hash
                updates.append('senha')
            session.commit()

            if updates:
                logger.info('Usuário admin inicial atualizado (%s).', ', '.join(updates))
            else:
                logger.info('Usuário admin inicial já presente; nenhuma alteração necessária.')
            return

        user = User(
            name=desired_name,
            email=normalised_email,
            hashed_password=password_hash,
            is_active=True,
            is_superuser=True,
        )
        session.add(user)
        session.commit()
        logger.info('Usuário admin inicial criado com sucesso.')

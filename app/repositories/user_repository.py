"""Repository pour la persistance et les requêtes des Utilisateurs et codes OTP."""
from datetime import datetime, timezone
from typing import Sequence
import uuid

from sqlalchemy import or_, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.enums import OtpPurpose, RoleStatus, UserStatus
from app.models.user import EntityRole, OtpCode, User
from app.repositories.base import BaseRepository


class UserRepository(BaseRepository[User]):
    """Gestion des requêtes SQL pour les utilisateurs et l'authentification."""

    def __init__(self, db: AsyncSession) -> None:
        super().__init__(User, db)

    async def get_by_phone(self, phone: str) -> User | None:
        """Trouve un utilisateur par son numéro de téléphone."""
        stmt = select(User).where(User.phone == phone)
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def get_by_email(self, email: str) -> User | None:
        """Trouve un utilisateur par son adresse email."""
        stmt = select(User).where(User.email == email.lower())
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def get_by_identifier(self, identifier: str) -> User | None:
        """Trouve un utilisateur par téléphone OU par email."""
        stmt = select(User).where(
            or_(User.phone == identifier, User.email == identifier.lower())
        )
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def get_with_roles(self, user_id: uuid.UUID) -> User | None:
        """Charge un utilisateur avec tous ses rôles contextuels actifs."""
        stmt = (
            select(User)
            .where(User.id == user_id)
            .options(
                selectinload(
                    User.entity_roles.and_(EntityRole.status == RoleStatus.ACTIF)
                )
            )
        )
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    # ==========================================================================
    # Gestion des codes OTP
    # ==========================================================================

    async def create_otp(
        self,
        identifier: str,
        purpose: OtpPurpose,
        code_hash: str,
        expires_at: datetime,
    ) -> OtpCode:
        """Enregistre un nouveau code OTP hashé."""
        otp = OtpCode(
            identifier=identifier,
            purpose=purpose,
            code_hash=code_hash,
            expires_at=expires_at,
            attempts=0,
        )
        self.db.add(otp)
        await self.db.flush()
        await self.db.refresh(otp)
        return otp

    async def get_active_otp(
        self, identifier: str, purpose: OtpPurpose
    ) -> OtpCode | None:
        """Récupère le dernier code OTP non consommé et non expiré pour un identifiant."""
        now = datetime.now(timezone.utc)
        stmt = (
            select(OtpCode)
            .where(
                OtpCode.identifier == identifier,
                OtpCode.purpose == purpose,
                OtpCode.consumed_at.is_(None),
                OtpCode.expires_at > now,
            )
            .order_by(OtpCode.created_at.desc())
            .limit(1)
        )
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def increment_otp_attempts(self, otp: OtpCode) -> int:
        """Incrémente le compteur d'échecs d'un OTP."""
        otp.attempts += 1
        await self.db.flush()
        return otp.attempts

    async def consume_otp(self, otp: OtpCode) -> None:
        """Marque un code OTP comme consommé pour interdire toute réutilisation."""
        otp.consumed_at = datetime.now(timezone.utc)
        await self.db.flush()

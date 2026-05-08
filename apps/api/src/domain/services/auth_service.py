"""Authentication service: business logic for register/login/refresh."""
from datetime import datetime, timedelta, UTC
from uuid import UUID, uuid4

from src.core.config import Settings
from src.domain.exceptions import (
    InvalidCredentialsError,
    InvalidTokenError,
    UserAlreadyExistsError,
    UserInactiveError,
)
from src.domain.models import (
    AuthResponse,
    LoginRequest,
    RegisterRequest,
    TokenPair,
    User,
    UserResponse,
)
from src.infrastructure.auth import jwt as jwt_utils
from src.infrastructure.auth import password as pwd
from src.infrastructure.repositories.refresh_token_repository import (
    RefreshTokenRepository,
)
from src.infrastructure.repositories.user_repository import UserRepository


class AuthService:
    def __init__(
        self,
        user_repo: UserRepository,
        token_repo: RefreshTokenRepository,
        settings: Settings,
    ):
        self.user_repo = user_repo
        self.token_repo = token_repo
        self.settings = settings

    async def register(self, request: RegisterRequest) -> AuthResponse:
        existing = await self.user_repo.get_by_email(request.email)
        if existing:
            raise UserAlreadyExistsError(f"Email {request.email} already registered")

        user_id = uuid4()
        password_hash = pwd.hash_password(
            request.password, rounds=self.settings.bcrypt_rounds
        )

        user = await self.user_repo.create(
            id=user_id,
            email=request.email,
            password_hash=password_hash,
            role="employee",
        )

        tokens = await self._issue_tokens(user.id, user.role)
        return AuthResponse(
            user=UserResponse(
                id=user.id, email=user.email, role=user.role, created_at=user.created_at
            ),
            tokens=tokens,
        )

    async def login(self, request: LoginRequest) -> AuthResponse:
        user = await self.user_repo.get_by_email(request.email)
        if not user:
            raise InvalidCredentialsError("Invalid email or password")

        full_user = await self.user_repo.get_with_password(user.id)
        if not full_user or not pwd.verify_password(
            request.password, full_user["password_hash"]
        ):
            raise InvalidCredentialsError("Invalid email or password")

        if not user.is_active:
            raise UserInactiveError("Account is inactive")

        tokens = await self._issue_tokens(user.id, user.role)
        return AuthResponse(
            user=UserResponse(
                id=user.id, email=user.email, role=user.role, created_at=user.created_at
            ),
            tokens=tokens,
        )

    async def refresh(self, refresh_token: str) -> TokenPair:
        token_hash = jwt_utils.hash_token(refresh_token)
        record = await self.token_repo.get_by_hash(token_hash)

        if not record or record.revoked_at or record.expires_at < datetime.now(UTC):
            raise InvalidTokenError("Refresh token is invalid or expired")

        await self.token_repo.revoke(record.id)
        user = await self.user_repo.get(record.user_id)
        if not user or not user.is_active:
            raise UserInactiveError("User is inactive")

        return await self._issue_tokens(user.id, user.role)

    async def logout(self, refresh_token: str) -> None:
        token_hash = jwt_utils.hash_token(refresh_token)
        record = await self.token_repo.get_by_hash(token_hash)
        if record:
            await self.token_repo.revoke(record.id)

    async def _issue_tokens(self, user_id: UUID, role: str) -> TokenPair:
        access_token = jwt_utils.create_access_token(
            user_id=user_id,
            role=role,
            secret=self.settings.jwt_secret,
            ttl_minutes=self.settings.access_token_ttl_minutes,
        )
        refresh_token = jwt_utils.create_refresh_token()
        token_hash = jwt_utils.hash_token(refresh_token)

        await self.token_repo.create(
            user_id=user_id,
            token_hash=token_hash,
            expires_at=datetime.now(UTC)
            + timedelta(days=self.settings.refresh_token_ttl_days),
        )

        return TokenPair(
            access_token=access_token,
            refresh_token=refresh_token,
            expires_in=self.settings.access_token_ttl_minutes * 60,
        )

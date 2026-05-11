from datetime import datetime, timedelta
from typing import Optional
from jose import jwt
from passlib.context import CryptContext
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.models import User
from app.repositories import BaseRepository
from app.schemas.auth import UserCreate, UserUpdate, TokenData
from app.core.security import verify_password, get_password_hash

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


class AuthService:
    def __init__(self, db: AsyncSession):
        self.db = db
        self.user_repo = BaseRepository(User, db)

    async def authenticate_user(self, email: str, password: str) -> Optional[User]:
        # Since User is not using BaseRepository, implement directly
        from sqlalchemy import select
        query = select(User).where(User.email == email, User.is_active == True)
        result = await self.db.execute(query)
        user = result.scalar_one_or_none()

        if not user or not verify_password(password, user.password_hash):
            return None
        return user

    async def create_user(self, user_data: UserCreate) -> User:
        # Check if user already exists
        from sqlalchemy import select
        query = select(User).where(User.email == user_data.email)
        result = await self.db.execute(query)
        existing = result.scalar_one_or_none()

        if existing:
            raise ValueError("User with this email already exists")

        # Hash password
        hashed_password = get_password_hash(user_data.password)
        user_dict = user_data.model_dump()
        user_dict["password_hash"] = hashed_password
        del user_dict["password"]

        # Create user directly
        user = User(**user_dict)
        self.db.add(user)
        await self.db.flush()
        await self.db.refresh(user)
        return user

    async def update_user(self, user_id: int, user_data: UserUpdate) -> Optional[User]:
        user = await self.user_repo.get(user_id)
        if not user:
            return None

        update_data = user_data.model_dump(exclude_unset=True)
        if "password" in update_data:
            update_data["password_hash"] = get_password_hash(update_data["password"])
            del update_data["password"]

        return await self.user_repo.update(user, update_data)

    async def get_user_by_id(self, user_id: int) -> Optional[User]:
        return await self.user_repo.get(user_id)

    async def update_last_login(self, user_id: int) -> None:
        user = await self.user_repo.get(user_id)
        if user:
            user.last_login = datetime.utcnow()
            await self.db.flush()

    @staticmethod
    def create_access_token(data: dict, expires_delta: Optional[timedelta] = None):
        to_encode = data.copy()
        if expires_delta:
            expire = datetime.utcnow() + expires_delta
        else:
            expire = datetime.utcnow() + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
        to_encode.update({"exp": expire})
        encoded_jwt = jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)
        return encoded_jwt

    @staticmethod
    def create_refresh_token(data: dict):
        to_encode = data.copy()
        expire = datetime.utcnow() + timedelta(minutes=settings.REFRESH_TOKEN_EXPIRE_MINUTES)
        to_encode.update({"exp": expire, "type": "refresh"})
        encoded_jwt = jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)
        return encoded_jwt

    @staticmethod
    def verify_token(token: str, token_type: str = "access") -> Optional[TokenData]:
        try:
            payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
            user_id: int = payload.get("sub")
            role: str = payload.get("role")
            token_type_claim: str = payload.get("type", "access")

            if token_type_claim != token_type:
                return None

            if user_id is None or role is None:
                return None

            return TokenData(user_id=user_id, role=role)
        except jwt.PyJWTError:
            return None

    async def refresh_access_token(self, refresh_token: str) -> Optional[str]:
        token_data = self.verify_token(refresh_token, "refresh")
        if not token_data:
            return None

        user = await self.get_user_by_id(token_data.user_id)
        if not user or not user.is_active:
            return None

        return self.create_access_token(
            data={"sub": str(user.id), "role": user.role}
        )
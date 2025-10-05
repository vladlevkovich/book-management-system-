from passlib.context import CryptContext
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.src.models import User


class UserRepository:
    def __init__(self, session: AsyncSession):
        self.session = session
        self.pwd_context = CryptContext(
            schemes=["bcrypt"], deprecated="auto"
        )

    def __verify_password(self, password: str, hashed_password: str) -> bool:
        return self.pwd_context.verify(password, hashed_password)

    def __hash_password(self, password: str) -> str:
        return self.pwd_context.hash(password)

    async def create(self, user: User) -> User | None:
        print('password', user.password)
        user.password = self.__hash_password(user.password)
        self.session.add(user)
        await self.session.commit()
        await self.session.refresh(user)
        return user

    async def login(self, user: User) -> User | None:
        db_user = await self.get_user_by_email(user.email)
        if not db_user:
            return None

        if not self.__verify_password(user.password, db_user.password):
            return None

        return db_user

    async def get_user_by_email(self, email: str) -> User | None:
        user = await self.session.execute(select(User).where(User.email == email))
        return user.scalar_one_or_none()

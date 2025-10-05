from typing import Optional
from fastapi import HTTPException, status
from app.src.core import auth
from app.src.models import User
from app.src.repository import UserRepository
from app.src.schemas import RegisterSchema, LoginSchema, UserOut, UserLoginResponse, UserRegisterResponse, UserResponse


class UserService:
    def __init__(self, user_repository: UserRepository):
        self.user_repository = user_repository

    async def register_user(self, user_data: RegisterSchema) -> User:
        """Register new user"""
        # Check if user already exists
        existing_user = await self.user_repository.get_user_by_email(user_data.email)
        if existing_user:
            raise HTTPException(
                detail="User with this email already exists",
                status_code=status.HTTP_409_CONFLICT
            )

        # Create new user
        user = User(
            email=user_data.email,
            password=user_data.password,
        )
        created_user = await self.user_repository.create(user)

        return UserRegisterResponse(
            user=UserResponse(
                id=created_user.id,
                email=created_user.email
            )
        )

    async def login_user(self, login_data: LoginSchema) -> UserLoginResponse:
        """Login user"""
        user = await self.user_repository.get_user_by_email(login_data.email)
        if not user:
            raise HTTPException(
                detail="Invalid email or password",
                status_code=status.HTTP_401_UNAUTHORIZED
            )

        # Create temporary user object for password verification
        temp_user = User(email=login_data.email, password=login_data.password)
        result = await self.user_repository.login(temp_user)

        if not result:
            raise HTTPException(
                detail="Invalid email or password",
                status_code=status.HTTP_400_BAD_REQUEST
            )

        access_token = auth.create_access_token(
            UserOut.model_validate(result).model_dump()
        )
        refresh_token = auth.create_refresh_token(
            UserOut.model_validate(result).model_dump()
        )
        return UserLoginResponse(
            access_token=access_token, refresh_token=refresh_token
        )

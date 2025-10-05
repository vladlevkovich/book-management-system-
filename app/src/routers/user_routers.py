from fastapi import APIRouter, Depends, HTTPException, status
from dependency_injector.wiring import Provide, inject

from app.src.schemas import UserRegisterResponse, UserLoginResponse, RegisterSchema, LoginSchema, RefreshTokenSchema, TokenResponseSchema
from app.src.containers import Container
from app.src.services import UserService
from app.src.core import auth

router = APIRouter(prefix="/api/v1/auth")

@router.post("/register", response_model=UserRegisterResponse)
@inject
async def register(
        user_data: RegisterSchema,
        user_service: UserService = Depends(Provide[Container.user_service]),
):
    try:
        new_user = await user_service.register_user(user_data)
        return new_user
    except Exception as e:
        raise HTTPException(
            detail=f"Internal server error: {str(e)}",
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR
        )

@router.post("/login", response_model=UserLoginResponse)
@inject
async def login(
        user_data: LoginSchema,
        user_service: UserService = Depends(Provide[Container.user_service])
):
    try:
        user = await user_service.login_user(user_data)
        return user
    except Exception as e:
        raise HTTPException(
            detail=f"Internal server error: {str(e)}",
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR
        )

@router.post("/refresh-token", response_model=TokenResponseSchema)
async def refresh_access_token(
    token_data: RefreshTokenSchema,
):
    try:
        new_access_token = auth.refresh_access_token(token_data.refresh_token)
        return TokenResponseSchema(access_token=new_access_token)
    except HTTPException as e:
        raise e
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Internal server error: {str(e)}",
        )


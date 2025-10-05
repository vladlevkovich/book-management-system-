from pydantic import BaseModel, EmailStr, ConfigDict


class LoginSchema(BaseModel):
    email: EmailStr
    password: str


class RegisterSchema(LoginSchema):
    pass


class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    email: EmailStr


class UserLoginResponse(BaseModel):
    access_token: str
    refresh_token: str


class UserResponse(BaseModel):
    id: int
    email: str

    class Config:
        from_attributes = True


class UserRegisterResponse(BaseModel):
    user: UserResponse


class TokenResponseSchema(BaseModel):
    access_token: str


class RefreshTokenSchema(BaseModel):
    refresh_token: str

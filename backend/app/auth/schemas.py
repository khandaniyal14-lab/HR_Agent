from datetime import datetime

from pydantic import BaseModel, EmailStr, Field


# ==========================
# Login
# ==========================

class LoginRequest(BaseModel):

    email: EmailStr

    password: str



class LoginResponse(BaseModel):

    access_token: str

    token_type: str = "bearer"



# ==========================
# User Response
# ==========================

class UserResponse(BaseModel):

    id: int

    full_name: str

    email: EmailStr

    created_at: datetime


    class Config:

        from_attributes = True



# ==========================
# Change Email
# ==========================

class ChangeEmailRequest(BaseModel):

    password: str

    new_email: EmailStr



# ==========================
# Change Password
# ==========================

class ChangePasswordRequest(BaseModel):

    old_password: str

    new_password: str = Field(
        min_length=8
    )



# ==========================
# Forgot Password
# ==========================

class ForgotPasswordRequest(BaseModel):

    email: EmailStr



# ==========================
# Reset Password
# ==========================

class ResetPasswordRequest(BaseModel):

    token: str

    new_password: str = Field(
        min_length=8
    )
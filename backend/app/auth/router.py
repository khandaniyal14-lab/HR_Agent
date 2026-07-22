from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.auth.dependencies import get_current_user
from app.auth.models import User
from app.core.database import get_db

from app.auth.schemas import (
    LoginRequest,
    LoginResponse,
    UserResponse,
    ChangeEmailRequest,
    ChangePasswordRequest,
    ForgotPasswordRequest,
    ResetPasswordRequest
)

from app.auth.service import AuthService



router = APIRouter(
    prefix="/auth",
    tags=["Authentication"]
)



# ==========================
# Login
# ==========================

@router.post(
    "/login",
    response_model=LoginResponse
)
def login(
    request: LoginRequest,
    db: Session = Depends(get_db)
):

    service = AuthService(db)


    try:

        return service.login(
            request.email,
            request.password
        )


    except Exception as e:

        raise HTTPException(
            status_code=401,
            detail=str(e)
        )



# ==========================
# Forgot Password
# ==========================

@router.post(
    "/forgot-password"
)
def forgot_password(
    request: ForgotPasswordRequest,
    db: Session = Depends(get_db)
):

    service = AuthService(db)


    return service.forgot_password(
        request.email
    )



# ==========================
# Reset Password
# ==========================

@router.post(
    "/reset-password"
)
def reset_password(
    request: ResetPasswordRequest,
    db: Session = Depends(get_db)
):

    """
    Temporary endpoint.

    Actual token verification
    will be added when email
    module is implemented.
    """

    raise HTTPException(
        status_code=501,
        detail="Reset token system not implemented yet"
    )



# ==========================
# Change Password
# ==========================

@router.put(
    "/change-password"
)
def change_password(
    request: ChangePasswordRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):

    service = AuthService(db)


    try:

        service.change_password(
            current_user,
            request.old_password,
            request.new_password
        )


        return {
            "message":
            "Password changed successfully"
        }


    except Exception as e:

        raise HTTPException(
            status_code=400,
            detail=str(e)
        )



# ==========================
# Change Email
# ==========================

@router.put(
    "/change-email"
)
def change_email(
    request: ChangeEmailRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):

    service = AuthService(db)


    try:

        user = service.change_email(
            current_user,
            request.password,
            request.new_email
        )


        return {
            "message":
            "Email updated successfully",
            "email":
            user.email
        }


    except Exception as e:

        raise HTTPException(
            status_code=400,
            detail=str(e)
        )



# ==========================
# Logout
# ==========================

@router.post(
    "/logout"
)
def logout():

    return {
        "message":
        "Successfully logged out"
    }


@router.get(
    "/me",
    response_model=UserResponse
)
def get_me(
    current_user: User = Depends(get_current_user)
):

    return current_user
from sqlalchemy.orm import Session

from app.auth.repository import UserRepository
from app.core.security import (
    verify_password,
    hash_password,
    create_access_token
)


class AuthService:


    def __init__(
        self,
        db: Session
    ):

        self.user_repo = UserRepository(db)



    # ==========================
    # Login
    # ==========================

    def login(
        self,
        email: str,
        password: str
    ):

        user = self.user_repo.get_by_email(
            email
        )


        if not user:

            raise Exception(
                "Invalid email or password"
            )


        password_valid = verify_password(
            password,
            user.hashed_password
        )


        if not password_valid:

            raise Exception(
                "Invalid email or password"
            )


        token = create_access_token(
            {
                "sub": str(user.id),
                "email": user.email
            }
        )


        return {
            "access_token": token,
            "token_type": "bearer"
        }



    # ==========================
    # Get User
    # ==========================

    def get_user(
        self,
        user_id: int
    ):

        user = self.user_repo.get_by_id(
            user_id
        )


        if not user:

            raise Exception(
                "User not found"
            )


        return user



    # ==========================
    # Change Email
    # ==========================

    def change_email(
        self,
        user,
        password: str,
        new_email: str
    ):


        password_valid = verify_password(
            password,
            user.hashed_password
        )


        if not password_valid:

            raise Exception(
                "Incorrect password"
            )


        existing_user = (
            self.user_repo
            .get_by_email(new_email)
        )


        if existing_user:

            raise Exception(
                "Email already exists"
            )


        return (
            self.user_repo
            .update_email(
                user,
                new_email
            )
        )



    # ==========================
    # Change Password
    # ==========================

    def change_password(
        self,
        user,
        old_password: str,
        new_password: str
    ):


        password_valid = verify_password(
            old_password,
            user.hashed_password
        )


        if not password_valid:

            raise Exception(
                "Incorrect old password"
            )


        new_hash = hash_password(
            new_password
        )


        return (
            self.user_repo
            .update_password(
                user,
                new_hash
            )
        )



    # ==========================
    # Forgot Password
    # ==========================

    def forgot_password(
        self,
        email: str
    ):

        user = (
            self.user_repo
            .get_by_email(email)
        )


        if not user:

            # Do not reveal if email exists

            return {
                "message":
                "If the email exists, a reset link has been sent"
            }


        # Temporary placeholder
        #
        # Email token generation
        # will be added later
        #
        # when email module is created


        return {
            "message":
            "Password reset process started"
        }



    # ==========================
    # Reset Password
    # ==========================

    def reset_password(
        self,
        user,
        new_password: str
    ):


        new_hash = hash_password(
            new_password
        )


        return (
            self.user_repo
            .update_password(
                user,
                new_hash
            )
        )
from sqlalchemy.orm import Session

from app.core.database import SessionLocal
from app.auth.models import User
from app.core.security import hash_password
from app.core.token_cipher import encrypt_secret
from app.email.models import EmailConnection


DEFAULT_EMAIL = "hr@company.com"
DEFAULT_PASSWORD = "admin123"



def create_default_user():

    db: Session = SessionLocal()

    try:

        existing_user = (
            db.query(User)
            .filter(
                User.email == DEFAULT_EMAIL
            )
            .first()
        )


        if existing_user:

            print("Default HR user already exists")

            return



        user = User(
            full_name="HR Admin",
            email=DEFAULT_EMAIL,
            hashed_password=hash_password(DEFAULT_PASSWORD)
        )


        db.add(user)

        db.commit()

        print("Default HR user created")


    except Exception as e:

        db.rollback()

        print(
            f"Error creating default user: {e}"
        )


    finally:

        db.close()


def protect_stored_mail_tokens():
    db: Session = SessionLocal()

    try:
        changed = False
        for connection in db.query(EmailConnection).all():
            access_token = encrypt_secret(connection.access_token)
            refresh_token = encrypt_secret(connection.refresh_token)
            if access_token != connection.access_token:
                connection.access_token = access_token
                changed = True
            if refresh_token != connection.refresh_token:
                connection.refresh_token = refresh_token
                changed = True
        if changed:
            db.commit()
    except Exception as e:
        db.rollback()
        print(f"Error protecting mailbox tokens: {e}")
    finally:
        db.close()
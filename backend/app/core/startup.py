from sqlalchemy.orm import Session

from app.core.database import SessionLocal
from app.auth.models import User
from app.core.security import hash_password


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
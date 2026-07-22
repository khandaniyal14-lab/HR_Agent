from sqlalchemy.orm import Session

from app.auth.models import User



class UserRepository:


    def __init__(
        self,
        db: Session
    ):

        self.db = db



    def get_by_email(
        self,
        email: str
    ):

        return (
            self.db
            .query(User)
            .filter(
                User.email == email
            )
            .first()
        )



    def get_by_id(
        self,
        user_id: int
    ):

        return (
            self.db
            .query(User)
            .filter(
                User.id == user_id
            )
            .first()
        )



    def create(
        self,
        user: User
    ):

        self.db.add(user)

        self.db.commit()

        self.db.refresh(user)

        return user



    def update_email(
        self,
        user: User,
        new_email: str
    ):

        user.email = new_email

        self.db.commit()

        self.db.refresh(user)

        return user



    def update_password(
        self,
        user: User,
        hashed_password: str
    ):

        user.hashed_password = hashed_password

        self.db.commit()

        self.db.refresh(user)

        return user
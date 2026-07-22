from sqlalchemy.orm import Session

from app.email.models import EmailConnection
from app.applications.models import Application


class EmailRepository:


    def __init__(
        self,
        db: Session
    ):
        self.db = db



    def get_connection(self):

        return (
            self.db
            .query(EmailConnection)
            .first()
        )



    def create(
        self,
        connection: EmailConnection
    ):

        self.db.add(connection)

        self.db.commit()

        self.db.refresh(connection)

        return connection



    def update(
        self,
        connection: EmailConnection
    ):

        self.db.commit()

        self.db.refresh(connection)

        return connection



    def delete(
        self,
        connection: EmailConnection
    ):

        self.db.delete(connection)

        self.db.commit()


def get_active_connection(
    db: Session
    ):

        return (
            db.query(EmailConnection)
            .filter(
                EmailConnection.is_connected == True
            )
            .first()
       )    


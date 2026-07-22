import os
os.environ["OAUTHLIB_INSECURE_TRANSPORT"] = "1"
from google_auth_oauthlib.flow import Flow
from sqlalchemy.orm import Session
from app.core.config import settings
from app.email.models import EmailConnection
from app.email.repository import EmailRepository
from app.email.repository import get_active_connection
from app.email.gmail_service import get_gmail_service
class EmailService:

    def __init__(
        self,
        db: Session
    ):

        self.repository = EmailRepository(db)



    def get_google_auth_url(
        self,
        company_email: str,
        session
   ):

        flow = Flow.from_client_secrets_file(
            settings.GOOGLE_CLIENT_SECRET_FILE,
            scopes=settings.GOOGLE_SCOPES
        )


        flow.redirect_uri = settings.GOOGLE_REDIRECT_URI


        authorization_url, state = flow.authorization_url(
            access_type="offline",
            prompt="consent",
            code_challenge_method="S256"
        )


        print("======================")
        print("STATE")
        print(state)

        print("CODE VERIFIER")
        print(flow.code_verifier)
        print("======================")


        session["oauth_state"] = state

        session["oauth_code_verifier"] = flow.code_verifier

        session["company_email"] = company_email


        return authorization_url

    def connect_google(
        self,
        authorization_response: str,
        company_email: str,
        session
    ):

        saved_state = session.get(
            "oauth_state"
        )

        saved_verifier = session.get(
            "oauth_code_verifier"
        )

        flow = Flow.from_client_secrets_file(

            settings.GOOGLE_CLIENT_SECRET_FILE,

            scopes=settings.GOOGLE_SCOPES,

            state=saved_state

        )

        flow.redirect_uri = (
            settings.GOOGLE_REDIRECT_URI
        )

        flow.code_verifier = saved_verifier
        
        

        flow.fetch_token(
            authorization_response=authorization_response
        )

        credentials = flow.credentials
        print("Cleaning OAuth session")

        session.pop(
            "oauth_state",
            None
        )

        session.pop(
            "oauth_code_verifier",
            None
        )

        session.pop(
            "company_email",
            None
        )

        connection = (
            self.repository
            .get_connection()
        )

        if connection:

            connection.company_email = company_email
            connection.provider = "google"
            connection.access_token = (
                credentials.token
            )
            connection.refresh_token = (
                credentials.refresh_token
            )
            connection.token_expiry = (
                credentials.expiry
            )
            connection.is_connected = True

            result = (
                self.repository
                .update(connection)
            )

            return result

        connection = EmailConnection(

            company_email=company_email,
            provider="google",
            access_token=credentials.token,
            refresh_token=credentials.refresh_token,
            token_expiry=credentials.expiry,
            is_connected=True
        )
        result = (
            self.repository
            .create(connection)
        )
        return result


    def get_status(self):
        return (
            self.repository
            .get_connection()
        )

    def disconnect(self):

        connection = (
            self.repository
            .get_connection()
        )

        if connection:
            self.repository.delete(
                connection
            )

    

def load_gmail_service(
        db
    ):

        print("Loading Gmail Connection...")


        connection = get_active_connection(
            db
        )


        if not connection:

            print(
                "No Gmail connection found"
            )

            return None



        print(
            "Gmail Account:",
            connection.company_email
      )


        gmail_service = get_gmail_service(

            access_token=
            connection.access_token,


            refresh_token=
            connection.refresh_token,


            token_expiry=
            connection.token_expiry,


            client_id=
            settings.client_id,


            client_secret=
            settings.client_secret

       )


        print(
           "Gmail Service Created Successfully"
        )


        return gmail_service    
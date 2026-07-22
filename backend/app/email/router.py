from fastapi import APIRouter, Depends, Request
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session

from app.core.database import get_db

from app.email.service import EmailService
from app.email.schemas import (
    GoogleConnectRequest,
    ConnectionStatusResponse,
    DisconnectResponse
)


router = APIRouter(
    prefix="/email",
    tags=["Email"]
)



# Connect Gmail - Generate OAuth URL

@router.post("/google/connect")
def google_connect(
    request: Request,
    data: GoogleConnectRequest,
    db: Session = Depends(get_db)
):

    request.session["company_email"] = (
        data.company_email
    )


    service = EmailService(db)

    url = service.get_google_auth_url(
        data.company_email,
        request.session
    )
    

    return {
        "authorization_url": url
    }



# Google OAuth Callback

@router.get("/google/callback")
def google_callback(
    request: Request,
    db: Session = Depends(get_db)
):   

    company_email = request.session.get(
        "company_email"
    )


    service = EmailService(db)


    service.connect_google(
        authorization_response=str(request.url),
        company_email=company_email,
        session=request.session
    )


    # Redirect back to frontend email integration page
    frontend_url = "http://localhost:5173"  # Update this with your frontend URL
    return RedirectResponse(
        url=f"{frontend_url}?view=email&connected=true",
        status_code=302
    )



# Check Connection Status

@router.get(
    "/status",
    response_model=ConnectionStatusResponse
)
def status(
    db: Session = Depends(get_db)
):

    service = EmailService(db)

    connection = service.get_status()


    if not connection:

        return {
            "connected": False
        }


    return {
        "connected": connection.is_connected,
        "company_email": connection.company_email,
        "provider": connection.provider
    }



# Disconnect Gmail

@router.delete(
    "/disconnect",
    response_model=DisconnectResponse
)
def disconnect(
    db: Session = Depends(get_db)
):

    service = EmailService(db)

    service.disconnect()


    return {
        "message":
        "Company email disconnected"
    }


from fastapi.responses import RedirectResponse


from fastapi.responses import RedirectResponse

"""
@router.get("/google/connect-browser")
def google_connect_browser(
    request: Request,
    db: Session = Depends(get_db)
):

    service = EmailService(db)


    url = service.get_google_auth_url(
        company_email="khandaniyal1144@gmail.com",
        session=request.session
    )


    return RedirectResponse(
        url
    )

    """

@router.get("/google/connect-browser")
def google_connect_browser(
    request: Request,
    company_email: str,
    db: Session = Depends(get_db)
):

    service = EmailService(db)


    url = service.get_google_auth_url(
        company_email,
        request.session
    )


    return RedirectResponse(url)
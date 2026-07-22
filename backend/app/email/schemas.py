from datetime import datetime

from pydantic import BaseModel, EmailStr



# ==========================
# Google Connect Request
# ==========================

class GoogleConnectRequest(BaseModel):

    company_email: EmailStr



# ==========================
# Email Connection Response
# ==========================

class EmailConnectionResponse(BaseModel):

    id: int

    company_email: EmailStr

    provider: str

    is_connected: bool

    token_expiry: datetime

    created_at: datetime


    class Config:

        from_attributes = True



# ==========================
# Connection Status Response
# ==========================

class ConnectionStatusResponse(BaseModel):

    connected: bool

    company_email: EmailStr | None = None

    provider: str | None = None



# ==========================
# Disconnect Response
# ==========================

class DisconnectResponse(BaseModel):

    message: str
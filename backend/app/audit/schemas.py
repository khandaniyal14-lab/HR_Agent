from pydantic import BaseModel, EmailStr


class AuditEmailCreate(BaseModel):

    email: EmailStr


class AuditEmailResponse(BaseModel):

    id: int

    email: EmailStr

    active: bool

    class Config:

        from_attributes = True
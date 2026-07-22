from datetime import datetime

from sqlalchemy import Boolean
from sqlalchemy import DateTime
from sqlalchemy import String

from sqlalchemy.orm import Mapped
from sqlalchemy.orm import mapped_column

from app.core.database import Base



class EmailConnection(Base):

    __tablename__ = "email_connections"


    id: Mapped[int] = mapped_column(
        primary_key=True,
        index=True
    )


    company_email: Mapped[str] = mapped_column(
        String(255),
        unique=True,
        nullable=False
    )


    provider: Mapped[str] = mapped_column(
        String(50),
        nullable=False
    )


    access_token: Mapped[str] = mapped_column(
        String,
        nullable=False
    )


    refresh_token: Mapped[str] = mapped_column(
        String,
        nullable=False
    )


    token_expiry: Mapped[datetime] = mapped_column(
        DateTime,
        nullable=False
    )


    is_connected: Mapped[bool] = mapped_column(
        Boolean,
        default=True
    )


    created_at: Mapped[datetime] = mapped_column(
        DateTime,
        default=datetime.utcnow
    )


    updated_at: Mapped[datetime] = mapped_column(
        DateTime,
        default=datetime.utcnow,
        onupdate=datetime.utcnow
    )
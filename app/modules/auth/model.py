from datetime import datetime

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    DateTime,
    Enum,
    ForeignKey,
    String,
    func,
    true,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base
from app.modules.auth.enums import UserRole


class User(Base):
    __tablename__ = "users"

    __table_args__ = (
        CheckConstraint(
            """
            (role = 'GESTIONNAIRE'
                AND sender_id IS NULL AND driver_id IS NULL)
            OR
            (role = 'LIVREUR'
                AND driver_id IS NOT NULL AND sender_id IS NULL)
            OR
            (role = 'CLIENT_EXPEDITEUR'
                AND sender_id IS NOT NULL AND driver_id IS NULL)
            """,
            name="ck_user_role_profile",
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)

    email: Mapped[str] = mapped_column(
        String(255), unique=True
    )

    password_hash: Mapped[str] = mapped_column(String(255))

    role: Mapped[UserRole] = mapped_column(
        Enum(UserRole, name="user_role")
    )

    is_active: Mapped[bool] = mapped_column(
        Boolean, default=True, server_default=true()
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
    )

    sender_id: Mapped[int | None] = mapped_column(
        ForeignKey("senders.id"),
        unique=True,
        nullable=True,
    )

    driver_id: Mapped[int | None] = mapped_column(
        ForeignKey("drivers.id"),
        unique=True,
        nullable=True,
    )
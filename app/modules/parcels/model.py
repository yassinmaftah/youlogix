from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import (
    CheckConstraint,
    DateTime,
    Enum,
    ForeignKey,
    String,
    Text,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.modules.parcels.enums import ParcelPriority, ParcelStatus

if TYPE_CHECKING:
    from app.modules.senders.model import Sender
    from app.modules.recipients.model import Recipient
    from app.modules.drivers.model import Driver
    from app.modules.zones.model import Zone


class Parcel(Base):
    __tablename__ = "parcels"

    __table_args__ = (
        CheckConstraint("weight > 0", name="ck_parcel_weight"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)

    description: Mapped[str] = mapped_column(Text)
    weight: Mapped[float]

    status: Mapped[ParcelStatus] = mapped_column(
        Enum(ParcelStatus, name="parcel_status"),
        default=ParcelStatus.CREATED,
        index=True,
    )

    priority: Mapped[ParcelPriority] = mapped_column(
        Enum(ParcelPriority, name="parcel_priority"),
        default=ParcelPriority.NORMAL,
    )

    destination_city: Mapped[str] = mapped_column(
        String(100)
    )

    sender_id: Mapped[int] = mapped_column(
        ForeignKey("senders.id")
    )

    recipient_id: Mapped[int] = mapped_column(
        ForeignKey("recipients.id")
    )

    driver_id: Mapped[int | None] = mapped_column(
        ForeignKey("drivers.id")
    )

    zone_id: Mapped[int] = mapped_column(
        ForeignKey("zones.id"), index=True
    )

    is_deleted: Mapped[bool] = mapped_column(
        default=False
    )

    sender: Mapped["Sender"] = relationship()
    recipient: Mapped["Recipient"] = relationship()
    driver: Mapped["Driver | None"] = relationship()
    zone: Mapped["Zone"] = relationship()

    history: Mapped[list["StatusHistory"]] = relationship(
        back_populates="parcel"
    )

class StatusHistory(Base):
    __tablename__ = "status_history"

    id: Mapped[int] = mapped_column(primary_key=True)

    parcel_id: Mapped[int] = mapped_column(
        ForeignKey("parcels.id"), index=True
    )

    old_status: Mapped[ParcelStatus | None] = mapped_column(
        Enum(ParcelStatus, name="parcel_status")
    )

    new_status: Mapped[ParcelStatus] = mapped_column(
        Enum(ParcelStatus, name="parcel_status")
    )

    timestamp: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now()
    )

    driver_id: Mapped[int | None] = mapped_column(
        ForeignKey("drivers.id")
    )

    parcel: Mapped["Parcel"] = relationship(
        back_populates="history"
    )

    driver: Mapped["Driver | None"] = relationship()

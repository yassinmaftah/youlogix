from fastapi import Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.modules.senders.repository import SenderRepository
from app.modules.senders.service import SenderService


def get_sender_repository(
    db: Session = Depends(get_db),
) -> SenderRepository:

    return SenderRepository(db)


def get_sender_service(
    repository: SenderRepository = Depends(
        get_sender_repository
    ),
    db: Session = Depends(get_db),
) -> SenderService:

    return SenderService(repository, db)

from fastapi import Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.modules.recipients.repository import RecipientRepository
from app.modules.recipients.service import RecipientService


def get_recipient_repository(
    db: Session = Depends(get_db),
) -> RecipientRepository:

    return RecipientRepository(db)


def get_recipient_service(
    repository: RecipientRepository = Depends(
        get_recipient_repository
    ),
    db: Session = Depends(get_db),
) -> RecipientService:

    return RecipientService(repository, db)

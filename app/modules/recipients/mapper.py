from app.modules.recipients.model import Recipient
from app.modules.recipients.schemas import RecipientResponse


def to_response(recipient: Recipient) -> RecipientResponse:
    return RecipientResponse(
        id=recipient.id,
        first_name=recipient.first_name,
        last_name=recipient.last_name,
        email=recipient.email,
        phone=recipient.phone,
        address=recipient.address,
    )

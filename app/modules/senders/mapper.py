from app.modules.senders.model import Sender
from app.modules.senders.schemas import SenderResponse


def to_response(sender: Sender) -> SenderResponse:
    return SenderResponse(
        id=sender.id,
        first_name=sender.first_name,
        last_name=sender.last_name,
        email=sender.email,
        phone=sender.phone,
        address=sender.address,
    )

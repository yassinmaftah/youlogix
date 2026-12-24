from sqlalchemy import select
from sqlalchemy.orm import Session

from app.modules.auth.model import User


class UserRepository:

    def __init__(self, db: Session):
        self.db = db

    def create(self, user: User) -> User:
        self.db.add(user)
        self.db.flush()
        return user

    def get_by_id(self, user_id: int) -> User | None:
        return self.db.get(User, user_id)

    def get_by_email(self, email: str) -> User | None:
        query = select(User).where(User.email == email)
        return self.db.scalar(query)





def get_by_driver_id(
    self,
    driver_id: int,
) -> User | None:

    query = select(User).where(
        User.driver_id == driver_id
    )

    return self.db.scalar(query)

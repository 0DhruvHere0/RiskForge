from sqlalchemy import select
from sqlalchemy.orm import Session
from .db_models import User
class UserRepository:
    def create(
        self,
        session: Session,
        email: str,
        display_name: str|None=None
    )->User:
        user=User(
            email=email.strip().lower(),
            display_name=display_name
        )
        session.add(user)
        session.flush()
        return user
    def get_by_id(
        self,
        session: Session,
        user_id: int
    )->User|None:
        return session.get(
            User,
            user_id
        )
    def get_by_email(
        self,
        session: Session,
        email: str
    )->User|None:
        statement=select(User).where(
            User.email==email.strip().lower()
        )
        return session.scalar(statement)
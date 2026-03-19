from sqlmodel import create_engine, Session, SQLModel
from app.core.config import settings
from app.models.user import User  # noqa
from app.models.quest import Quest  # noqa

engine = create_engine(settings.DATABASE_URL, echo=True)


def create_db_and_tables():
    SQLModel.metadata.create_all(engine)


def get_session():
    with Session(engine) as session:
        yield session

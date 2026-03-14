from sqlalchemy.engine import Engine

from models import Base


def init_db(engine: Engine) -> None:
    """
    Create all database tables.

    For this assignment, simple create_all is sufficient.
    """
    Base.metadata.create_all(bind=engine)


from sqlmodel import create_engine, Session, select
from models import Link

database_url: str = 'postgresql+psycopg://shortlink_user:shortlink_pass@localhost:5433/shortlink_db'

engine = create_engine(database_url, echo=True)

def add_link(code: str, url: str) -> None:
    link = Link(code=code, url=url)

    with Session(engine) as session:
        session.add(link)
        session.commit()

def get_link(code: str) -> Link | None:
    with Session(engine) as session:
        statement = select(Link).where(Link.code == code)
        result = session.exec(statement)
        return result.first()

def get_all():
    with Session(engine) as session:
        statement = select(Link)
        result = session.exec(statement)
        return result.all()
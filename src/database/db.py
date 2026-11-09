from sqlmodel import Session, create_engine, select
from database.models import Link, Click
from dotenv import load_dotenv
import os

load_dotenv()

DATABASE_URL = os.environ.get('DATABASE_URL')

if not DATABASE_URL:
    raise ValueError('DATABASE_URL is missing!')

engine = create_engine(DATABASE_URL, echo=True)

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

def add_click(found_link_id: int, referrer: str | None = None, user_agent: str | None = None) -> None:
    click = Click(link_id=found_link_id, referrer=referrer, user_agent=user_agent)

    with Session(engine) as session:
        session.add(click)
        session.commit()

def get_click(code: str):
    with Session(engine) as session:
        statement_link = select(Link).where(Link.code == code)
        result_link = session.exec(statement_link)
        row_link = result_link.first()
        if row_link:
            row_link_id: int | None = row_link.id
            statement_click = select(Click).where(Click.link_id == row_link_id)
            result_click = session.exec(statement_click)
            return result_click.all()

def delete_link(code: str) -> bool:
    with Session(engine) as session:
        statement = select(Link).where(Link.code == code)
        result = session.exec(statement)
        link = result.first()
        if link:
            session.delete(link)
            session.commit()
            return True
        return False
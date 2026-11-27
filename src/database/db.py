from sqlmodel import Session, create_engine, select
from sqlalchemy.exc import NoResultFound
from database.models import Link, Click
from dotenv import load_dotenv
import os

load_dotenv()

DATABASE_URL: str | None = os.environ.get('DATABASE_URL')

if not DATABASE_URL:
    raise ValueError('DATABASE_URL is missing!')

engine = create_engine(DATABASE_URL)

def add_link(code: str, url: str, user_id: str) -> None:
    link = Link(code=code, url=url, user_id=user_id)

    with Session(engine) as session:
        session.add(link)
        session.commit()

def get_link(code: str) -> Link | None:
    with Session(engine) as session:
        statement = select(Link).where(Link.code == code)
        result = session.exec(statement)
        return result.first()


def get_all(user_id: str):
    with Session(engine) as session:
        statement = select(Link).where(Link.user_id == user_id)
        result = session.exec(statement)
        return result.all()

def add_click(found_link_id: int, referrer: str | None = None, user_agent: str | None = None) -> None:
    click = Click(link_id=found_link_id, referrer=referrer, user_agent=user_agent)

    with Session(engine) as session:
        session.add(click)
        session.commit()

def get_click(code: str, user_id: str):
    if user_id is None:
        raise ValueError("User ID is required.")
    with Session(engine) as session:
        try:
            statement_link = select(Link).where(Link.code == code).where(Link.user_id == user_id)
            result_link = session.exec(statement_link)
            row_link = result_link.one()
        except NoResultFound:
            raise ValueError('Record does not exist or does not belong to user.')
        if row_link:
            row_link_id: int | None = row_link.id
            statement_click = select(Click).where(Click.link_id == row_link_id)
            result_click = session.exec(statement_click)
            return result_click.all()

def delete_link(code: str, user_id: str) -> bool:
    if user_id is None:
        raise ValueError("User ID is required.")
    with Session(engine) as session:
        statement = select(Link).where(Link.code == code).where(Link.user_id == user_id)
        result = session.exec(statement)
        link = result.first()
        if link:
            session.delete(link)
            session.commit()
            return True
        return False
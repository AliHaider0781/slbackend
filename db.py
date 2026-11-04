from sqlmodel import create_engine, Session, select
from models import Link, Click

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

def add_click(found_link_id: int, referrer: str | None = None, user_agent: str | None = None) -> None:
    click = Click(link_id=found_link_id, referrer=referrer, user_agent=user_agent)

    with Session(engine) as session:
        session.add(click)
        session.commit()

def get_all_clicks():
    with Session(engine) as session:
        statement = select(Click)
        result = session.exec(statement)
        return result.all()

def delete_link(code: str) -> dict[str, str]:
    with Session(engine) as session:
        statement = select(Link).where(Link.code == code)
        result = session.exec(statement)
        link = result.first()
        if link:
            session.delete(link)
            session.commit()
            return {'message': 'Link and its history have been successfully deleted.'}
        return {'message': 'Link doesn\'t exist.'}
from sqlmodel import create_engine

database_url: str = 'postgresql+psycopg://shortlink_user:shortlink_pass@localhost:5433/shortlink_db'

engine = create_engine(database_url, echo=True)
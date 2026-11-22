from datetime import datetime, timezone
from sqlmodel import SQLModel, Field
from sqlalchemy import DateTime

def utc_now() -> datetime:
    return datetime.now(timezone.utc)

class Link(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    code: str = Field(unique=True, index=True)
    url: str
    created_at: datetime = Field(default_factory=utc_now, sa_type=DateTime(timezone=True))
    user_id: str | None = Field(default=None, index=True)

class Click(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    link_id: int = Field(index=True, foreign_key='link.id', ondelete='CASCADE')
    clicked_at: datetime = Field(default_factory=utc_now, sa_type=DateTime(timezone=True))
    referrer: str | None = Field(default=None)
    user_agent: str | None = Field(default=None)
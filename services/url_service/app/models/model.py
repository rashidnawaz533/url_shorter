from sqlmodel import SQLModel, Field
from datetime import datetime


class ShortURL(SQLModel, table=True):

    id: int | None = Field(default=None, primary_key=True)

    user_id: int

    original_url: str

    short_code: str = Field(index=True, unique=True)

    clicks: int = 0

    created_at: datetime = Field(default_factory=datetime.utcnow)
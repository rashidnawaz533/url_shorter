from sqlmodel import Session, select
from app.models.model import ShortURL
from app.utils.shortner import generate_short_code


def create_short_url(session: Session, original_url: str, user_id: int):

    code = generate_short_code()

    url = ShortURL(
        original_url=original_url,
        short_code=code,
        user_id=user_id
    )

    session.add(url)
    session.commit()
    session.refresh(url)

    return url


def get_by_code(session: Session, code: str):

    statement = select(ShortURL).where(ShortURL.short_code == code)

    return session.exec(statement).first()


def get_user_urls(session: Session, user_id: int):

    statement = select(ShortURL).where(ShortURL.user_id == user_id)

    return session.exec(statement).all()


def delete_url(session: Session, url_id: int):

    url = session.get(ShortURL, url_id)

    if not url:
        return None

    session.delete(url)
    session.commit()

    return True
from fastapi import APIRouter, Depends, HTTPException, Header
from fastapi.responses import RedirectResponse
from sqlmodel import Session

from app.database import get_session
from app.schemas.schema import URLCreate
from app.crud import crud

router = APIRouter(prefix="/urls", tags=["URLS"])
redirectUrl = APIRouter(prefix="/r", tags=["Redirects"])

# CREATE SHORT URL
@router.post("/")
def create_url(
    data: URLCreate,
    session: Session = Depends(get_session),
    x_user_id: int = Header(None),       # ✅ header parameter
    x_user_role: str = Header(None)      # optional, if needed
):
    if x_user_id is None:
        raise HTTPException(status_code=401, detail="Unauthorized")

    url = crud.create_short_url(session, data.original_url, x_user_id)

    return {
        "short_url": f"http://localhost:8000/r/{url.short_code}"
    }

# GET USER URLS
@router.get("/my")
def my_urls(
    x_user_id: int = Header(None),       # ✅ header parameter
    x_user_role: str = Header(None),      # optional, if needed
    session: Session = Depends(get_session),
):
    if x_user_id is None:
        raise HTTPException(status_code=401, detail="Unauthorized")

    return crud.get_user_urls(session, x_user_id)


# DELETE URL
@router.delete("/{url_id}")
def delete_url(
    url_id: int,
    session: Session = Depends(get_session),
):

    deleted = crud.delete_url(session, url_id)

    if not deleted:
        raise HTTPException(status_code=404, detail="URL not found")

    return {"message": "Deleted"}

@redirectUrl.get("/{code}")
def redirect_url(
    code: str,
    session: Session = Depends(get_session),
):

    url = crud.get_by_code(session, code)

    if not url:
        raise HTTPException(status_code=404, detail="URL not found")

    url.clicks += 1
    session.add(url)
    session.commit()

    return RedirectResponse(url.original_url)
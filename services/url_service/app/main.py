from fastapi import FastAPI

from app.database import create_db
from app.routers import router


app = FastAPI(title="URL Shortener Service")


@app.on_event("startup")
def on_startup():
    create_db()


app.include_router(router.router)
app.include_router(router.redirectUrl)

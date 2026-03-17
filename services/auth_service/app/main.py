from fastapi import FastAPI
from app.routers.routes import router
from app import database
database.Base.metadata.create_all(bind=database.engine)

app = FastAPI()

app.include_router(router)
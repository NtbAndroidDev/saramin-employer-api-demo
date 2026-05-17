from fastapi import FastAPI
from app.api.v1.api import api_router as api_v1_router
from app.db.session import engine
from app.models.user import Base as UserBase

app = FastAPI(title="Biology Project API")

app.include_router(api_v1_router, prefix="/api/v1")


@app.on_event("startup")
def on_startup():
    UserBase.metadata.create_all(bind=engine)

@app.get("/")
def root():
    return {"message": "Hello world!!"}


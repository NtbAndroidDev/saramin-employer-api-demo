from fastapi import FastAPI
from app.api.v1.api import api_router as api_v1_router

app = FastAPI(title="Biology Project API")

app.include_router(api_v1_router, prefix="/api/v1")

@app.get("/")
def root():
    return {"message": "Hello world!!"}



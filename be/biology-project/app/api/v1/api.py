from fastapi import APIRouter

from app.api.v1.endpoints import auth_router
from app.api.v1.endpoints import employer_router
from app.api.v1.endpoints import items_router
from app.api.v1.app import app_auth_router

api_router = APIRouter()

api_router.include_router(auth_router.router)
api_router.include_router(employer_router.router)
api_router.include_router(items_router.router)
api_router.include_router(app_auth_router.router)

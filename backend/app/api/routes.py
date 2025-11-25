from fastapi import APIRouter
from app.domains.users.endpoints import router as users_router

api_router = APIRouter()

api_router.include_router(users_router)
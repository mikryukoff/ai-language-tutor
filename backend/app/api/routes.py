from fastapi import APIRouter
from app.domains.users.endpoints import router as users_router
from app.domains.attempts.endpoints import router as attempts_router
from app.domains.exercises.endpoints import router as exercises_router

api_router = APIRouter()

api_router.include_router(users_router)
api_router.include_router(attempts_router)
api_router.include_router(exercises_router)
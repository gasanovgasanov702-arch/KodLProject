from fastapi import APIRouter

from app.api.v1 import drugs, etl, identify, interactions, search, user

api_router = APIRouter()
api_router.include_router(identify.router)
api_router.include_router(search.router)
api_router.include_router(drugs.router)
api_router.include_router(interactions.router)
api_router.include_router(user.router)
api_router.include_router(etl.router)

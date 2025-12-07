from fastapi import APIRouter

from src.api.auth.router import router as auth_router
from src.api.common.endpoints import router as common_router

public_router = APIRouter()
public_router.include_router(auth_router)

root_router = APIRouter()
root_router.include_router(common_router, include_in_schema=False)
root_router.include_router(public_router)

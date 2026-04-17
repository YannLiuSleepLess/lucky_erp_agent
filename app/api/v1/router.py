"""
API v1路由聚合
"""
from fastapi import APIRouter
from app.api.v1.endpoints import auth, chat, health, rag, test

api_router = APIRouter()

# 注册各端点路由
api_router.include_router(
    auth.router,
    prefix="/auth",
    tags=["auth"]
)

api_router.include_router(
    health.router,
    prefix="/health",
    tags=["health"]
)

api_router.include_router(
    chat.router,
    prefix="/chat",
    tags=["chat"]
)

api_router.include_router(
    rag.router,
    prefix="/rag",
    tags=["rag"]
)

api_router.include_router(
    test.router,
    prefix="/test",
    tags=["test"]
)

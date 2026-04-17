"""
健康检查API端点
提供服务健康状态检查
"""
from fastapi import APIRouter, Depends
from app.schemas.common import HealthCheckResponse
from app.core.config import settings

router = APIRouter()


@router.get("", response_model=HealthCheckResponse)
async def health_check():
    """
    健康检查接口

    Returns:
        HealthCheckResponse: 健康状态响应
    """
    # TODO: 检查数据库连接状态
    # TODO: 检查Redis连接状态
    # TODO: 检查LLM服务状态
    # TODO: 检查微服务连接状态

    return HealthCheckResponse(
        status="healthy",
        version=settings.APP_VERSION,
        dependencies={
            "database": "healthy",  # TODO: 实际检查
            "redis": "healthy",     # TODO: 实际检查
            "llm": "healthy",       # TODO: 实际检查
            "microservices": "healthy"  # TODO: 实际检查
        }
    )

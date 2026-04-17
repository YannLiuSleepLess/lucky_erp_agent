"""
租户上下文管理
处理多租户相关的上下文管理和数据隔离
"""
from typing import Optional
from fastapi import Header, HTTPException, status
from contextvars import ContextVar
from app.core.config import settings

# 租户上下文变量
tenant_context: ContextVar[Optional[str]] = ContextVar(
    "tenant_context",
    default=None
)


class TenantContext:
    """租户上下文类"""

    def __init__(
        self,
        tenant_id: str,
        tenant_name: Optional[str] = None,
        settings: Optional[dict] = None
    ):
        self.tenant_id = tenant_id
        self.tenant_name = tenant_name
        self.settings = settings or {}

    def to_dict(self) -> dict:
        """转换为字典"""
        return {
            "tenant_id": self.tenant_id,
            "tenant_name": self.tenant_name,
            "settings": self.settings
        }


async def get_tenant_id(
    x_tenant_id: Optional[str] = Header(
        default=None,
        alias=settings.TENANT_HEADER_NAME
    )
) -> str:
    """
    从请求头获取租户ID

    Args:
        x_tenant_id: 租户ID请求头

    Returns:
        str: 租户ID

    Raises:
        HTTPException: 租户ID缺失
    """
    if not x_tenant_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"缺少租户ID请求头: {settings.TENANT_HEADER_NAME}"
        )

    # 设置租户上下文
    tenant_context.set(x_tenant_id)

    return x_tenant_id


def get_current_tenant_id() -> str:
    """
    获取当前租户ID

    Returns:
        str: 当前租户ID

    Raises:
        ValueError: 租户上下文未设置
    """
    tenant_id = tenant_context.get()
    if not tenant_id:
        raise ValueError("租户上下文未设置")
    return tenant_id


def set_tenant_context(tenant_id: str) -> None:
    """
    设置租户上下文

    Args:
        tenant_id: 租户ID
    """
    tenant_context.set(tenant_id)


def clear_tenant_context() -> None:
    """清除租户上下文"""
    tenant_context.set(None)

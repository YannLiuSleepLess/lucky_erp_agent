"""
依赖注入模块
提供API端点所需的依赖项
"""
from typing import AsyncGenerator
from fastapi import Depends
from app.core.tenant import get_tenant_id, TenantContext


async def get_tenant_context(
    tenant_id: str = Depends(get_tenant_id)
) -> AsyncGenerator[TenantContext, None]:
    """
    获取租户上下文

    Args:
        tenant_id: 租户ID

    Yields:
        TenantContext: 租户上下文
    """
    # TODO: 从数据库获取租户详细信息
    # tenant = await get_tenant_by_id(tenant_id)

    yield TenantContext(
        tenant_id=tenant_id,
        tenant_name=None,  # TODO: 从数据库获取
        settings={}  # TODO: 从数据库获取
    )

"""
Tool基类模块
定义所有Tool的基类和通用接口
"""
from abc import ABC, abstractmethod
from typing import Any, Dict, Optional
from langchain.tools import BaseTool
from pydantic import BaseModel, Field
from app.core.tenant import TenantContext
from app.utils.exceptions import ToolException
from app.utils.logger import LoggerMixin


class ToolInput(BaseModel):
    """Tool输入基类"""
    pass


class ERPTool(BaseTool, LoggerMixin):
    """ERP Tool基类"""

    def __init__(
        self,
        name: str,
        description: str,
        microservice_client: Optional[Any] = None,
        permission_checker: Optional[Any] = None
    ):
        """
        初始化ERP Tool

        Args:
            name: Tool名称
            description: Tool描述
            microservice_client: 微服务客户端
            permission_checker: 权限检查器
        """
        super().__init__(
            name=name,
            description=description,
            args_schema=ToolInput
        )
        self.microservice_client = microservice_client
        self.permission_checker = permission_checker

    def _run(
        self,
        query: str,
        tenant_context: Dict[str, Any],
        **kwargs
    ) -> Any:
        """
        同步执行Tool

        Args:
            query: 查询参数
            tenant_context: 租户上下文
            **kwargs: 其他参数

        Returns:
            Any: 执行结果
        """
        raise NotImplementedError("Tool不支持同步执行，请使用_arun方法")

    async def _arun(
        self,
        query: str,
        tenant_context: Dict[str, Any],
        **kwargs
    ) -> Any:
        """
        异步执行Tool

        Args:
            query: 查询参数
            tenant_context: 租户上下文
            **kwargs: 其他参数

        Returns:
            Any: 执行结果
        """
        try:
            # 1. 权限校验
            if self.permission_checker:
                await self._check_permission(
                    tenant_context.get("tenant_id"),
                    tenant_context.get("user_id")
                )

            # 2. 参数校验
            validated_params = await self._validate_params(
                query,
                **kwargs
            )

            # 3. 调用微服务
            result = await self._call_microservice(
                validated_params,
                TenantContext(**tenant_context)
            )

            # 4. 结果处理
            return await self._process_result(result)

        except ToolException:
            raise
        except Exception as e:
            self.logger.error(
                f"Tool执行失败: {self.name}",
                extra={
                    "tool_name": self.name,
                    "error": str(e)
                },
                exc_info=True
            )
            raise ToolException(
                message=f"Tool执行失败: {str(e)}",
                tool_name=self.name
            ) from e

    async def _check_permission(
        self,
        tenant_id: str,
        user_id: str
    ) -> None:
        """
        检查权限

        Args:
            tenant_id: 租户ID
            user_id: 用户ID

        Raises:
            ToolException: 权限不足
        """
        if not await self.permission_checker.check_permission(
            user_id,
            self.name,
            tenant_id
        ):
            raise ToolException(
                message=f"用户 {user_id} 无权限执行 {self.name}",
                tool_name=self.name
            )

    async def _validate_params(
        self,
        query: str,
        **kwargs
    ) -> Dict[str, Any]:
        """
        验证参数

        Args:
            query: 查询参数
            **kwargs: 其他参数

        Returns:
            Dict[str, Any]: 验证后的参数
        """
        # 默认实现，子类可以重写
        return {
            "query": query,
            **kwargs
        }

    @abstractmethod
    async def _call_microservice(
        self,
        params: Dict[str, Any],
        tenant_context: TenantContext
    ) -> Any:
        """
        调用微服务接口

        Args:
            params: 请求参数
            tenant_context: 租户上下文

        Returns:
            Any: 微服务返回结果
        """
        pass

    async def _process_result(self, result: Any) -> Dict[str, Any]:
        """
        处理微服务返回结果

        Args:
            result: 微服务返回结果

        Returns:
            Dict[str, Any]: 处理后的结果
        """
        # 默认实现，直接返回
        return result

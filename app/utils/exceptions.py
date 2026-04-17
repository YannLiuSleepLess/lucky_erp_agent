"""
异常处理模块
定义应用中的自定义异常和异常处理器
"""
from typing import Any, Optional
from fastapi import HTTPException, Request, status
from fastapi.responses import JSONResponse
from app.utils.logger import logger


class ERPException(Exception):
    """ERP基础异常类"""

    def __init__(
        self,
        message: str,
        code: str = "ERP_ERROR",
        status_code: int = status.HTTP_500_INTERNAL_SERVER_ERROR,
        details: Optional[dict] = None
    ):
        self.message = message
        self.code = code
        self.status_code = status_code
        self.details = details or {}
        super().__init__(self.message)


class AgentException(ERPException):
    """Agent异常"""

    def __init__(
        self,
        message: str,
        code: str = "AGENT_ERROR",
        details: Optional[dict] = None
    ):
        super().__init__(
            message=message,
            code=code,
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            details=details
        )


class ToolException(ERPException):
    """Tool异常"""

    def __init__(
        self,
        message: str,
        tool_name: str,
        code: str = "TOOL_ERROR",
        details: Optional[dict] = None
    ):
        super().__init__(
            message=message,
            code=code,
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            details=details
        )
        self.tool_name = tool_name


class LLMException(ERPException):
    """LLM异常"""

    def __init__(
        self,
        message: str,
        code: str = "LLM_ERROR",
        details: Optional[dict] = None
    ):
        super().__init__(
            message=message,
            code=code,
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            details=details
        )


class MicroserviceException(ERPException):
    """微服务异常"""

    def __init__(
        self,
        message: str,
        service_name: str,
        code: str = "MICROSERVICE_ERROR",
        details: Optional[dict] = None
    ):
        super().__init__(
            message=message,
            code=code,
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            details=details
        )
        self.service_name = service_name


class TenantException(ERPException):
    """租户异常"""

    def __init__(
        self,
        message: str,
        code: str = "TENANT_ERROR",
        details: Optional[dict] = None
    ):
        super().__init__(
            message=message,
            code=code,
            status_code=status.HTTP_400_BAD_REQUEST,
            details=details
        )


class PermissionException(ERPException):
    """权限异常"""

    def __init__(
        self,
        message: str,
        code: str = "PERMISSION_DENIED",
        details: Optional[dict] = None
    ):
        super().__init__(
            message=message,
            code=code,
            status_code=status.HTTP_403_FORBIDDEN,
            details=details
        )


async def erp_exception_handler(
    request: Request,
    exc: ERPException
) -> JSONResponse:
    """
    ERP异常处理器

    Args:
        request: 请求对象
        exc: ERP异常

    Returns:
        JSONResponse: 错误响应
    """
    logger.error(
        f"ERP异常: {exc.code} - {exc.message}",
        extra={
            "code": exc.code,
            "status_code": exc.status_code,
            "details": exc.details,
            "path": request.url.path,
            "method": request.method
        }
    )

    return JSONResponse(
        status_code=exc.status_code,
        content={
            "code": exc.code,
            "message": exc.message,
            "details": exc.details
        }
    )


async def http_exception_handler(
    request: Request,
    exc: HTTPException
) -> JSONResponse:
    """
    HTTP异常处理器

    Args:
        request: 请求对象
        exc: HTTP异常

    Returns:
        JSONResponse: 错误响应
    """
    logger.error(
        f"HTTP异常: {exc.status_code} - {exc.detail}",
        extra={
            "status_code": exc.status_code,
            "detail": exc.detail,
            "path": request.url.path,
            "method": request.method
        }
    )

    return JSONResponse(
        status_code=exc.status_code,
        content={
            "code": f"HTTP_{exc.status_code}",
            "message": exc.detail
        }
    )


async def general_exception_handler(
    request: Request,
    exc: Exception
) -> JSONResponse:
    """
    通用异常处理器

    Args:
        request: 请求对象
        exc: 异常对象

    Returns:
        JSONResponse: 错误响应
    """
    logger.error(
        f"未处理的异常: {type(exc).__name__} - {str(exc)}",
        extra={
            "exception_type": type(exc).__name__,
            "exception_message": str(exc),
            "path": request.url.path,
            "method": request.method
        },
        exc_info=True
    )

    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "code": "INTERNAL_ERROR",
            "message": "服务器内部错误"
        }
    )

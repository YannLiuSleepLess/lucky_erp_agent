"""
通用Pydantic模型
定义所有API接口通用的请求和响应模型
"""
from typing import Any, Generic, Optional, TypeVar
from pydantic import BaseModel, Field

T = TypeVar("T")


# ========== 通用响应模型 ==========

class ResponseModel(BaseModel):
    """通用响应模型"""

    code: str = Field(..., description="响应码")
    message: str = Field(..., description="响应消息")
    data: Optional[Any] = Field(default=None, description="响应数据")


class SuccessResponse(ResponseModel):
    """成功响应"""

    code: str = Field(default="SUCCESS", description="响应码")
    message: str = Field(default="操作成功", description="响应消息")


class ErrorResponse(ResponseModel):
    """错误响应"""

    code: str = Field(..., description="错误码")
    message: str = Field(..., description="错误消息")
    details: Optional[dict] = Field(default=None, description="错误详情")


# ========== 分页模型 ==========

class PaginationParams(BaseModel):
    """分页参数"""

    page: int = Field(default=1, ge=1, description="页码")
    page_size: int = Field(default=20, ge=1, le=100, description="每页数量")


class PaginatedResponse(BaseModel, Generic[T]):
    """分页响应"""

    total: int = Field(..., description="总记录数")
    page: int = Field(..., description="当前页码")
    page_size: int = Field(..., description="每页数量")
    total_pages: int = Field(..., description="总页数")
    items: list[T] = Field(..., description="数据列表")


# ========== 健康检查模型 ==========

class HealthCheckResponse(BaseModel):
    """健康检查响应"""

    status: str = Field(..., description="服务状态")
    version: str = Field(..., description="服务版本")
    dependencies: dict = Field(default_factory=dict, description="依赖服务状态")

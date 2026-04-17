"""
聊天相关的Pydantic模型
定义聊天接口的请求和响应模型
"""
from typing import Any, Dict, List, Optional
from datetime import datetime
from pydantic import BaseModel, Field


# ========== 聊天请求模型 ==========

class ChatRequest(BaseModel):
    """聊天请求"""

    message: str = Field(..., min_length=1, max_length=2000, description="用户消息")
    session_id: Optional[str] = Field(default=None, description="会话ID")
    context: Optional[Dict[str, Any]] = Field(default_factory=dict, description="上下文信息")


class ChatResponse(BaseModel):
    """聊天响应"""

    session_id: str = Field(..., description="会话ID")
    response: str = Field(..., description="Agent响应")
    actions: List[Dict[str, Any]] = Field(default_factory=list, description="执行的操作")
    metadata: Dict[str, Any] = Field(default_factory=dict, description="元数据")
    timestamp: datetime = Field(default_factory=datetime.utcnow, description="响应时间")


# ========== Agent执行记录模型 ==========

class ToolExecution(BaseModel):
    """Tool执行记录"""

    tool_name: str = Field(..., description="Tool名称")
    tool_input: Dict[str, Any] = Field(..., description="Tool输入")
    tool_output: Optional[Dict[str, Any]] = Field(default=None, description="Tool输出")
    execution_time: float = Field(..., description="执行时间(秒)")
    success: bool = Field(..., description="是否成功")
    error: Optional[str] = Field(default=None, description="错误信息")


class AgentExecutionRecord(BaseModel):
    """Agent执行记录"""

    execution_id: str = Field(..., description="执行ID")
    agent_type: str = Field(..., description="Agent类型")
    user_input: str = Field(..., description="用户输入")
    tools_executed: List[ToolExecution] = Field(default_factory=list, description="执行的Tool")
    total_execution_time: float = Field(..., description="总执行时间(秒)")
    success: bool = Field(..., description="是否成功")
    error: Optional[str] = Field(default=None, description="错误信息")
    timestamp: datetime = Field(default_factory=datetime.utcnow, description="执行时间")

"""
聊天API端点
处理用户与Agent的聊天交互
"""
from fastapi import APIRouter, Depends, HTTPException, status
from app.schemas.chat import ChatRequest, ChatResponse
from app.core.security import get_current_active_user
from app.core.tenant import get_tenant_id, TenantContext
from app.utils.logger import get_logger

router = APIRouter()
logger = get_logger("chat_api")


@router.post("", response_model=ChatResponse)
async def chat(
    request: ChatRequest,
    tenant_id: str = Depends(get_tenant_id),
    current_user: dict = Depends(get_current_active_user)
):
    """
    聊天接口

    Args:
        request: 聊天请求
        tenant_id: 租户ID
        current_user: 当前用户

    Returns:
        ChatResponse: 聊天响应
    """
    try:
        logger.info(
            "收到聊天请求",
            extra={
                "tenant_id": tenant_id,
                "user_id": current_user.get("sub"),
                "message": request.message,
                "session_id": request.session_id
            }
        )

        # TODO: 获取RouterAgent实例
        # router_agent = get_router_agent()

        # TODO: 调用RouterAgent处理请求
        # result = await router_agent.process_request(
        #     user_input=request.message,
        #     tenant_context=TenantContext(
        #         tenant_id=tenant_id,
        #         tenant_name=current_user.get("tenant_name"),
        #         settings=request.context
        #     ),
        #     session_id=request.session_id
        # )

        # TODO: 构建响应
        # response = ChatResponse(
        #     session_id=request.session_id or generate_session_id(),
        #     response=result.get("response", ""),
        #     actions=result.get("actions", []),
        #     metadata={
        #         "agent_type": result.get("agent_type"),
        #         "tenant_id": tenant_id,
        #         "user_id": current_user.get("sub")
        #     }
        # )

        # 临时返回示例响应
        return ChatResponse(
            session_id=request.session_id or "temp_session_id",
            response="这是一个示例响应，实际实现时需要调用RouterAgent",
            actions=[],
            metadata={
                "agent_type": "demo",
                "tenant_id": tenant_id,
                "user_id": current_user.get("sub")
            }
        )

    except Exception as e:
        logger.error(
            f"聊天请求处理失败: {str(e)}",
            exc_info=True
        )
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="聊天请求处理失败"
        )

"""
认证API端点
处理用户认证和Token生成
"""
from fastapi import APIRouter, HTTPException, Depends, status
from pydantic import BaseModel
from app.core.security import create_access_token
from app.core.config import settings
from app.utils.logger import get_logger

router = APIRouter()
logger = get_logger("auth_api")


class TokenRequest(BaseModel):
    """Token请求模型"""
    username: str
    password: str


class TokenResponse(BaseModel):
    """Token响应模型"""
    access_token: str
    token_type: str = "bearer"
    expires_in: int


@router.post("/token", response_model=TokenResponse)
async def login_for_access_token(request: TokenRequest):
    """
    获取访问Token

    注意：这是一个临时实现，用于测试目的。
    实际应用中应该验证用户凭据并从数据库获取用户信息。

    Args:
        request: Token请求

    Returns:
        TokenResponse: Token响应
    """
    # 临时实现：接受任何用户名和密码
    # 实际应用中应该验证用户凭据
    try:
        # 创建Token数据
        token_data = {
            "sub": request.username,
            "username": request.username,
            "is_active": True
        }

        # 生成Token
        access_token = create_access_token(
            data=token_data
        )

        logger.info(f"用户 {request.username} 获取Token成功")

        return TokenResponse(
            access_token=access_token,
            token_type="bearer",
            expires_in=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60
        )

    except Exception as e:
        logger.error(f"Token生成失败: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Token生成失败"
        )

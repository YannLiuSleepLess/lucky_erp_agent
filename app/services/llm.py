"""
LLM服务模块
提供智谱AI云端API的初始化和管理
"""
from typing import Optional
from langchain.chat_models.base import BaseChatModel
from langchain.chat_models import ChatOpenAI
from app.core.config import settings
from app.utils.logger import get_logger

logger = get_logger("llm_service")


class LLMService:
    """LLM服务"""

    _instance: Optional["LLMService"] = None
    _llm: Optional[ChatOpenAI] = None

    def __new__(cls):
        """单例模式"""
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self):
        """初始化LLM服务"""
        # 初始化LLM
        self._initialize_llm()

    def _initialize_llm(self) -> None:
        """初始化智谱AI LLM模型"""
        try:
            if not settings.ZHIPUAI_API_KEY:
                raise ValueError("需要配置ZHIPUAI_API_KEY")

            self._llm = ChatOpenAI(
                api_key=settings.ZHIPUAI_API_KEY,
                base_url=settings.ZHIPUAI_API_BASE,
                model=settings.ZHIPUAI_MODEL,
                temperature=settings.ZHIPUAI_TEMPERATURE,
                max_tokens=settings.ZHIPUAI_MAX_TOKENS,
                timeout=settings.ZHIPUAI_TIMEOUT,
                request_timeout=settings.ZHIPUAI_TIMEOUT
            )

            logger.info(
                f"智谱AI LLM初始化成功",
                extra={
                    "model": settings.ZHIPUAI_MODEL,
                    "api_base": settings.ZHIPUAI_API_BASE,
                    "temperature": settings.ZHIPUAI_TEMPERATURE
                }
            )

        except Exception as e:
            logger.error(
                f"LLM初始化失败: {str(e)}",
                exc_info=True
            )
            raise

    def get_llm(self) -> BaseChatModel:
        """
        获取LLM实例

        Returns:
            BaseChatModel: LLM实例
        """
        if self._llm is None:
            self._initialize_llm()
        return self._llm

    async def test_connection(self) -> bool:
        """
        测试LLM连接

        Returns:
            bool: 连接是否成功
        """
        try:
            # 确保LLM已初始化
            llm = self.get_llm()
            response = await llm.ainvoke("测试连接")
            logger.info(f"LLM连接测试成功: {response}")
            return True
        except Exception as e:
            logger.error(f"LLM连接测试失败: {str(e)}", exc_info=True)
            return False

    def reinitialize(self) -> None:
        """重新初始化LLM"""
        self._llm = None
        self._initialize_llm()


# 全局LLM服务实例（延迟初始化）
_llm_service: Optional[LLMService] = None


def get_llm_service() -> LLMService:
    """
    获取LLM服务实例

    Returns:
        LLMService: LLM服务实例
    """
    global _llm_service
    if _llm_service is None:
        _llm_service = LLMService()
    return _llm_service


def get_llm() -> BaseChatModel:
    """
    获取LLM实例的便捷函数

    Returns:
        BaseChatModel: LLM实例
    """
    llm_service = get_llm_service()
    return llm_service.get_llm()

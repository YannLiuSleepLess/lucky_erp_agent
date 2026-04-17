"""
Embedding服务模块
提供智谱AI云端API的文本向量化服务
"""
from typing import List, Optional
import httpx
from langchain.embeddings.base import Embeddings
from app.core.config import settings
from app.utils.logger import get_logger

logger = get_logger("embedding_service")


class ZhipuAIEmbeddings(Embeddings):
    """智谱AI Embedding封装类"""

    def __init__(
        self,
        api_key: str,
        base_url: str = "https://open.bigmodel.cn/api/paas/v4",
        model: str = "embedding-3",
        timeout: int = 60
    ):
        """
        初始化智谱AI Embedding

        Args:
            api_key: API密钥
            base_url: API基础URL
            model: 模型名称
            timeout: 请求超时时间
        """
        self.api_key = api_key
        self.base_url = base_url
        self.model = model
        self.timeout = timeout

    async def _call_api(self, texts: List[str]) -> List[List[float]]:
        """
        调用智谱AI Embedding API

        Args:
            texts: 文本列表

        Returns:
            List[List[float]]: 向量列表
        """
        url = f"{self.base_url}/embeddings"
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        data = {
            "model": self.model,
            "input": texts
        }

        async with httpx.AsyncClient(timeout=self.timeout) as client:
            response = await client.post(url, json=data, headers=headers)
            response.raise_for_status()
            result = response.json()

            # 提取embedding数据
            embeddings = [item["embedding"] for item in result["data"]]
            return embeddings

    def embed_documents(self, texts: List[str]) -> List[List[float]]:
        """
        将文档列表转换为向量

        Args:
            texts: 文本列表

        Returns:
            List[List[float]]: 向量列表
        """
        import asyncio
        return asyncio.run(self._call_api(texts))

    def embed_query(self, text: str) -> List[float]:
        """
        将查询文本转换为向量

        Args:
            text: 查询文本

        Returns:
            List[float]: 向量
        """
        import asyncio
        result = asyncio.run(self._call_api([text]))
        return result[0]

    async def aembed_documents(self, texts: List[str]) -> List[List[float]]:
        """
        异步将文档列表转换为向量

        Args:
            texts: 文本列表

        Returns:
            List[List[float]]: 向量列表
        """
        return await self._call_api(texts)

    async def aembed_query(self, text: str) -> List[float]:
        """
        异步将查询文本转换为向量

        Args:
            text: 查询文本

        Returns:
            List[float]: 向量
        """
        result = await self._call_api([text])
        return result[0]


class EmbeddingService:
    """Embedding服务"""

    _instance: Optional["EmbeddingService"] = None
    _embeddings: Optional[Embeddings] = None

    def __new__(cls):
        """单例模式"""
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self):
        """初始化Embedding服务"""
        if self._embeddings is None:
            self._initialize_embeddings()

    def _initialize_embeddings(self) -> None:
        """初始化智谱AI Embedding模型"""
        try:
            # 检查是否配置了EMBEDDING_TYPE，默认为cloud
            embedding_type = getattr(settings, "EMBEDDING_TYPE", "cloud")
            
            if embedding_type == "cloud":
                if not settings.ZHIPUAI_API_KEY:
                    raise ValueError("云端Embedding模式下需要配置ZHIPUAI_API_KEY")

                self._embeddings = ZhipuAIEmbeddings(
                    api_key=settings.ZHIPUAI_API_KEY,
                    base_url=settings.ZHIPUAI_API_BASE,
                    model=settings.ZHIPUAI_EMBEDDING_MODEL,
                    timeout=settings.ZHIPUAI_TIMEOUT if hasattr(settings, 'ZHIPUAI_TIMEOUT') else 60
                )

                logger.info(
                    f"智谱AI Embedding初始化成功",
                    extra={
                        "model": settings.ZHIPUAI_EMBEDDING_MODEL,
                        "dimensions": settings.ZHIPUAI_EMBEDDING_DIMENSIONS
                    }
                )
            else:
                # 本地Embedding模式或其他模式，暂不初始化
                logger.info(f"Embedding类型: {embedding_type}，暂未实现")

        except Exception as e:
            logger.error(
                f"Embedding初始化失败: {str(e)}",
                exc_info=True
            )
            raise

    def get_embeddings(self) -> Embeddings:
        """
        获取Embedding实例

        Returns:
            Embeddings: Embedding实例
        """
        if self._embeddings is None:
            self._initialize_embeddings()
        return self._embeddings

    def reinitialize(self) -> None:
        """重新初始化Embedding"""
        self._embeddings = None
        self._initialize_embeddings()
# 全局Embedding服务实例（延迟初始化）
_embedding_service: Optional[EmbeddingService] = None


def get_embedding_service() -> EmbeddingService:
    """
    获取Embedding服务实例

    Returns:
        EmbeddingService: Embedding服务实例
    """
    global _embedding_service
    if _embedding_service is None:
        _embedding_service = EmbeddingService()
    return _embedding_service


def get_embeddings() -> Embeddings:
    """
    获取Embedding实例的便捷函数

    Returns:
        Embeddings: Embedding实例
    """
    return embedding_service.get_embeddings()

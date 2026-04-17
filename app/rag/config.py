"""
RAG配置管理
"""
from typing import Optional
from pydantic import Field
from app.core.config import Settings


class RAGConfig:
    """RAG配置类"""

    def __init__(self, settings: Settings):
        """
        初始化RAG配置

        Args:
            settings: 应用配置
        """
        # 向量数据库配置
        self.vector_db_type = settings.VECTOR_DB_TYPE or "chroma"
        self.vector_db_path = settings.VECTOR_DB_PATH or "./data/vector_db"
        self.vector_db_collection_prefix = settings.VECTOR_DB_COLLECTION_PREFIX or "erp"

        # 文档处理配置
        self.chunk_size = settings.RAG_CHUNK_SIZE or 500
        self.chunk_overlap = settings.RAG_CHUNK_OVERLAP or 50

        # 检索配置
        self.top_k = settings.RAG_TOP_K or 5
        self.score_threshold = settings.RAG_SCORE_THRESHOLD or 0.7

        # 嵌入模型配置（使用智谱AI云端API）
        self.zhipuai_api_key = settings.ZHIPUAI_API_KEY
        self.zhipuai_api_base = settings.ZHIPUAI_API_BASE
        self.zhipuai_embedding_model = settings.ZHIPUAI_EMBEDDING_MODEL
        self.zhipuai_embedding_dimensions = settings.ZHIPUAI_EMBEDDING_DIMENSIONS

        # 文档存储配置
        self.document_storage_path = settings.DOCUMENT_STORAGE_PATH or "./data/documents"

        # 支持的文档类型
        self.supported_file_types = [
            ".pdf",
            ".docx",
            ".doc",
            ".txt",
            ".md"
        ]


# 创建全局RAG配置实例
def get_rag_config() -> RAGConfig:
    """获取RAG配置实例"""
    from app.core.config import settings
    return RAGConfig(settings)

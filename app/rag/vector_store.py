"""
向量存储模块
提供向量数据库的集成和管理
"""
from typing import List, Optional, Dict, Any
from langchain.docstore.document import Document
from langchain.vectorstores import Chroma
from langchain.embeddings.base import Embeddings
from app.rag.config import RAGConfig, get_rag_config
from app.services.embedding import get_embedding_service
from app.utils.logger import get_logger

logger = get_logger("vector_store")


class VectorStore:
    """向量存储类"""

    def __init__(
        self,
        config: Optional[RAGConfig] = None,
        embeddings: Optional[Embeddings] = None
    ):
        """
        初始化向量存储

        Args:
            config: RAG配置
            embeddings: 嵌入模型
        """
        self.config = config or get_rag_config()
        self._embeddings = embeddings
        self._stores: Dict[str, Chroma] = {}
    
    @property
    def embeddings(self) -> Embeddings:
        """获取或创建嵌入模型实例"""
        if self._embeddings is None:
            self._init_embeddings()
        return self._embeddings

    def _init_embeddings(self) -> None:
        """初始化嵌入模型"""
        try:
            # 使用EmbeddingService获取嵌入模型
            embedding_service = get_embedding_service()
            self.embeddings = embedding_service.get_embeddings()

            logger.info(
                f"嵌入模型初始化成功",
                extra={
                    "model": self.config.zhipuai_embedding_model,
                    "dimensions": self.config.zhipuai_embedding_dimensions
                }
            )

        except Exception as e:
            logger.error(
                f"嵌入模型初始化失败: {str(e)}",
                exc_info=True
            )
            raise

    def _get_collection_name(
        self,
        tenant_id: str,
        domain: str
    ) -> str:
        """
        获取集合名称

        Args:
            tenant_id: 租户ID
            domain: 业务领域

        Returns:
            str: 集合名称
        """
        return f"{self.config.vector_db_collection_prefix}_{tenant_id}_{domain}"

    def _get_store(
        self,
        tenant_id: str,
        domain: str
    ) -> Chroma:
        """
        获取或创建向量存储

        Args:
            tenant_id: 租户ID
            domain: 业务领域

        Returns:
            Chroma: 向量存储实例
        """
        collection_name = self._get_collection_name(tenant_id, domain)

        if collection_name not in self._stores:
            self._stores[collection_name] = Chroma(
                collection_name=collection_name,
                embedding_function=self.embeddings,
                persist_directory=self.config.vector_db_path
            )

        return self._stores[collection_name]

    async def add_documents(
        self,
        documents: List[Document],
        tenant_id: str,
        domain: str
    ) -> List[str]:
        """
        添加文档到向量存储

        Args:
            documents: 文档列表
            tenant_id: 租户ID
            domain: 业务领域

        Returns:
            List[str]: 文档ID列表
        """
        try:
            store = self._get_store(tenant_id, domain)

            # 添加文档
            ids = store.add_documents(documents)

            logger.info(
                f"成功添加 {len(documents)} 个文档到向量存储",
                extra={
                    "tenant_id": tenant_id,
                    "domain": domain,
                    "document_count": len(documents)
                }
            )

            return ids

        except Exception as e:
            logger.error(
                f"添加文档到向量存储失败: {str(e)}",
                extra={
                    "tenant_id": tenant_id,
                    "domain": domain,
                    "error": str(e)
                },
                exc_info=True
            )
            raise

    async def search(
        self,
        query: str,
        tenant_id: str,
        domain: Optional[str] = None,
        top_k: int = 5,
        score_threshold: float = 0.7
    ) -> List[Document]:
        """
        相似度检索

        Args:
            query: 查询文本
            tenant_id: 租户ID
            domain: 业务领域（可选）
            top_k: 返回数量
            score_threshold: 相似度阈值

        Returns:
            List[Document]: 相关文档列表
        """
        try:
            # 如果指定了领域，只在该领域检索
            if domain:
                store = self._get_store(tenant_id, domain)
                results = store.similarity_search_with_score(
                    query,
                    k=top_k
                )

                # 过滤低于阈值的结果
                filtered_results = [
                    doc for doc, score in results
                    if score >= (1 - score_threshold)
                ]

                return filtered_results

            # 否则在所有领域检索
            all_results = []
            for dom in ["purchase", "sales", "inventory", "finance"]:
                try:
                    store = self._get_store(tenant_id, dom)
                    results = store.similarity_search_with_score(
                        query,
                        k=top_k
                    )

                    # 过滤低于阈值的结果
                    filtered_results = [
                        (doc, score) for doc, score in results
                        if score >= (1 - score_threshold)
                    ]

                    all_results.extend(filtered_results)

                except Exception as e:
                    logger.warning(
                        f"在领域 {dom} 中检索失败: {str(e)}",
                        extra={
                            "tenant_id": tenant_id,
                            "domain": dom,
                            "error": str(e)
                        }
                    )
                    continue

            # 按相似度排序
            all_results.sort(key=lambda x: x[1], reverse=True)

            # 返回top_k个结果
            return [doc for doc, _ in all_results[:top_k]]

        except Exception as e:
            logger.error(
                f"向量检索失败: {str(e)}",
                extra={
                    "tenant_id": tenant_id,
                    "domain": domain,
                    "query": query,
                    "error": str(e)
                },
                exc_info=True
            )
            raise

    async def delete_documents(
        self,
        document_ids: List[str],
        tenant_id: str,
        domain: str
    ) -> bool:
        """
        删除文档

        Args:
            document_ids: 文档ID列表
            tenant_id: 租户ID
            domain: 业务领域

        Returns:
            bool: 是否成功
        """
        try:
            store = self._get_store(tenant_id, domain)
            store.delete(document_ids)

            logger.info(
                f"成功删除 {len(document_ids)} 个文档",
                extra={
                    "tenant_id": tenant_id,
                    "domain": domain,
                    "document_count": len(document_ids)
                }
            )

            return True

        except Exception as e:
            logger.error(
                f"删除文档失败: {str(e)}",
                extra={
                    "tenant_id": tenant_id,
                    "domain": domain,
                    "document_ids": document_ids,
                    "error": str(e)
                },
                exc_info=True
            )
            return False

    async def clear_collection(
        self,
        tenant_id: str,
        domain: str
    ) -> bool:
        """
        清空集合

        Args:
            tenant_id: 租户ID
            domain: 业务领域

        Returns:
            bool: 是否成功
        """
        try:
            collection_name = self._get_collection_name(tenant_id, domain)

            if collection_name in self._stores:
                del self._stores[collection_name]

            # 删除Chroma集合
            store = Chroma(
                collection_name=collection_name,
                embedding_function=self.embeddings,
                persist_directory=self.config.vector_db_path
            )
            store.delete_collection()

            logger.info(
                f"成功清空集合: {collection_name}",
                extra={
                    "tenant_id": tenant_id,
                    "domain": domain
                }
            )

            return True

        except Exception as e:
            logger.error(
                f"清空集合失败: {str(e)}",
                extra={
                    "tenant_id": tenant_id,
                    "domain": domain,
                    "error": str(e)
                },
                exc_info=True
            )
            return False

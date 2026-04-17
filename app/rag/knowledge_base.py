"""
知识库管理
提供知识库的创建、管理和检索功能
"""
from typing import List, Optional, Dict, Any
from langchain.docstore.document import Document
from app.rag.config import RAGConfig, get_rag_config
from app.rag.vector_store import VectorStore
from app.rag.document_processor import DocumentProcessor
from app.utils.logger import get_logger

logger = get_logger("knowledge_base")


class KnowledgeBase:
    """知识库管理类"""

    def __init__(
        self,
        config: Optional[RAGConfig] = None,
        vector_store: Optional[VectorStore] = None,
        document_processor: Optional[DocumentProcessor] = None
    ):
        """
        初始化知识库

        Args:
            config: RAG配置
            vector_store: 向量存储
            document_processor: 文档处理器
        """
        self.config = config or get_rag_config()
        self._vector_store = vector_store
        self.document_processor = document_processor or DocumentProcessor(self.config)
    
    @property
    def vector_store(self) -> VectorStore:
        """获取或创建向量存储实例"""
        if self._vector_store is None:
            self._vector_store = VectorStore(self.config)
        return self._vector_store

    async def add_document(
        self,
        file_path: str,
        tenant_id: str,
        domain: str,
        metadata: Optional[Dict[str, Any]] = None
    ) -> List[str]:
        """
        添加文档到知识库

        Args:
            file_path: 文件路径
            tenant_id: 租户ID
            domain: 业务领域
            metadata: 额外元数据

        Returns:
            List[str]: 文档ID列表
        """
        try:
            # 1. 处理文档
            documents = await self.document_processor.process_document(
                file_path,
                {
                    "tenant_id": tenant_id,
                    "domain": domain,
                    **(metadata or {})
                }
            )

            # 2. 添加到向量存储
            doc_ids = await self.vector_store.add_documents(
                documents,
                tenant_id,
                domain
            )

            logger.info(
                f"成功添加文档到知识库",
                extra={
                    "tenant_id": tenant_id,
                    "domain": domain,
                    "file_path": file_path,
                    "document_count": len(documents)
                }
            )

            return doc_ids

        except Exception as e:
            logger.error(
                f"添加文档到知识库失败: {str(e)}",
                extra={
                    "tenant_id": tenant_id,
                    "domain": domain,
                    "file_path": file_path,
                    "error": str(e)
                },
                exc_info=True
            )
            raise

    async def add_documents(
        self,
        file_paths: List[str],
        tenant_id: str,
        domain: str,
        metadata: Optional[Dict[str, Any]] = None
    ) -> Dict[str, List[str]]:
        """
        批量添加文档到知识库

        Args:
            file_paths: 文件路径列表
            tenant_id: 租户ID
            domain: 业务领域
            metadata: 额外元数据

        Returns:
            Dict[str, List[str]]: 文件路径到文档ID列表的映射
        """
        results = {}

        for file_path in file_paths:
            try:
                doc_ids = await self.add_document(
                    file_path=file_path,
                    tenant_id=tenant_id,
                    domain=domain,
                    metadata=metadata
                )
                results[file_path] = doc_ids

            except Exception as e:
                logger.error(
                    f"添加文档失败: {file_path}",
                    extra={
                        "file_path": file_path,
                        "error": str(e)
                    }
                )
                results[file_path] = []

        return results

    async def search(
        self,
        query: str,
        tenant_id: str,
        domain: Optional[str] = None,
        top_k: Optional[int] = None,
        score_threshold: Optional[float] = None
    ) -> List[Document]:
        """
        搜索知识库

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
            top_k = top_k or self.config.top_k
            score_threshold = score_threshold or self.config.score_threshold

            documents = await self.vector_store.search(
                query=query,
                tenant_id=tenant_id,
                domain=domain,
                top_k=top_k,
                score_threshold=score_threshold
            )

            logger.info(
                f"知识库检索完成",
                extra={
                    "tenant_id": tenant_id,
                    "domain": domain,
                    "query": query,
                    "result_count": len(documents),
                    "top_k": top_k
                }
            )

            return documents

        except Exception as e:
            logger.error(
                f"知识库检索失败: {str(e)}",
                extra={
                    "tenant_id": tenant_id,
                    "domain": domain,
                    "query": query,
                    "error": str(e)
                },
                exc_info=True
            )
            raise

    async def delete_document(
        self,
        document_id: str,
        tenant_id: str,
        domain: str
    ) -> bool:
        """
        删除文档

        Args:
            document_id: 文档ID
            tenant_id: 租户ID
            domain: 业务领域

        Returns:
            bool: 是否成功
        """
        try:
            success = await self.vector_store.delete_documents(
                document_ids=[document_id],
                tenant_id=tenant_id,
                domain=domain
            )

            if success:
                logger.info(
                    f"成功删除文档",
                    extra={
                        "tenant_id": tenant_id,
                        "domain": domain,
                        "document_id": document_id
                    }
                )

            return success

        except Exception as e:
            logger.error(
                f"删除文档失败: {str(e)}",
                extra={
                    "tenant_id": tenant_id,
                    "domain": domain,
                    "document_id": document_id,
                    "error": str(e)
                },
                exc_info=True
            )
            return False

    async def delete_documents(
        self,
        document_ids: List[str],
        tenant_id: str,
        domain: str
    ) -> bool:
        """
        批量删除文档

        Args:
            document_ids: 文档ID列表
            tenant_id: 租户ID
            domain: 业务领域

        Returns:
            bool: 是否成功
        """
        try:
            success = await self.vector_store.delete_documents(
                document_ids=document_ids,
                tenant_id=tenant_id,
                domain=domain
            )

            if success:
                logger.info(
                    f"成功删除 {len(document_ids)} 个文档",
                    extra={
                        "tenant_id": tenant_id,
                        "domain": domain,
                        "document_count": len(document_ids)
                    }
                )

            return success

        except Exception as e:
            logger.error(
                f"批量删除文档失败: {str(e)}",
                extra={
                    "tenant_id": tenant_id,
                    "domain": domain,
                    "document_count": len(document_ids),
                    "error": str(e)
                },
                exc_info=True
            )
            return False

    async def clear_domain(
        self,
        tenant_id: str,
        domain: str
    ) -> bool:
        """
        清空指定领域的知识库

        Args:
            tenant_id: 租户ID
            domain: 业务领域

        Returns:
            bool: 是否成功
        """
        try:
            success = await self.vector_store.clear_collection(
                tenant_id=tenant_id,
                domain=domain
            )

            if success:
                logger.info(
                    f"成功清空领域知识库",
                    extra={
                        "tenant_id": tenant_id,
                        "domain": domain
                    }
                )

            return success

        except Exception as e:
            logger.error(
                f"清空领域知识库失败: {str(e)}",
                extra={
                    "tenant_id": tenant_id,
                    "domain": domain,
                    "error": str(e)
                },
                exc_info=True
            )
            return False

    async def get_domain_stats(
        self,
        tenant_id: str,
        domain: str
    ) -> Dict[str, Any]:
        """
        获取领域知识库统计信息

        Args:
            tenant_id: 租户ID
            domain: 业务领域

        Returns:
            Dict[str, Any]: 统计信息
        """
        try:
            # TODO: 实现统计信息获取
            # 可以通过向量存储的元数据或单独的统计表获取
            return {
                "tenant_id": tenant_id,
                "domain": domain,
                "document_count": 0,
                "chunk_count": 0,
                "last_updated": None
            }

        except Exception as e:
            logger.error(
                f"获取领域统计信息失败: {str(e)}",
                extra={
                    "tenant_id": tenant_id,
                    "domain": domain,
                    "error": str(e)
                },
                exc_info=True
            )
            raise


# 创建全局知识库实例
_knowledge_base: Optional[KnowledgeBase] = None


def get_knowledge_base() -> KnowledgeBase:
    """
    获取全局知识库实例

    Returns:
        KnowledgeBase: 知识库实例
    """
    global _knowledge_base

    if _knowledge_base is None:
        _knowledge_base = KnowledgeBase()

    return _knowledge_base

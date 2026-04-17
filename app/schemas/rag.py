"""
RAG相关的Pydantic模型
定义RAG接口的请求和响应模型
"""
from typing import Any, Dict, List, Optional
from datetime import datetime
from pydantic import BaseModel, Field


# ========== 文档上传模型 ==========

class DocumentUploadRequest(BaseModel):
    """文档上传请求"""

    domain: str = Field(..., description="业务领域")
    metadata: Optional[Dict[str, Any]] = Field(default=None, description="文档元数据")


class DocumentUploadResponse(BaseModel):
    """文档上传响应"""

    success: bool = Field(..., description="是否成功")
    document_ids: List[str] = Field(default_factory=list, description="文档ID列表")
    message: str = Field(default="文档上传成功", description="响应消息")


# ========== 文档检索模型 ==========

class DocumentChunk(BaseModel):
    """文档分块"""

    content: str = Field(..., description="文档内容")
    metadata: Dict[str, Any] = Field(default_factory=dict, description="元数据")
    score: Optional[float] = Field(default=None, description="相似度分数")


class KnowledgeSearchRequest(BaseModel):
    """知识库搜索请求"""

    query: str = Field(..., min_length=1, max_length=500, description="查询文本")
    domain: Optional[str] = Field(default=None, description="业务领域")
    top_k: int = Field(default=5, ge=1, le=10, description="返回数量")


class KnowledgeSearchResponse(BaseModel):
    """知识库搜索响应"""

    query: str = Field(..., description="查询文本")
    documents: List[DocumentChunk] = Field(default_factory=list, description="相关文档列表")
    total: int = Field(default=0, description="总文档数")


# ========== 文档管理模型 ==========

class DocumentInfo(BaseModel):
    """文档信息"""

    document_id: str = Field(..., description="文档ID")
    file_name: str = Field(..., description="文件名")
    domain: str = Field(..., description="业务领域")
    upload_time: datetime = Field(..., description="上传时间")
    uploaded_by: str = Field(..., description="上传者")
    chunk_count: int = Field(..., description="分块数量")


class DocumentListResponse(BaseModel):
    """文档列表响应"""

    documents: List[DocumentInfo] = Field(default_factory=list, description="文档列表")
    total: int = Field(default=0, description="总文档数")


# ========== 知识库统计模型 ==========

class DomainStats(BaseModel):
    """领域统计信息"""

    domain: str = Field(..., description="业务领域")
    document_count: int = Field(default=0, description="文档数量")
    chunk_count: int = Field(default=0, description="分块数量")
    last_updated: Optional[datetime] = Field(default=None, description="最后更新时间")


class KnowledgeBaseStats(BaseModel):
    """知识库统计信息"""

    tenant_id: str = Field(..., description="租户ID")
    domains: Dict[str, DomainStats] = Field(default_factory=dict, description="各领域统计")
    total_documents: int = Field(default=0, description="总文档数")
    total_chunks: int = Field(default=0, description="总分块数")
    last_updated: Optional[datetime] = Field(default=None, description="最后更新时间")

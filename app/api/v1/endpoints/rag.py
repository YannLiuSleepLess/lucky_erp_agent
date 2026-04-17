"""
RAG API端点
提供知识库管理和检索接口
"""
from typing import List
from fastapi import APIRouter, Depends, UploadFile, File, HTTPException, status
from app.schemas.rag import (
    DocumentUploadRequest,
    DocumentUploadResponse,
    KnowledgeSearchRequest,
    KnowledgeSearchResponse,
    DocumentChunk,
    KnowledgeBaseStats
)
from app.core.security import get_current_active_user
from app.core.tenant import get_tenant_id
from app.rag.knowledge_base import get_knowledge_base
from app.utils.logger import get_logger

router = APIRouter()
logger = get_logger("rag_api")


@router.post("/documents/upload", response_model=DocumentUploadResponse)
async def upload_document(
    file: UploadFile = File(...),
    domain: str = None,
    metadata: dict = None,
    tenant_id: str = Depends(get_tenant_id),
    current_user: dict = Depends(get_current_active_user)
):
    """
    上传文档到知识库

    Args:
        file: 上传的文件
        domain: 业务领域
        metadata: 文档元数据
        tenant_id: 租户ID
        current_user: 当前用户

    Returns:
        DocumentUploadResponse: 上传结果
    """
    try:
        logger.info(
            "收到文档上传请求",
            extra={
                "tenant_id": tenant_id,
                "user_id": current_user.get("sub"),
                "file_name": file.filename,
                "domain": domain
            }
        )

        # 验证文件类型
        allowed_extensions = [".pdf", ".docx", ".doc", ".txt", ".md"]
        if not any(file.filename.lower().endswith(ext) for ext in allowed_extensions):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"不支持的文件类型。支持的类型: {', '.join(allowed_extensions)}"
            )

        # 保存文件
        import os
        from pathlib import Path

        # 确保目录存在
        upload_dir = Path("./data/uploads") / tenant_id / domain
        upload_dir.mkdir(parents=True, exist_ok=True)

        # 保存文件
        file_path = upload_dir / file.filename
        with open(file_path, "wb") as buffer:
            content = await file.read()
            buffer.write(content)

        # 添加到知识库
        knowledge_base = get_knowledge_base()
        doc_ids = await knowledge_base.add_document(
            file_path=str(file_path),
            tenant_id=tenant_id,
            domain=domain,
            metadata={
                "uploaded_by": current_user.get("sub"),
                "upload_time": None,
                **(metadata or {})
            }
        )

        logger.info(
            "文档上传成功",
            extra={
                "tenant_id": tenant_id,
                "user_id": current_user.get("sub"),
                "file_name": file.filename,
                "document_count": len(doc_ids)
            }
        )

        return DocumentUploadResponse(
            success=True,
            document_ids=doc_ids,
            message=f"成功上传 {len(doc_ids)} 个文档分块"
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(
            f"文档上传失败: {str(e)}",
            exc_info=True
        )
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="文档上传失败"
        )


@router.get("/knowledge/search", response_model=KnowledgeSearchResponse)
async def search_knowledge(
    query: str,
    domain: str = None,
    top_k: int = 5,
    tenant_id: str = Depends(get_tenant_id),
    current_user: dict = Depends(get_current_active_user)
):
    """
    搜索知识库

    Args:
        query: 查询文本
        domain: 业务领域（可选）
        top_k: 返回数量
        tenant_id: 租户ID
        current_user: 当前用户

    Returns:
        KnowledgeSearchResponse: 搜索结果
    """
    try:
        logger.info(
            "收到知识库搜索请求",
            extra={
                "tenant_id": tenant_id,
                "user_id": current_user.get("sub"),
                "query": query,
                "domain": domain,
                "top_k": top_k
            }
        )

        # 搜索知识库
        knowledge_base = get_knowledge_base()
        documents = await knowledge_base.search(
            query=query,
            tenant_id=tenant_id,
            domain=domain,
            top_k=top_k
        )

        # 转换为响应格式
        document_chunks = [
            DocumentChunk(
                content=doc.page_content,
                metadata=doc.metadata
            )
            for doc in documents
        ]

        logger.info(
            "知识库搜索完成",
            extra={
                "tenant_id": tenant_id,
                "user_id": current_user.get("sub"),
                "query": query,
                "result_count": len(document_chunks)
            }
        )

        return KnowledgeSearchResponse(
            query=query,
            documents=document_chunks,
            total=len(document_chunks)
        )

    except Exception as e:
        logger.error(
            f"知识库搜索失败: {str(e)}",
            exc_info=True
        )
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="知识库搜索失败"
        )


@router.delete("/documents/{document_id}")
async def delete_document(
    document_id: str,
    domain: str,
    tenant_id: str = Depends(get_tenant_id),
    current_user: dict = Depends(get_current_active_user)
):
    """
    删除文档

    Args:
        document_id: 文档ID
        domain: 业务领域
        tenant_id: 租户ID
        current_user: 当前用户

    Returns:
        Dict: 删除结果
    """
    try:
        logger.info(
            "收到文档删除请求",
            extra={
                "tenant_id": tenant_id,
                "user_id": current_user.get("sub"),
                "document_id": document_id,
                "domain": domain
            }
        )

        # 删除文档
        knowledge_base = get_knowledge_base()
        success = await knowledge_base.delete_document(
            document_id=document_id,
            tenant_id=tenant_id,
            domain=domain
        )

        if success:
            logger.info(
                "文档删除成功",
                extra={
                    "tenant_id": tenant_id,
                    "user_id": current_user.get("sub"),
                    "document_id": document_id
                }
            )
            return {"success": True, "message": "文档删除成功"}
        else:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="文档删除失败"
            )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(
            f"文档删除失败: {str(e)}",
            exc_info=True
        )
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="文档删除失败"
        )


@router.delete("/domains/{domain}/clear")
async def clear_domain_knowledge(
    domain: str,
    tenant_id: str = Depends(get_tenant_id),
    current_user: dict = Depends(get_current_active_user)
):
    """
    清空指定领域的知识库

    Args:
        domain: 业务领域
        tenant_id: 租户ID
        current_user: 当前用户

    Returns:
        Dict: 清空结果
    """
    try:
        logger.info(
            "收到清空领域知识库请求",
            extra={
                "tenant_id": tenant_id,
                "user_id": current_user.get("sub"),
                "domain": domain
            }
        )

        # 清空领域知识库
        knowledge_base = get_knowledge_base()
        success = await knowledge_base.clear_domain(
            tenant_id=tenant_id,
            domain=domain
        )

        if success:
            logger.info(
                "领域知识库清空成功",
                extra={
                    "tenant_id": tenant_id,
                    "user_id": current_user.get("sub"),
                    "domain": domain
                }
            )
            return {"success": True, "message": "领域知识库清空成功"}
        else:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="领域知识库清空失败"
            )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(
            f"清空领域知识库失败: {str(e)}",
            exc_info=True
        )
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="清空领域知识库失败"
        )


@router.get("/domains/{domain}/stats")
async def get_domain_stats(
    domain: str,
    tenant_id: str = Depends(get_tenant_id),
    current_user: dict = Depends(get_current_active_user)
):
    """
    获取领域知识库统计信息

    Args:
        domain: 业务领域
        tenant_id: 租户ID
        current_user: 当前用户

    Returns:
        Dict: 统计信息
    """
    try:
        logger.info(
            "收到获取领域统计信息请求",
            extra={
                "tenant_id": tenant_id,
                "user_id": current_user.get("sub"),
                "domain": domain
            }
        )

        # 获取统计信息
        knowledge_base = get_knowledge_base()
        stats = await knowledge_base.get_domain_stats(
            tenant_id=tenant_id,
            domain=domain
        )

        return stats

    except Exception as e:
        logger.error(
            f"获取领域统计信息失败: {str(e)}",
            exc_info=True
        )
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="获取统计信息失败"
        )

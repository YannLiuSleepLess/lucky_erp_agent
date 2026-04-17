"""
测试API端点
用于验证框架和LLM、Embedding连接
"""
from fastapi import APIRouter, Depends, HTTPException
from app.services.llm import get_llm_service
from app.services.embedding import get_embedding_service
from app.utils.logger import get_logger

router = APIRouter()
logger = get_logger("test_api")


@router.get("/health")
async def health_check():
    """健康检查"""
    return {
        "status": "ok",
        "service": "ERP Agent Service"
    }


@router.get("/llm/test")
async def test_llm():
    """测试LLM连接"""
    try:
        # 测试连接
        llm_service = get_llm_service()
        success = await llm_service.test_connection()

        if success:
            return {
                "status": "success",
                "message": "LLM连接成功"
            }
        else:
            raise HTTPException(
                status_code=500,
                detail="LLM连接失败"
            )
    except Exception as e:
        logger.error(f"LLM测试失败: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"LLM测试失败: {str(e)}"
        )


@router.post("/llm/chat")
async def chat_test(message: str = "你好"):
    """测试LLM对话"""
    try:
        llm_service = get_llm_service()
        llm = llm_service.get_llm()
        response = await llm.ainvoke(message)

        return {
            "status": "success",
            "message": message,
            "response": str(response)
        }
    except Exception as e:
        logger.error(f"LLM对话测试失败: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"LLM对话测试失败: {str(e)}"
        )


@router.post("/embedding/test")
async def test_embedding(text: str = "这是一段测试文本"):
    """测试Embedding功能"""
    try:
        embedding_service = get_embedding_service()
        embeddings = embedding_service.get_embeddings()
        embedding = await embeddings.aembed_query(text)

        return {
            "status": "success",
            "text": text,
            "dimensions": len(embedding),
            "embedding": embedding[:10]  # 只返回前10个维度作为示例
        }
    except Exception as e:
        logger.error(f"Embedding测试失败: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Embedding测试失败: {str(e)}"
        )


@router.post("/embedding/batch")
async def test_embedding_batch(texts: list = ["文本1", "文本2", "文本3"]):
    """测试批量Embedding功能"""
    try:
        embedding_service = get_embedding_service()
        embeddings = embedding_service.get_embeddings()
        embedding_list = await embeddings.aembed_documents(texts)

        return {
            "status": "success",
            "count": len(texts),
            "dimensions": len(embedding_list[0]) if embedding_list else 0,
            "embeddings": [e[:10] for e in embedding_list]  # 只返回前10个维度作为示例
        }
    except Exception as e:
        logger.error(f"批量Embedding测试失败: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"批量Embedding测试失败: {str(e)}"
        )

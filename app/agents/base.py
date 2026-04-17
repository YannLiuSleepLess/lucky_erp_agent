"""
Agent基类模块
定义所有Agent的基类和通用接口
"""
from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional
from langchain.agents import AgentExecutor
from langchain.chat_models.base import BaseChatModel
from langchain.memory import ConversationBufferMemory
from langchain.schema import BaseMessage
from langchain.docstore.document import Document
from app.core.tenant import TenantContext
from app.schemas.chat import AgentExecutionRecord
from app.utils.logger import LoggerMixin


class BaseAgent(ABC, LoggerMixin):
    """Agent基类，支持可选的RAG功能"""

    def __init__(
        self,
        llm: BaseChatModel,
        agent_type: str,
        tools: List[Any],
        knowledge_base: Optional[Any] = None,
        enable_rag: bool = False,
        rag_top_k: int = 3,
        rag_score_threshold: float = 0.7,
        max_iterations: int = 10,
        max_execution_time: int = 300,
        verbose: bool = False
    ):
        """
        初始化Agent

        Args:
            llm: LLM模型实例
            agent_type: Agent类型
            tools: Tool列表
            knowledge_base: 知识库实例（可选）
            enable_rag: 是否启用RAG功能
            rag_top_k: RAG检索返回的文档数量
            rag_score_threshold: RAG检索相似度阈值
            max_iterations: 最大迭代次数
            max_execution_time: 最大执行时间(秒)
            verbose: 是否输出详细日志
        """
        self.llm = llm
        self.agent_type = agent_type
        self.tools = tools
        self.knowledge_base = knowledge_base
        self.enable_rag = enable_rag
        self.rag_top_k = rag_top_k
        self.rag_score_threshold = rag_score_threshold
        self.max_iterations = max_iterations
        self.max_execution_time = max_execution_time
        self.verbose = verbose

        # 初始化记忆
        self.memory = ConversationBufferMemory(
            memory_key="chat_history",
            return_messages=True
        )

        # 创建Agent执行器
        self.agent_executor = self._create_agent_executor()

    @abstractmethod
    def get_prompt(self) -> str:
        """
        获取Agent的Prompt模板

        Returns:
            str: Prompt模板
        """
        pass

    def _create_agent_executor(self) -> AgentExecutor:
        """
        创建Agent执行器

        Returns:
            AgentExecutor: Agent执行器实例
        """
        from langchain.agents import initialize_agent, AgentType

        return initialize_agent(
            tools=self.tools,
            llm=self.llm,
            agent=AgentType.CONVERSATIONAL_REACT_DESCRIPTION,
            verbose=self.verbose,
            memory=self.memory,
            max_iterations=self.max_iterations,
            max_execution_time=self.max_execution_time,
            handle_parsing_errors=True
        )

    async def execute(
        self,
        input_text: str,
        tenant_context: TenantContext,
        session_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        执行Agent

        Args:
            input_text: 用户输入
            tenant_context: 租户上下文
            session_id: 会话ID

        Returns:
            Dict[str, Any]: 执行结果
        """
        try:
            self.logger.info(
                f"执行Agent: {self.agent_type}",
                extra={
                    "agent_type": self.agent_type,
                    "session_id": session_id,
                    "tenant_id": tenant_context.tenant_id,
                    "enable_rag": self.enable_rag
                }
            )

            # 1. 如果启用RAG，先检索相关知识
            rag_context = ""
            retrieved_docs = []
            if self.enable_rag and self.knowledge_base:
                retrieved_docs = await self._retrieve_relevant_documents(
                    input_text,
                    tenant_context
                )
                rag_context = self._build_rag_context(retrieved_docs)

            # 2. 准备输入（包含RAG上下文）
            inputs = {
                "input": input_text,
                "tenant_context": tenant_context.to_dict(),
                "rag_context": rag_context
            }

            # 3. 执行Agent
            result = await self.agent_executor.arun(inputs)

            self.logger.info(
                f"Agent执行完成: {self.agent_type}",
                extra={
                    "agent_type": self.agent_type,
                    "session_id": session_id,
                    "result": result,
                    "retrieved_docs_count": len(retrieved_docs)
                }
            )

            return {
                "success": True,
                "result": result,
                "agent_type": self.agent_type,
                "retrieved_docs": len(retrieved_docs),
                "rag_context": rag_context
            }

        except Exception as e:
            self.logger.error(
                f"Agent执行失败: {self.agent_type}",
                extra={
                    "agent_type": self.agent_type,
                    "session_id": session_id,
                    "error": str(e)
                },
                exc_info=True
            )
            return {
                "success": False,
                "error": str(e),
                "agent_type": self.agent_type
            }

    def clear_memory(self) -> None:
        """清除Agent记忆"""
        self.memory.clear()

    def get_memory(self) -> List[BaseMessage]:
        """
        获取Agent记忆

        Returns:
            List[BaseMessage]: 记忆消息列表
        """
        return self.memory.chat_memory.messages

    async def _retrieve_relevant_documents(
        self,
        query: str,
        tenant_context: TenantContext
    ) -> List[Document]:
        """
        检索相关文档

        Args:
            query: 查询文本
            tenant_context: 租户上下文

        Returns:
            List[Document]: 相关文档列表
        """
        try:
            documents = await self.knowledge_base.search(
                query=query,
                tenant_id=tenant_context.tenant_id,
                domain=self.agent_type,
                top_k=self.rag_top_k,
                score_threshold=self.rag_score_threshold
            )

            self.logger.info(
                f"检索到 {len(documents)} 个相关文档",
                extra={
                    "agent_type": self.agent_type,
                    "query": query,
                    "document_count": len(documents)
                }
            )

            return documents

        except Exception as e:
            self.logger.error(
                f"检索相关文档失败: {str(e)}",
                extra={
                    "agent_type": self.agent_type,
                    "query": query,
                    "error": str(e)
                },
                exc_info=True
            )
            return []

    def _build_rag_context(
        self,
        documents: List[Document]
    ) -> str:
        """
        构建RAG上下文

        Args:
            documents: 相关文档列表

        Returns:
            str: 格式化的上下文文本
        """
        if not documents:
            return "未找到相关参考文档。"

        context_parts = []
        for idx, doc in enumerate(documents, 1):
            context_parts.append(
                f"参考文档{idx}：
"
                f"{doc.page_content}
"
                f"来源：{doc.metadata.get('source', '未知')}
"
                f"文件名：{doc.metadata.get('file_name', '未知')}
"
            )

        return "
".join(context_parts)

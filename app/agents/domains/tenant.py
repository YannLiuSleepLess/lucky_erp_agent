"""
租户领域Agent
负责处理租户相关的业务请求
"""
from typing import Any, Dict, List
from langchain.chat_models.base import BaseChatModel
from langchain.prompts import PromptTemplate
from app.agents.base import BaseAgent
from app.core.tenant import TenantContext
from app.utils.logger import get_logger

logger = get_logger("tenant_agent")


class TenantAgent(BaseAgent):
    """租户领域Agent"""

    def __init__(
        self,
        llm: BaseChatModel,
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
        初始化租户Agent

        Args:
            llm: LLM模型实例
            tools: Tool列表
            knowledge_base: 知识库实例（可选）
            enable_rag: 是否启用RAG功能
            rag_top_k: RAG检索返回的文档数量
            rag_score_threshold: RAG检索相似度阈值
            max_iterations: 最大迭代次数
            max_execution_time: 最大执行时间(秒)
            verbose: 是否输出详细日志
        """
        super().__init__(
            llm=llm,
            agent_type="tenant",
            tools=tools,
            knowledge_base=knowledge_base,
            enable_rag=enable_rag,
            rag_top_k=rag_top_k,
            rag_score_threshold=rag_score_threshold,
            max_iterations=max_iterations,
            max_execution_time=max_execution_time,
            verbose=verbose
        )

    def get_prompt(self) -> str:
        """
        获取租户Agent的Prompt模板

        Returns:
            str: Prompt模板
        """
        return """你是租户领域的专家Agent，负责处理以下租户相关业务：

核心能力：
1. 租户信息查询
2. 租户初始化
3. 租户配置管理
4. 租户数据隔离
5. 租户状态管理

相关知识：
{rag_context}

可用工具：
- query_tenant_info: 查询租户信息
- initialize_tenant: 初始化租户
- update_tenant_config: 更新租户配置
- query_tenant_config: 查询租户配置
- activate_tenant: 激活租户
- deactivate_tenant: 停用租户
- query_tenant_status: 查询租户状态
- query_tenant_users: 查询租户用户列表

处理规则：
1. 首先理解用户的具体需求
2. 参考相关知识库中的信息（如果有）
3. 选择合适的工具执行操作
4. 整合工具返回的数据
5. 以清晰易懂的方式返回结果
6. 租户操作需要特别谨慎，确保操作正确
7. 租户初始化和配置变更需要记录详细日志

当前租户：{tenant_id}
当前用户：{user_id}

请使用以下工具完成用户的请求：
{tools}

使用以下格式思考：
Thought: 我应该思考什么
Action: 我应该采取的行动
Action Input: 行动的输入
Observation: 行动的结果
... (这个 Thought/Action/Action Input/Observation 可以重复N次)
Thought: 我现在知道最终答案了
Final Answer: 对原始输入问题的最终答案

开始！

{chat_history}
Question: {input}
{agent_scratchpad}"""

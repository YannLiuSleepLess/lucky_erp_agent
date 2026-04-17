"""
Agent工厂模块
负责创建和管理所有领域Agent
"""
from typing import Dict, List, Optional
from langchain.chat_models.base import BaseChatModel
from app.agents.domains import (
    PurchaseAgent,
    SalesAgent,
    InventoryAgent,
    FinanceAgent,
    PermissionAgent,
    TenantAgent,
)
from app.tools.registry import ToolRegistry
from app.rag.knowledge_base import KnowledgeBase
from app.utils.logger import get_logger

logger = get_logger("agent_factory")


class AgentFactory:
    """Agent工厂类"""

    def __init__(
        self,
        llm: BaseChatModel,
        tool_registry: ToolRegistry,
        knowledge_base: Optional[KnowledgeBase] = None,
        use_rag: bool = False
    ):
        """
        初始化Agent工厂

        Args:
            llm: LLM模型实例
            tool_registry: Tool注册中心
            knowledge_base: 知识库实例（可选）
            use_rag: 是否使用RAG增强
        """
        self.llm = llm
        self.tool_registry = tool_registry
        self.knowledge_base = knowledge_base
        self.use_rag = use_rag
        self._agents: Dict[str, any] = {}

    def create_agent(
        self,
        domain: str,
        use_rag: Optional[bool] = None
    ):
        """
        创建指定领域的Agent

        Args:
            domain: 领域名称
            use_rag: 是否使用RAG增强（None则使用工厂默认值）

        Returns:
            Agent实例
        """
        should_use_rag = use_rag if use_rag is not None else self.use_rag

        # 检查是否已创建
        agent_key = f"{domain}_rag" if should_use_rag else domain
        if agent_key in self._agents:
            return self._agents[agent_key]

        # 获取该领域的工具
        tools = self.tool_registry.get_tools_by_domain(domain)

        # 根据领域创建对应的Agent
        agent = self._create_agent_by_domain(domain, tools, should_use_rag)

        # 缓存Agent
        self._agents[agent_key] = agent

        logger.info(
            f"创建{domain}领域Agent{'(RAG增强)' if should_use_rag else ''}",
            extra={
                "domain": domain,
                "use_rag": should_use_rag,
                "tools_count": len(tools)
            }
        )

        return agent

    def _create_agent_by_domain(
        self,
        domain: str,
        tools: List,
        use_rag: bool
    ):
        """
        根据领域创建对应的Agent

        Args:
            domain: 领域名称
            tools: 工具列表
            use_rag: 是否使用RAG增强

        Returns:
            Agent实例
        """
        agent_classes = {
            "purchase": PurchaseAgent,
            "sales": SalesAgent,
            "inventory": InventoryAgent,
            "finance": FinanceAgent,
            "permission": PermissionAgent,
            "tenant": TenantAgent,
        }

        if domain not in agent_classes:
            raise ValueError(f"未知的领域: {domain}")

        agent_class = agent_classes[domain]

        # 创建Agent实例
        if use_rag and self.knowledge_base is None:
            raise ValueError("使用RAG增强需要提供knowledge_base")

        return agent_class(
            llm=self.llm,
            tools=tools,
            knowledge_base=self.knowledge_base if use_rag else None,
            enable_rag=use_rag,
            rag_top_k=3,
            rag_score_threshold=0.7
        )

    def create_all_agents(self, use_rag: Optional[bool] = None) -> Dict[str, any]:
        """
        创建所有领域的Agent

        Args:
            use_rag: 是否使用RAG增强（None则使用工厂默认值）

        Returns:
            所有Agent的字典
        """
        agents = {}
        domains = self.tool_registry.list_domains()

        for domain in domains:
            try:
                agent = self.create_agent(domain, use_rag)
                agents[domain] = agent
            except Exception as e:
                logger.error(
                    f"创建{domain}领域Agent失败: {str(e)}",
                    extra={"domain": domain, "error": str(e)},
                    exc_info=True
                )

        return agents

    def get_agent(self, domain: str, use_rag: Optional[bool] = None):
        """
        获取指定领域的Agent（如果不存在则创建）

        Args:
            domain: 领域名称
            use_rag: 是否使用RAG增强（None则使用工厂默认值）

        Returns:
            Agent实例
        """
        return self.create_agent(domain, use_rag)

    def clear_cache(self):
        """清除Agent缓存"""
        self._agents.clear()
        logger.info("已清除所有Agent缓存")

"""
路由Agent模块
负责接收用户请求并智能分发给对应的领域Agent
"""
from typing import Any, Dict, Optional
from langchain.chat_models.base import BaseChatModel
from langchain.prompts import PromptTemplate
from app.agents.base import BaseAgent
from app.core.tenant import TenantContext
from app.utils.logger import logger


class Intent:
    """用户意图"""

    def __init__(
        self,
        domain: str,
        intent: str,
        is_cross_domain: bool = False,
        domains: Optional[list] = None
    ):
        self.domain = domain
        self.intent = intent
        self.is_cross_domain = is_cross_domain
        self.domains = domains or []

    def to_dict(self) -> dict:
        """转换为字典"""
        return {
            "domain": self.domain,
            "intent": self.intent,
            "is_cross_domain": self.is_cross_domain,
            "domains": self.domains
        }


class IntentClassifier:
    """意图分类器"""

    INTENT_PROMPT = PromptTemplate(
        input_variables=["user_input"],
        template="""分析以下用户请求，识别其业务领域和具体意图。

可选业务领域：
- purchase: 采购相关（采购订单、采购申请、供应商等）
- sales: 销售相关（销售订单、客户、销售统计等）
- inventory: 库存相关（库存查询、出入库、调拨等）
- finance: 财务相关（应付账款、应收账款、付款等）
- permission: 权限相关（角色、菜单、权限配置等）
- tenant: 租户相关（租户管理、租户初始化等）

用户请求：{user_input}

请以JSON格式返回，格式如下：
{{
    "domain": "业务领域",
    "intent": "具体意图",
    "is_cross_domain": false,
    "domains": []
}}
"""
    )

    def __init__(self, llm: BaseChatModel):
        """
        初始化意图分类器

        Args:
            llm: LLM模型实例
        """
        self.llm = llm

    async def classify(self, user_input: str) -> Intent:
        """
        分类用户意图

        Args:
            user_input: 用户输入

        Returns:
            Intent: 用户意图
        """
        try:
            # 使用LLM进行意图分类
            response = await self.llm.apredict(
                self.INTENT_PROMPT.format(user_input=user_input)
            )

            import json
            intent_data = json.loads(response)

            return Intent(
                domain=intent_data.get("domain", "unknown"),
                intent=intent_data.get("intent", ""),
                is_cross_domain=intent_data.get("is_cross_domain", False),
                domains=intent_data.get("domains", [])
            )

        except Exception as e:
            logger.error(f"意图分类失败: {str(e)}", exc_info=True)
            # 返回默认意图
            return Intent(
                domain="unknown",
                intent="unknown",
                is_cross_domain=False
            )


class RouterAgent:
    """路由Agent"""

    def __init__(
        self,
        llm: BaseChatModel,
        domain_agents: Dict[str, BaseAgent]
    ):
        """
        初始化路由Agent

        Args:
            llm: LLM模型实例
            domain_agents: 领域Agent字典
        """
        self.llm = llm
        self.domain_agents = domain_agents
        self.intent_classifier = IntentClassifier(llm)

    async def process_request(
        self,
        user_input: str,
        tenant_context: TenantContext,
        session_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        处理用户请求

        Args:
            user_input: 用户输入
            tenant_context: 租户上下文
            session_id: 会话ID

        Returns:
            Dict[str, Any]: 处理结果
        """
        try:
            logger.info(
                "路由Agent处理请求",
                extra={
                    "session_id": session_id,
                    "tenant_id": tenant_context.tenant_id,
                    "user_input": user_input
                }
            )

            # 1. 意图识别
            intent = await self.intent_classifier.classify(user_input)

            logger.info(
                f"识别到用户意图: {intent.domain} - {intent.intent}",
                extra={
                    "session_id": session_id,
                    "intent": intent.to_dict()
                }
            )

            # 2. 判断是否为跨领域请求
            if intent.is_cross_domain:
                # 跨领域请求，需要多个Agent协作
                return await self._handle_cross_domain_request(
                    user_input,
                    intent.domains,
                    tenant_context,
                    session_id
                )
            else:
                # 单领域请求，直接分发给对应Agent
                agent = self.domain_agents.get(intent.domain)
                if not agent:
                    logger.warning(
                        f"未找到领域Agent: {intent.domain}",
                        extra={
                            "session_id": session_id,
                            "domain": intent.domain
                        }
                    )
                    return {
                        "success": False,
                        "error": f"未找到领域Agent: {intent.domain}",
                        "agent_type": "router"
                    }

                return await agent.execute(
                    user_input,
                    tenant_context,
                    session_id
                )

        except Exception as e:
            logger.error(
                f"路由Agent处理请求失败: {str(e)}",
                extra={
                    "session_id": session_id,
                    "error": str(e)
                },
                exc_info=True
            )
            return {
                "success": False,
                "error": str(e),
                "agent_type": "router"
            }

    async def _handle_cross_domain_request(
        self,
        user_input: str,
        domains: list,
        tenant_context: TenantContext,
        session_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        处理跨领域请求

        Args:
            user_input: 用户输入
            domains: 涉及的领域列表
            tenant_context: 租户上下文
            session_id: 会话ID

        Returns:
            Dict[str, Any]: 处理结果
        """
        results = []

        for domain in domains:
            agent = self.domain_agents.get(domain)
            if agent:
                result = await agent.execute(
                    user_input,
                    tenant_context,
                    session_id
                )
                results.append(result)

        # 聚合结果
        return {
            "success": all(r.get("success", False) for r in results),
            "results": results,
            "agent_type": "router"
        }

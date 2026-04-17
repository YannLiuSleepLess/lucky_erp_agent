"""
Tool注册中心
管理所有可用的Tool，按领域分类
"""
from typing import Dict, List, Optional
from app.tools.base import ERPTool
from app.utils.logger import get_logger

logger = get_logger("tool_registry")


class ToolRegistry:
    """Tool注册中心"""

    def __init__(self):
        """初始化Tool注册中心"""
        self._tools: Dict[str, ERPTool] = {}
        self._domain_tools: Dict[str, List[str]] = {
            "purchase": [],
            "sales": [],
            "inventory": [],
            "finance": [],
            "permission": [],
            "tenant": []
        }

    def register(self, tool: ERPTool, domain: str) -> None:
        """
        注册Tool到指定领域

        Args:
            tool: Tool实例
            domain: 领域名称
        """
        if tool.name in self._tools:
            logger.warning(f"Tool {tool.name} 已存在，将被覆盖")

        self._tools[tool.name] = tool

        if domain in self._domain_tools:
            self._domain_tools[domain].append(tool.name)
        else:
            logger.warning(f"未知领域: {domain}，Tool {tool.name} 将不会被分类")

        logger.info(
            f"注册Tool: {tool.name} 到领域: {domain}",
            extra={
                "tool_name": tool.name,
                "domain": domain
            }
        )

    def get_tool(self, name: str) -> Optional[ERPTool]:
        """
        获取指定Tool

        Args:
            name: Tool名称

        Returns:
            Optional[ERPTool]: Tool实例，如果不存在则返回None
        """
        return self._tools.get(name)

    def get_tools_by_domain(self, domain: str) -> List[ERPTool]:
        """
        获取指定领域的所有Tool

        Args:
            domain: 领域名称

        Returns:
            List[ERPTool]: Tool列表
        """
        tool_names = self._domain_tools.get(domain, [])
        return [self._tools[name] for name in tool_names if name in self._tools]

    def get_all_tools(self) -> List[ERPTool]:
        """
        获取所有Tool

        Returns:
            List[ERPTool]: 所有Tool列表
        """
        return list(self._tools.values())

    def list_domains(self) -> List[str]:
        """
        列出所有领域

        Returns:
            List[str]: 领域列表
        """
        return list(self._domain_tools.keys())

    def list_tools_by_domain(self) -> Dict[str, List[str]]:
        """
        按领域列出所有Tool

        Returns:
            Dict[str, List[str]]: 领域到Tool名称列表的映射
        """
        return self._domain_tools.copy()

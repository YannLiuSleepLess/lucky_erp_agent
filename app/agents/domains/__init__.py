"""
领域Agent模块
导出所有领域Agent
"""
from app.agents.domains.purchase import PurchaseAgent
from app.agents.domains.sales import SalesAgent
from app.agents.domains.inventory import InventoryAgent
from app.agents.domains.finance import FinanceAgent
from app.agents.domains.permission import PermissionAgent
from app.agents.domains.tenant import TenantAgent

__all__ = [
    "PurchaseAgent",
    "SalesAgent",
    "InventoryAgent",
    "FinanceAgent",
    "PermissionAgent",
    "TenantAgent",
]

"""
Trading Managers Module
"""

from agents.trading.managers.research_manager import create_research_manager
from agents.trading.managers.risk_manager import create_risk_manager

__all__ = [
    "create_research_manager",
    "create_risk_manager",
]
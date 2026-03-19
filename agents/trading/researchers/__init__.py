"""
Trading Researchers Module
"""

from agents.trading.researchers.bull_researcher import create_bull_researcher
from agents.trading.researchers.bear_researcher import create_bear_researcher

__all__ = [
    "create_bull_researcher",
    "create_bear_researcher",
]
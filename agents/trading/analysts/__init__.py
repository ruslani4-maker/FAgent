"""
Trading Analysts Module
"""

from agents.trading.analysts.market_analyst import create_market_analyst
from agents.trading.analysts.fundamentals_analyst import create_fundamentals_analyst
from agents.trading.analysts.news_analyst import create_news_analyst
from agents.trading.analysts.social_media_analyst import create_social_media_analyst

__all__ = [
    "create_market_analyst",
    "create_fundamentals_analyst",
    "create_news_analyst",
    "create_social_media_analyst",
]
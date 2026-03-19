"""
CreditAgents Debate Module
"""

from agents.credit.debate.red_team import create_red_team_agent
from agents.credit.debate.blue_team import create_blue_team_agent
from agents.credit.debate.judge import create_judge_agent

__all__ = [
    "create_red_team_agent",
    "create_blue_team_agent",
    "create_judge_agent",
]
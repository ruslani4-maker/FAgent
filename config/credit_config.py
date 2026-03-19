"""
信贷审贷系统默认配置
"""

import os

DEFAULT_CONFIG = {
    "project_dir": os.path.abspath(os.path.join(os.path.dirname(__file__), ".")),
    "results_dir": os.getenv("CREDITAGENTS_RESULTS_DIR", "./credit_results"),
    "data_cache_dir": os.path.join(
        os.path.abspath(os.path.join(os.path.dirname(__file__), ".")),
        "dataflows/data_cache",
    ),
    # LLM settings - 使用 DeepSeek
    "llm_provider": "deepseek",
    "deep_think_llm": "deepseek-chat",  # 改用 deepseek-chat 更快
    "quick_think_llm": "deepseek-chat",
    "backend_url": "https://api.deepseek.com/v1",
    # Provider-specific thinking configuration
    "google_thinking_level": None,
    "openai_reasoning_effort": None,
    # Debate settings
    "max_debate_rounds": 2,  # 减少辩论轮次加快速度
    "max_recur_limit": 100,
    # Data source configuration
    "data_source": "mock",  # mock, api, database
    # Risk thresholds
    "risk_thresholds": {
        "pd_high": 0.05,      # 高风险PD阈值
        "pd_medium": 0.02,    # 中风险PD阈值
        "lgd_high": 0.4,      # 高风险LGD阈值
        "lgd_medium": 0.25,   # 中风险LGD阈值
    },
    # Red line checks - 一票否决项
    "red_line_rules": [
        "blacklist",           # 黑名单
        "serious_violation",   # 严重违规
        "fraud_history",       # 欺诈历史
        "overdue_90_days",     # 90天以上逾期
    ],
}
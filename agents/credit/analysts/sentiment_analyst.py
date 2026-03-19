"""
舆情分析师
"""

from langchain_core.prompts import ChatPromptTemplate
from langchain_core.messages import HumanMessage
from agents.credit.utils.credit_tools import (
    get_public_sentiment,
    get_historical_repayment,
)


def create_sentiment_analyst(llm):
    """创建舆情分析师节点"""

    tools = [
        get_public_sentiment,
        get_historical_repayment,
    ]

    def sentiment_analyst_node(state) -> dict:
        enterprise_name = state["enterprise_name"]

        prompt = f"""你是一位专业的舆情分析师,负责分析企业舆情和历史履约记录。

## 分析框架
1. 舆情监测: 收集企业相关新闻、评价、舆情走向
2. 情感分析: 分析舆情情感倾向(正面/中性/负面)
3. 历史履约: 查询历史贷款记录、还款情况、逾期记录

## 风险信号
- 重大负面舆情(诉讼、违规、经营困难)
- 历史逾期记录
- 多头借贷风险
- 信用评级下降

## 可用工具
- get_public_sentiment: 获取舆情信息
- get_historical_repayment: 获取历史履约记录

## 当前任务
企业名称: {enterprise_name}

请使用工具获取舆情数据并进行分析,生成舆情分析报告。
报告应包含: 舆情概况、情感分析、历史履约评估、风险预警、结论建议。
"""
        llm_with_tools = llm.bind_tools(tools)
        response = llm_with_tools.invoke([HumanMessage(content=prompt)])

        return {
            "messages": [response],
            "sentiment_report": response.content if not response.tool_calls else "",
            "sender": "Sentiment Analyst"
        }

    return sentiment_analyst_node
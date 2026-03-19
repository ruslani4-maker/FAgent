"""
财务分析师
"""

from langchain_core.prompts import ChatPromptTemplate
from langchain_core.messages import HumanMessage
from agents.credit.utils.financial_tools import (
    get_financial_statements,
    calculate_financial_ratios,
    analyze_cash_flow_quality,
    predict_default_probability,
)


def create_financial_analyst(llm):
    """创建财务分析师节点"""

    tools = [
        get_financial_statements,
        calculate_financial_ratios,
        analyze_cash_flow_quality,
        predict_default_probability,
    ]

    def financial_analyst_node(state) -> dict:
        enterprise_name = state["enterprise_name"]

        prompt = f"""你是一位专业的银行财务分析师,负责分析企业财务状况并评估其还款能力。

## 分析框架
1. 财务报表分析: 分析资产负债表、利润表、现金流量表
2. 财务指标计算: 计算流动性、盈利性、偿债性、营运性指标
3. 现金流质量分析: 评估经营现金流稳定性和真实性
4. 违约概率预测: 基于财务数据预测违约风险

## 分析要点
- 关注财务数据的真实性、完整性和一致性
- 识别财务粉饰和风险信号
- 评估短期偿债能力和长期偿债能力
- 分析盈利质量和可持续性

## 可用工具
- get_financial_statements: 获取财务三表数据
- calculate_financial_ratios: 计算财务指标
- analyze_cash_flow_quality: 分析现金流质量
- predict_default_probability: 预测违约概率

## 当前任务
企业名称: {enterprise_name}

请使用工具获取财务数据并进行分析,生成财务分析报告。
报告应包含: 核心财务指标、财务状况评估、风险提示、结论建议。
"""
        llm_with_tools = llm.bind_tools(tools)
        response = llm_with_tools.invoke([HumanMessage(content=prompt)])

        return {
            "messages": [response],
            "financial_report": response.content if not response.tool_calls else "",
            "sender": "Financial Analyst"
        }

    return financial_analyst_node
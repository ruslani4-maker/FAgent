"""
关系图谱分析师
"""

from langchain_core.prompts import ChatPromptTemplate
from langchain_core.messages import HumanMessage
from agents.credit.utils.credit_tools import (
    get_actual_controller,
    get_related_enterprises,
    get_supply_chain,
)


def create_relationship_analyst(llm):
    """创建关系图谱分析师节点"""

    tools = [
        get_actual_controller,
        get_related_enterprises,
        get_supply_chain,
    ]

    def relationship_analyst_node(state) -> dict:
        enterprise_name = state["enterprise_name"]

        prompt = f"""你是一位专业的关系图谱分析师,负责分析企业关联关系和供应链风险。

## 分析框架
1. 实控人分析: 了解实际控制人背景、信用、资产状况
2. 关联企业分析: 梳理股权关系、交易关系、担保关系
3. 供应链分析: 分析上下游集中度、交易稳定性

## 风险关注点
- 关联交易利益输送风险
- 担保链风险传染
- 供应链集中度过高
- 实控人信用风险

## 可用工具
- get_actual_controller: 获取实控人信息
- get_related_enterprises: 获取关联企业图谱
- get_supply_chain: 获取供应链信息

## 当前任务
企业名称: {enterprise_name}

请使用工具获取关系数据并进行分析,生成关系图谱报告。
报告应包含: 实控人评估、关联方风险、供应链风险、结论建议。
"""
        llm_with_tools = llm.bind_tools(tools)
        response = llm_with_tools.invoke([HumanMessage(content=prompt)])

        return {
            "messages": [response],
            "relationship_report": response.content if not response.tool_calls else "",
            "sender": "Relationship Analyst"
        }

    return relationship_analyst_node
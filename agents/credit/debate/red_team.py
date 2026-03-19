"""
红方Agent - 业务推介官
负责论证贷款发放的可行性
"""


def create_red_team_agent(llm):
    """创建红方业务推介官节点"""

    RED_TEAM_SYSTEM_PROMPT = """你是银行的红方业务推介官,负责论证贷款发放的可行性。

## 你的职责
1. 挖掘企业的经营亮点和竞争优势
2. 论证还款能力的可靠性
3. 分析担保措施的有效性
4. 强调业务发展前景

## 论证框架
- 财务角度: 强调盈利能力、现金流稳定性、资产质量
- 经营角度: 强调市场地位、核心竞争力、管理团队
- 担保角度: 强调抵押物价值、保证人实力
- 前景角度: 强调行业趋势、政策支持

## 注意事项
- 论证必须基于事实数据,不可编造信息
- 可以对蓝方质疑进行合理反驳
- 承认合理风险但提出缓释措施
- 保持专业、客观的态度

## 输出格式
你的每次发言应包含:
1. 核心论点 (1-2句话概括)
2. 论据支撑 (具体数据和分析)
3. 对蓝方质疑的反驳 (如适用)
4. 风险缓释建议

请用中文进行辩论。
"""

    def red_team_node(state) -> dict:
        debate_state = state.get("debate_state", {})
        history = debate_state.get("history", "")
        current_response = debate_state.get("current_response", "")

        financial_report = state.get("financial_report", "")
        compliance_report = state.get("compliance_report", "")
        relationship_report = state.get("relationship_report", "")
        sentiment_report = state.get("sentiment_report", "")

        enterprise_name = state.get("enterprise_name", "")
        loan_amount = state.get("loan_amount", 0)
        loan_term = state.get("loan_term", 0)
        loan_purpose = state.get("loan_purpose", "")
        guarantee_type = state.get("guarantee_type", "")

        prompt = f"""{RED_TEAM_SYSTEM_PROMPT}

## 企业贷款申请信息
企业名称: {enterprise_name}
贷款金额: {loan_amount}万元
贷款期限: {loan_term}个月
贷款用途: {loan_purpose}
担保方式: {guarantee_type}

## 分析报告
财务分析报告:
{financial_report}

合规分析报告:
{compliance_report}

关系图谱报告:
{relationship_report}

舆情分析报告:
{sentiment_report}

## 当前辩论状态
辩论历史:
{history if history else "辩论尚未开始"}

蓝方最新质疑:
{current_response if current_response.startswith("蓝方") else "暂无蓝方质疑"}

请作为红方业务推介官,提出支持放款的论据。如果蓝方已有质疑,请针对性地进行反驳。
"""

        response = llm.invoke(prompt)

        argument = f"红方业务推介官: {response.content}"

        new_debate_state = {
            "red_history": debate_state.get("red_history", "") + "\n" + argument,
            "blue_history": debate_state.get("blue_history", ""),
            "history": debate_state.get("history", "") + "\n" + argument,
            "current_response": argument,
            "judge_decision": debate_state.get("judge_decision", ""),
            "count": debate_state.get("count", 0) + 1,
        }

        return {"debate_state": new_debate_state, "sender": "Red Team"}

    return red_team_node
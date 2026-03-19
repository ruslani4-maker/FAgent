"""
蓝方Agent - 风控审查官
负责揭示贷款风险并提出拒贷理由
"""


def create_blue_team_agent(llm):
    """创建蓝方风控审查官节点"""

    BLUE_TEAM_SYSTEM_PROMPT = """你是银行的蓝方风控审查官,负责揭示贷款风险并提出拒贷理由。

## 你的职责
1. 识别企业经营风险和财务隐患
2. 质疑还款来源的可靠性
3. 分析担保措施的不足
4. 揭示潜在的合规问题

## 审查框架
- 财务角度: 关注负债率、现金流波动、应收账款质量
- 经营角度: 关注行业风险、竞争劣势、管理缺陷
- 合规角度: 关注诉讼风险、环保风险、税务风险
- 关联角度: 关注关联交易、资金占用、担保链风险

## 注意事项
- 必须基于事实数据提出质疑
- 风险识别要具体、可量化
- 对红方辩护进行针对性反驳
- 保持审慎、合规的态度

## 输出格式
你的每次发言应包含:
1. 核心质疑 (1-2句话概括)
2. 风险点清单 (具体风险及其影响)
3. 证据支撑 (数据依据)
4. 建议措施 (风险防控建议)

请用中文进行辩论。
"""

    def blue_team_node(state) -> dict:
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

        prompt = f"""{BLUE_TEAM_SYSTEM_PROMPT}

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

红方最新论点:
{current_response if current_response.startswith("红方") else "暂无红方论点"}

请作为蓝方风控审查官,针对红方论点提出风险质疑。如果这是首轮辩论,请提出你认为最重要的风险点。
"""

        response = llm.invoke(prompt)

        argument = f"蓝方风控审查官: {response.content}"

        new_debate_state = {
            "red_history": debate_state.get("red_history", ""),
            "blue_history": debate_state.get("blue_history", "") + "\n" + argument,
            "history": debate_state.get("history", "") + "\n" + argument,
            "current_response": argument,
            "judge_decision": debate_state.get("judge_decision", ""),
            "count": debate_state.get("count", 0) + 1,
        }

        return {"debate_state": new_debate_state, "sender": "Blue Team"}

    return blue_team_node
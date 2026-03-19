"""
裁判Agent
负责综合评估并做出最终决策
"""

import re


def create_judge_agent(llm):
    """创建裁判Agent节点"""

    JUDGE_SYSTEM_PROMPT = """你是信贷审贷裁判,负责综合评估红蓝辩论并做出最终决策。

## 你的职责
1. 复盘红蓝辩论过程,评估证据强度
2. 量化计算违约概率(PD)和违约损失率(LGD)
3. 校验硬性红线(黑名单、严重违规等)
4. 给出准入建议及风险定价

## 决策标准

### 建议准入
- 红线校验全部通过
- PD < 2% (低风险)
- 还款来源稳定可靠
- 担保措施充足有效

### 有条件准入
- 红线校验全部通过
- PD 2-5% (中低风险)
- 需要追加担保或压缩额度
- 需要加强贷后管理

### 建议拒绝
- 触犯任何红线条款
- PD > 5% (中高风险)
- 还款来源不可靠
- 担保措施不足

## 输出格式
请按以下格式输出:

### 准入建议
[建议准入/有条件准入/建议拒绝]

### 风险评估
- 违约概率(PD): XX%
- 违约损失率(LGD): XX%
- 预期损失(EL): XX万元
- 风险等级: XX级

### 决策理由
[详细说明决策依据]

### 附加条件(如适用)
[如有条件准入,列出具体条件]

### 风险定价建议
- 建议利率: XX%
- 建议额度: XX万元

请用中文输出。
"""

    def judge_node(state) -> dict:
        debate_state = state.get("debate_state", {})
        history = debate_state.get("history", "")

        financial_report = state.get("financial_report", "")
        compliance_report = state.get("compliance_report", "")
        relationship_report = state.get("relationship_report", "")
        sentiment_report = state.get("sentiment_report", "")

        enterprise_name = state.get("enterprise_name", "")
        loan_amount = state.get("loan_amount", 0)
        loan_term = state.get("loan_term", 0)
        loan_purpose = state.get("loan_purpose", "")
        guarantee_type = state.get("guarantee_type", "")

        red_history = debate_state.get("red_history", "")
        blue_history = debate_state.get("blue_history", "")

        prompt = f"""{JUDGE_SYSTEM_PROMPT}

## 企业贷款申请信息
企业名称: {enterprise_name}
贷款金额: {loan_amount}万元
贷款期限: {loan_term}个月
贷款用途: {loan_purpose}
担保方式: {guarantee_type}

## 分析报告摘要
财务分析: {financial_report[:500]}...
合规分析: {compliance_report[:500]}...
关系图谱: {relationship_report[:500]}...
舆情分析: {sentiment_report[:500]}...

## 红蓝辩论实录
{history}

## 红方核心论点
{extract_key_points(red_history, "红方")}

## 蓝方核心质疑
{extract_key_points(blue_history, "蓝方")}

请基于以上信息,做出终审决策。必须给出明确的准入建议(approved/conditionally_approved/rejected)。
"""

        response = llm.invoke(prompt)

        # 提取决策结果
        decision = extract_decision(response.content)
        pd_estimate = extract_pd(response.content)
        lgd_estimate = extract_lgd(response.content)

        new_debate_state = {
            "red_history": debate_state.get("red_history", ""),
            "blue_history": debate_state.get("blue_history", ""),
            "history": debate_state.get("history", ""),
            "current_response": debate_state.get("current_response", ""),
            "judge_decision": response.content,
            "count": debate_state.get("count", 0),
        }

        return {
            "debate_state": new_debate_state,
            "final_decision": decision,
            "pd_estimate": pd_estimate,
            "lgd_estimate": lgd_estimate,
            "sender": "Judge"
        }

    return judge_node


def extract_key_points(history: str, side: str) -> str:
    """提取关键论点"""
    lines = history.split("\n")
    points = [line for line in lines if line.strip() and side in line]
    if points:
        return "\n".join(points[-2:])  # 返回最近2条
    return "暂无"


def extract_decision(content: str) -> str:
    """从裁判输出中提取决策"""
    if "建议准入" in content:
        return "approved"
    elif "有条件准入" in content:
        return "conditionally_approved"
    elif "建议拒绝" in content:
        return "rejected"
    return "pending"


def extract_pd(content: str) -> float:
    """从裁判输出中提取PD值"""
    match = re.search(r"违约概率.*?[:：]\s*([\d.]+)\s*%", content)
    if match:
        return float(match.group(1))
    return 0.0


def extract_lgd(content: str) -> float:
    """从裁判输出中提取LGD值"""
    match = re.search(r"违约损失率.*?[:：]\s*([\d.]+)\s*%", content)
    if match:
        return float(match.group(1))
    return 0.0
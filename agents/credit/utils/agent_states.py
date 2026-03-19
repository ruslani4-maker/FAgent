"""
信贷审贷系统状态定义
"""

from typing import Annotated, Dict, List, Optional
from typing_extensions import TypedDict
from langgraph.graph import MessagesState
import operator


class DebateState(TypedDict):
    """红蓝对抗辩论状态"""
    red_history: Annotated[str, operator.add]      # 红方历史
    blue_history: Annotated[str, operator.add]     # 蓝方历史
    history: Annotated[str, operator.add]          # 完整辩论历史
    current_response: str                           # 当前回复
    judge_decision: str                             # 裁判决策
    count: int                                      # 辩论轮次


class CreditReviewState(MessagesState):
    """信贷审贷全局状态"""

    # === 输入信息 ===
    enterprise_name: str                           # 企业名称
    enterprise_id: str                             # 企业ID (统一社会信用代码)
    loan_amount: float                             # 贷款金额(万元)
    loan_term: int                                 # 贷款期限(月)
    loan_purpose: str                              # 贷款用途
    guarantee_type: str                            # 担保方式(抵押/质押/保证/信用)

    # === 阶段一: 多维感知数据 ===
    financial_report: str                          # 财务分析报告
    compliance_report: str                         # 合规分析报告
    relationship_report: str                       # 关系图谱报告
    sentiment_report: str                          # 舆情分析报告

    # === 阶段二/三: 辩论数据 ===
    debate_state: DebateState                      # 辩论状态

    # === 阶段四: 裁决数据 ===
    pd_estimate: float                             # 违约概率(PD)
    lgd_estimate: float                            # 违约损失率(LGD)
    expected_loss: float                           # 预期损失(EL)
    risk_rating: str                               # 风险等级(AAA/AA/A/BBB/BB/B)
    red_line_check: Dict                           # 红线校验结果
    final_decision: str                            # 最终决策(approved/conditionally_approved/rejected)

    # === 阶段五: 报告 ===
    final_report: str                              # 最终报告

    # === 元数据 ===
    sender: str                                    # 消息发送者


# 辅助类型定义
class EnterpriseProfile(TypedDict):
    """企业画像"""
    name: str
    credit_code: str
    industry: str
    registered_capital: float
    established_date: str
    legal_representative: str
    business_scope: str
    registered_address: str


class LoanApplication(TypedDict):
    """贷款申请"""
    amount: float
    term: int
    purpose: str
    guarantee_type: str
    repayment_source: str


class RiskAssessment(TypedDict):
    """风险评估"""
    pd: float                    # 违约概率
    lgd: float                   # 违约损失率
    el: float                    # 预期损失
    rating: str                  # 风险等级
    recommendation: str          # 建议
    conditions: List[str]        # 附加条件(如有)
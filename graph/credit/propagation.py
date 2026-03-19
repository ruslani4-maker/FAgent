"""
信贷审贷系统状态初始化
"""

from typing import Dict, Any
from agents.credit.utils.agent_states import CreditReviewState, DebateState


class Propagator:
    """状态初始化器"""

    def create_initial_state(
        self,
        enterprise_name: str,
        loan_amount: float,
        loan_term: int,
        loan_purpose: str,
        guarantee_type: str,
        enterprise_id: str = ""
    ) -> Dict[str, Any]:
        """创建初始状态

        Args:
            enterprise_name: 企业名称
            loan_amount: 贷款金额(万元)
            loan_term: 贷款期限(月)
            loan_purpose: 贷款用途
            guarantee_type: 担保方式
            enterprise_id: 企业ID(统一社会信用代码)

        Returns:
            初始化的状态字典
        """
        return {
            # Messages
            "messages": [("human", enterprise_name)],

            # 输入信息
            "enterprise_name": enterprise_name,
            "enterprise_id": enterprise_id,
            "loan_amount": loan_amount,
            "loan_term": loan_term,
            "loan_purpose": loan_purpose,
            "guarantee_type": guarantee_type,

            # 阶段一: 分析报告
            "financial_report": "",
            "compliance_report": "",
            "relationship_report": "",
            "sentiment_report": "",

            # 阶段二/三: 辩论状态
            "debate_state": DebateState({
                "red_history": "",
                "blue_history": "",
                "history": "",
                "current_response": "",
                "judge_decision": "",
                "count": 0,
            }),

            # 阶段四: 裁决结果
            "pd_estimate": 0.0,
            "lgd_estimate": 0.0,
            "expected_loss": 0.0,
            "risk_rating": "",
            "red_line_check": {},
            "final_decision": "",

            # 阶段五: 报告
            "final_report": "",

            # 元数据
            "sender": "",
        }

    def get_graph_args(self) -> Dict[str, Any]:
        """获取图执行参数"""
        return {"recursion_limit": 100}
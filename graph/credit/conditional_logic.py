"""
信贷审贷系统条件逻辑
"""

from agents.credit.utils.agent_states import CreditReviewState


class ConditionalLogic:
    """控制工作流路由的条件逻辑"""

    def __init__(self, max_debate_rounds: int = 3):
        self.max_debate_rounds = max_debate_rounds

    def should_continue_financial(self, state: CreditReviewState):
        """判断财务分析师是否需要调用工具"""
        messages = state["messages"]
        last_message = messages[-1]
        if hasattr(last_message, "tool_calls") and last_message.tool_calls:
            return "tools_financial"
        return "Msg Clear Financial"

    def should_continue_compliance(self, state: CreditReviewState):
        """判断合规分析师是否需要调用工具"""
        messages = state["messages"]
        last_message = messages[-1]
        if hasattr(last_message, "tool_calls") and last_message.tool_calls:
            return "tools_compliance"
        return "Msg Clear Compliance"

    def should_continue_relationship(self, state: CreditReviewState):
        """判断关系分析师是否需要调用工具"""
        messages = state["messages"]
        last_message = messages[-1]
        if hasattr(last_message, "tool_calls") and last_message.tool_calls:
            return "tools_relationship"
        return "Msg Clear Relationship"

    def should_continue_sentiment(self, state: CreditReviewState):
        """判断舆情分析师是否需要调用工具"""
        messages = state["messages"]
        last_message = messages[-1]
        if hasattr(last_message, "tool_calls") and last_message.tool_calls:
            return "tools_sentiment"
        return "Msg Clear Sentiment"

    def should_continue_debate(self, state: CreditReviewState) -> str:
        """判断是否继续红蓝辩论

        Returns:
            "Blue Team": 轮到蓝方发言
            "Judge": 辩论结束,进入裁判裁决
        """
        debate_state = state.get("debate_state", {})
        count = debate_state.get("count", 0)

        # 达到最大轮次 (每轮双方各发言一次,所以总次数 = 2 * max_debate_rounds)
        if count >= 2 * self.max_debate_rounds:
            return "Judge"

        # 根据当前发言者判断下一发言者
        current_response = debate_state.get("current_response", "")
        if current_response.startswith("红方"):
            return "Blue Team"
        return "Red Team"

    def should_continue_blue_debate(self, state: CreditReviewState) -> str:
        """蓝方发言后判断下一步

        Returns:
            "Red Team": 轮到红方发言
            "Judge": 辩论结束
        """
        debate_state = state.get("debate_state", {})
        count = debate_state.get("count", 0)

        if count >= 2 * self.max_debate_rounds:
            return "Judge"
        return "Red Team"


def create_msg_delete():
    """创建消息清理节点"""
    def msg_delete_node(state):
        return {"messages": []}
    return msg_delete_node
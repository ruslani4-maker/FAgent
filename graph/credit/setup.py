"""
信贷审贷系统图构建
"""

from typing import Dict, Any
from langgraph.graph import END, StateGraph, START
from langgraph.prebuilt import ToolNode

from agents.credit.analysts import (
    create_financial_analyst,
    create_compliance_analyst,
    create_relationship_analyst,
    create_sentiment_analyst,
)
from agents.credit.debate import (
    create_red_team_agent,
    create_blue_team_agent,
    create_judge_agent,
)
from agents.credit.utils.report_generator import create_report_generator
from agents.credit.utils.agent_states import CreditReviewState
from agents.credit.utils.financial_tools import (
    get_financial_statements,
    calculate_financial_ratios,
    analyze_cash_flow_quality,
    predict_default_probability,
)
from agents.credit.utils.compliance_tools import (
    get_business_registration,
    get_judicial_records,
    check_blacklist,
    get_environmental_records,
    get_tax_compliance,
)
from agents.credit.utils.credit_tools import (
    get_actual_controller,
    get_related_enterprises,
    get_supply_chain,
    get_public_sentiment,
    get_historical_repayment,
)

from .conditional_logic import ConditionalLogic, create_msg_delete


class GraphSetup:
    """信贷审贷工作流图构建器"""

    def __init__(
        self,
        quick_thinking_llm,
        deep_thinking_llm,
        conditional_logic: ConditionalLogic,
    ):
        self.quick_thinking_llm = quick_thinking_llm
        self.deep_thinking_llm = deep_thinking_llm
        self.conditional_logic = conditional_logic

        # 创建工具节点
        self.tool_nodes = {
            "financial": ToolNode([
                get_financial_statements,
                calculate_financial_ratios,
                analyze_cash_flow_quality,
                predict_default_probability,
            ]),
            "compliance": ToolNode([
                get_business_registration,
                get_judicial_records,
                check_blacklist,
                get_environmental_records,
                get_tax_compliance,
            ]),
            "relationship": ToolNode([
                get_actual_controller,
                get_related_enterprises,
                get_supply_chain,
            ]),
            "sentiment": ToolNode([
                get_public_sentiment,
                get_historical_repayment,
            ]),
        }

    def setup_graph(
        self,
        selected_analysts: list = None
    ):
        """构建信贷审贷工作流图

        Args:
            selected_analysts: 选择的分析师列表
                可选: ["financial", "compliance", "relationship", "sentiment"]
        """
        if selected_analysts is None:
            selected_analysts = ["financial", "compliance", "relationship", "sentiment"]

        if len(selected_analysts) == 0:
            raise ValueError("至少需要选择一个分析师!")

        # 创建分析师节点
        analyst_nodes = {}
        delete_nodes = {}

        if "financial" in selected_analysts:
            analyst_nodes["financial"] = create_financial_analyst(self.quick_thinking_llm)
            delete_nodes["financial"] = create_msg_delete()

        if "compliance" in selected_analysts:
            analyst_nodes["compliance"] = create_compliance_analyst(self.quick_thinking_llm)
            delete_nodes["compliance"] = create_msg_delete()

        if "relationship" in selected_analysts:
            analyst_nodes["relationship"] = create_relationship_analyst(self.quick_thinking_llm)
            delete_nodes["relationship"] = create_msg_delete()

        if "sentiment" in selected_analysts:
            analyst_nodes["sentiment"] = create_sentiment_analyst(self.quick_thinking_llm)
            delete_nodes["sentiment"] = create_msg_delete()

        # 创建辩论节点
        red_team_node = create_red_team_agent(self.quick_thinking_llm)
        blue_team_node = create_blue_team_agent(self.quick_thinking_llm)
        judge_node = create_judge_agent(self.deep_thinking_llm)

        # 创建报告生成节点
        report_generator_node = create_report_generator(self.deep_thinking_llm)

        # 创建工作流图
        workflow = StateGraph(CreditReviewState)

        # 添加分析师节点
        analyst_names = {
            "financial": "Financial Analyst",
            "compliance": "Compliance Analyst",
            "relationship": "Relationship Analyst",
            "sentiment": "Sentiment Analyst",
        }

        for analyst_type, node in analyst_nodes.items():
            name = analyst_names[analyst_type]
            workflow.add_node(name, node)
            workflow.add_node(f"Msg Clear {analyst_type.capitalize()}", delete_nodes[analyst_type])
            workflow.add_node(f"tools_{analyst_type}", self.tool_nodes[analyst_type])

        # 添加辩论和裁判节点
        workflow.add_node("Red Team", red_team_node)
        workflow.add_node("Blue Team", blue_team_node)
        workflow.add_node("Judge", judge_node)
        workflow.add_node("Report Generator", report_generator_node)

        # 定义边
        # 从START到第一个分析师
        first_analyst = selected_analysts[0]
        workflow.add_edge(START, analyst_names[first_analyst])

        # 分析师节点条件边
        for i, analyst_type in enumerate(selected_analysts):
            name = analyst_names[analyst_type]
            tools_name = f"tools_{analyst_type}"
            clear_name = f"Msg Clear {analyst_type.capitalize()}"

            # 条件边: 是否需要调用工具
            workflow.add_conditional_edges(
                name,
                getattr(self.conditional_logic, f"should_continue_{analyst_type}"),
                [tools_name, clear_name],
            )
            workflow.add_edge(tools_name, name)

            # 连接到下一个分析师或红方
            if i < len(selected_analysts) - 1:
                next_name = analyst_names[selected_analysts[i + 1]]
                workflow.add_edge(clear_name, next_name)
            else:
                workflow.add_edge(clear_name, "Red Team")

        # 红蓝辩论条件边
        workflow.add_conditional_edges(
            "Red Team",
            self.conditional_logic.should_continue_debate,
            {
                "Blue Team": "Blue Team",
                "Judge": "Judge",
            },
        )
        workflow.add_conditional_edges(
            "Blue Team",
            self.conditional_logic.should_continue_blue_debate,
            {
                "Red Team": "Red Team",
                "Judge": "Judge",
            },
        )

        # 裁判到报告生成
        workflow.add_edge("Judge", "Report Generator")
        workflow.add_edge("Report Generator", END)

        # 编译并返回
        return workflow.compile()
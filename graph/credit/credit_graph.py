"""
信贷审贷系统主入口类
"""

import os
from pathlib import Path
import json
from datetime import datetime
from typing import Dict, Any, List, Optional

# 使用新的模块路径
from agents.credit.utils.agent_states import CreditReviewState
from graph.credit.setup import GraphSetup
from graph.credit.conditional_logic import ConditionalLogic
from graph.credit.propagation import Propagator
from config.credit_config import DEFAULT_CONFIG
from core.factory import create_llm_client


class CreditReviewGraph:
    """智能信贷审贷系统主类

    基于红蓝对抗机制,通过多维数据感知、双代理博弈辩论、裁判裁决,
    生成《企业综合风险深度分析报告》。

    工作流程:
    1. 阶段一: 多维感知与情报汇聚 - 分析师团队收集数据
    2. 阶段二: 红蓝对垒与独立建模 - 红蓝双方独立评估
    3. 阶段三: 深度博弈引擎 - 多轮对抗辩论
    4. 阶段四: 裁判裁决与系统性风控 - 量化评估和红线校验
    5. 阶段五: 人类协同与额度终审 - 生成最终报告

    Usage:
        graph = CreditReviewGraph(debug=True)
        result = graph.propagate(
            enterprise_name="示例科技有限公司",
            loan_amount=500,
            loan_term=12,
            loan_purpose="流动资金周转",
            guarantee_type="抵押"
        )
        print(result["final_report"])
    """

    def __init__(
        self,
        selected_analysts: List[str] = None,
        debug: bool = False,
        config: Dict[str, Any] = None,
        callbacks: Optional[List] = None,
    ):
        """初始化信贷审贷系统

        Args:
            selected_analysts: 选择的分析师列表
                可选: ["financial", "compliance", "relationship", "sentiment"]
                默认全部选择
            debug: 是否开启调试模式(打印中间过程)
            config: 配置字典,覆盖默认配置
            callbacks: 回调处理器列表
        """
        self.debug = debug
        self.config = config or DEFAULT_CONFIG.copy()
        self.callbacks = callbacks or []

        # 创建必要的目录
        project_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
        os.makedirs(os.path.join(project_root, "results"), exist_ok=True)

        # 初始化LLM
        llm_kwargs = self._get_provider_kwargs()
        if self.callbacks:
            llm_kwargs["callbacks"] = self.callbacks

        deep_client = create_llm_client(
            provider=self.config["llm_provider"],
            model=self.config["deep_think_llm"],
            base_url=self.config.get("backend_url"),
            **llm_kwargs,
        )
        quick_client = create_llm_client(
            provider=self.config["llm_provider"],
            model=self.config["quick_think_llm"],
            base_url=self.config.get("backend_url"),
            **llm_kwargs,
        )

        self.deep_thinking_llm = deep_client.get_llm()
        self.quick_thinking_llm = quick_client.get_llm()

        # 初始化组件
        self.conditional_logic = ConditionalLogic(
            max_debate_rounds=self.config["max_debate_rounds"],
        )

        self.graph_setup = GraphSetup(
            self.quick_thinking_llm,
            self.deep_thinking_llm,
            self.conditional_logic,
        )

        self.propagator = Propagator()

        # 状态跟踪
        self.curr_state = None
        self.enterprise_name = None
        self.log_states_dict = {}

        # 设置工作流图
        if selected_analysts is None:
            selected_analysts = ["financial", "compliance", "relationship", "sentiment"]
        self.selected_analysts = selected_analysts
        self.graph = self.graph_setup.setup_graph(selected_analysts)

    def _get_provider_kwargs(self) -> Dict[str, Any]:
        """获取提供商特定的LLM参数"""
        kwargs = {}
        provider = self.config.get("llm_provider", "").lower()

        if provider == "google":
            thinking_level = self.config.get("google_thinking_level")
            if thinking_level:
                kwargs["thinking_level"] = thinking_level

        elif provider == "openai":
            reasoning_effort = self.config.get("openai_reasoning_effort")
            if reasoning_effort:
                kwargs["reasoning_effort"] = reasoning_effort

        return kwargs

    def propagate(
        self,
        enterprise_name: str,
        loan_amount: float,
        loan_term: int,
        loan_purpose: str,
        guarantee_type: str,
        enterprise_id: str = "",
    ) -> Dict[str, Any]:
        """执行信贷审贷分析

        Args:
            enterprise_name: 企业名称
            loan_amount: 贷款金额(万元)
            loan_term: 贷款期限(月)
            loan_purpose: 贷款用途
            guarantee_type: 担保方式(抵押/质押/保证/信用)
            enterprise_id: 企业统一社会信用代码

        Returns:
            包含最终报告的字典
        """
        self.enterprise_name = enterprise_name

        # 初始化状态
        init_agent_state = self.propagator.create_initial_state(
            enterprise_name=enterprise_name,
            loan_amount=loan_amount,
            loan_term=loan_term,
            loan_purpose=loan_purpose,
            guarantee_type=guarantee_type,
            enterprise_id=enterprise_id,
        )
        args = self.propagator.get_graph_args()

        if self.debug:
            # 调试模式: 打印中间过程
            trace = []
            for chunk in self.graph.stream(init_agent_state, **args):
                if len(chunk.get("messages", [])) == 0:
                    pass
                else:
                    chunk["messages"][-1].pretty_print()
                    trace.append(chunk)

            final_state = trace[-1]
        else:
            # 标准模式
            final_state = self.graph.invoke(init_agent_state, **args)

        # 存储当前状态
        self.curr_state = final_state

        # 记录状态日志
        self._log_state(final_state)

        # 返回结果
        debate_state = final_state.get("debate_state", {})
        return {
            "enterprise_name": enterprise_name,
            "loan_amount": loan_amount,
            "loan_term": loan_term,
            "loan_purpose": loan_purpose,
            "guarantee_type": guarantee_type,
            "financial_report": final_state.get("financial_report", ""),
            "compliance_report": final_state.get("compliance_report", ""),
            "relationship_report": final_state.get("relationship_report", ""),
            "sentiment_report": final_state.get("sentiment_report", ""),
            "debate_state": {
                "red_history": debate_state.get("red_history", ""),
                "blue_history": debate_state.get("blue_history", ""),
                "history": debate_state.get("history", ""),
                "judge_decision": debate_state.get("judge_decision", ""),
                "count": debate_state.get("count", 0),
            },
            "debate_history": debate_state.get("history", ""),
            "judge_decision": debate_state.get("judge_decision", ""),
            "pd_estimate": final_state.get("pd_estimate", 0) or 0,
            "lgd_estimate": final_state.get("lgd_estimate", 0) or 0,
            "final_decision": final_state.get("final_decision", ""),
            "final_report": final_state.get("final_report", ""),
        }

    def _log_state(self, final_state: Dict[str, Any]):
        """记录最终状态到JSON文件"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

        self.log_states_dict[timestamp] = {
            "enterprise_name": final_state.get("enterprise_name", ""),
            "loan_amount": final_state.get("loan_amount", 0),
            "loan_term": final_state.get("loan_term", 0),
            "loan_purpose": final_state.get("loan_purpose", ""),
            "guarantee_type": final_state.get("guarantee_type", ""),
            "financial_report": final_state.get("financial_report", ""),
            "compliance_report": final_state.get("compliance_report", ""),
            "relationship_report": final_state.get("relationship_report", ""),
            "sentiment_report": final_state.get("sentiment_report", ""),
            "debate_state": {
                "red_history": final_state.get("debate_state", {}).get("red_history", ""),
                "blue_history": final_state.get("debate_state", {}).get("blue_history", ""),
                "history": final_state.get("debate_state", {}).get("history", ""),
                "judge_decision": final_state.get("debate_state", {}).get("judge_decision", ""),
            },
            "pd_estimate": final_state.get("pd_estimate", 0),
            "lgd_estimate": final_state.get("lgd_estimate", 0),
            "final_decision": final_state.get("final_decision", ""),
            "final_report": final_state.get("final_report", ""),
        }

        # 保存到文件
        project_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
        safe_name = "".join(c if c.isalnum() else "_" for c in self.enterprise_name)
        directory = Path(f"{project_root}/results/{safe_name}/")
        directory.mkdir(parents=True, exist_ok=True)

        with open(
            f"{directory}/credit_review_{timestamp}.json",
            "w",
            encoding="utf-8",
        ) as f:
            json.dump(self.log_states_dict, f, indent=4, ensure_ascii=False)

    def get_decision_summary(self) -> str:
        """获取决策摘要"""
        if not self.curr_state:
            return "尚未执行分析"

        decision = self.curr_state.get("final_decision", "")
        pd = self.curr_state.get("pd_estimate", 0)
        lgd = self.curr_state.get("lgd_estimate", 0)

        decision_map = {
            "approved": "建议准入",
            "conditionally_approved": "有条件准入",
            "rejected": "建议拒绝",
        }

        return f"""
企业: {self.enterprise_name}
决策: {decision_map.get(decision, decision)}
违约概率(PD): {pd}%
违约损失率(LGD): {lgd}%
"""
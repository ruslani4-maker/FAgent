"""
合规分析师
"""

from langchain_core.prompts import ChatPromptTemplate
from langchain_core.messages import HumanMessage
from agents.credit.utils.compliance_tools import (
    get_business_registration,
    get_judicial_records,
    check_blacklist,
    get_environmental_records,
    get_tax_compliance,
)


def create_compliance_analyst(llm):
    """创建合规分析师节点"""

    tools = [
        get_business_registration,
        get_judicial_records,
        check_blacklist,
        get_environmental_records,
        get_tax_compliance,
    ]

    def compliance_analyst_node(state) -> dict:
        enterprise_name = state["enterprise_name"]

        prompt = f"""你是一位专业的银行合规分析师,负责检查企业的合规风险。

## 分析框架
1. 工商信息核验: 核实企业注册信息、经营状态、股东结构
2. 司法风险检查: 查询诉讼记录、执行记录、失信记录
3. 黑名单校验: 检查各类黑名单(法院、税务、环保等)
4. 环保合规: 检查环评、排污许可、环保处罚
5. 税务合规: 检查纳税评级、欠税记录

## 风险红线
以下情况触犯红线,应直接建议拒绝:
- 被列入法院失信被执行人名单
- 严重税务违法案件
- 重大环保违规事件
- 经营状态异常(注销、吊销、停业)

## 可用工具
- get_business_registration: 获取工商登记信息
- get_judicial_records: 获取司法诉讼记录
- check_blacklist: 校验黑名单
- get_environmental_records: 获取环保合规记录
- get_tax_compliance: 获取税务合规信息

## 当前任务
企业名称: {enterprise_name}

请使用工具获取合规数据并进行分析,生成合规分析报告。
报告应包含: 合规状况评估、风险点清单、红线校验结果、结论建议。
"""
        llm_with_tools = llm.bind_tools(tools)
        response = llm_with_tools.invoke([HumanMessage(content=prompt)])

        return {
            "messages": [response],
            "compliance_report": response.content if not response.tool_calls else "",
            "sender": "Compliance Analyst"
        }

    return compliance_analyst_node
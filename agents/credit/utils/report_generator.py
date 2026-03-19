"""
报告生成器
"""

def create_report_generator(llm):
    def report_generator_node(state) -> dict:
        """生成最终信贷审贷报告"""

        enterprise_name = state["enterprise_name"]
        loan_amount = state["loan_amount"]
        loan_term = state["loan_term"]
        loan_purpose = state["loan_purpose"]
        guarantee_type = state["guarantee_type"]

        financial_report = state.get("financial_report", "")
        compliance_report = state.get("compliance_report", "")
        relationship_report = state.get("relationship_report", "")
        sentiment_report = state.get("sentiment_report", "")

        debate_state = state.get("debate_state", {})
        debate_history = debate_state.get("history", "")
        judge_decision = debate_state.get("judge_decision", "")

        final_decision = state.get("final_decision", "待定")
        pd_estimate = state.get("pd_estimate", 0)
        lgd_estimate = state.get("lgd_estimate", 0)

        prompt = f"""你是银行的资深信贷分析师,请根据以下信息生成一份完整的《企业综合风险深度分析报告》。

## 企业基本信息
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

## 红蓝对抗辩论摘要
{debate_history}

## 裁判终审意见
{judge_decision}

## 风险评估结果
违约概率(PD): {pd_estimate}%
违约损失率(LGD): {lgd_estimate}%
最终决策: {final_decision}

请生成一份专业的Markdown格式报告,包含:
1. 企业概况与全息档案摘要
2. 红蓝对抗实录精华(提炼核心争议点和共识)
3. 裁判终审意见
4. 经理决策指引(列出需要人工重点核实的关键问题)
5. 闭环反馈说明
"""

        response = llm.invoke(prompt)

        return {"final_report": response.content}

    return report_generator_node


def format_final_report(
    enterprise_name: str,
    loan_application: dict,
    reports: dict,
    debate_summary: str,
    judge_decision: str,
    risk_assessment: dict,
    final_decision: str
) -> str:
    """格式化最终报告"""

    decision_map = {
        "approved": "建议准入",
        "conditionally_approved": "有条件准入",
        "rejected": "建议拒绝"
    }

    report = f"""# 企业综合风险深度分析报告

---

## 一、企业概况与全息档案摘要

### 1.1 企业基本信息
| 项目 | 内容 |
|------|------|
| 企业名称 | {enterprise_name} |
| 统一社会信用代码 | {reports.get('credit_code', '-')} |
| 行业类别 | {reports.get('industry', '-')} |
| 注册资本 | {reports.get('registered_capital', '-')}万元 |
| 成立日期 | {reports.get('established_date', '-')} |
| 法定代表人 | {reports.get('legal_representative', '-')} |

### 1.2 贷款申请信息
| 项目 | 内容 |
|------|------|
| 申请金额 | {loan_application.get('amount', '-')}万元 |
| 申请期限 | {loan_application.get('term', '-')}个月 |
| 贷款用途 | {loan_application.get('purpose', '-')} |
| 担保方式 | {loan_application.get('guarantee_type', '-')} |

### 1.3 核心财务指标
{reports.get('financial_summary', '暂无数据')}

---

## 二、红蓝对抗实录精华

### 2.1 红方核心论点(业务推介官)
{extract_red_arguments(debate_summary)}

### 2.2 蓝方核心质疑(风控审查官)
{extract_blue_arguments(debate_summary)}

### 2.3 关键争议点
{extract_key_controversies(debate_summary)}

---

## 三、裁判终审意见

### 3.1 准入建议
**{decision_map.get(final_decision, final_decision)}**

### 3.2 风险评估
| 指标 | 数值 | 评价 |
|------|------|------|
| 违约概率(PD) | {risk_assessment.get('pd', '-')}% | {get_pd_evaluation(risk_assessment.get('pd', 0))} |
| 违约损失率(LGD) | {risk_assessment.get('lgd', '-')}% | {get_lgd_evaluation(risk_assessment.get('lgd', 0))} |
| 预期损失(EL) | {risk_assessment.get('el', '-')}万元 | - |
| 风险等级 | {risk_assessment.get('rating', '-')} | - |

### 3.3 裁判详细意见
{judge_decision}

---

## 四、经理决策指引

请重点核实以下关键问题:

- [ ] 核实财务报表真实性,关注收入确认政策
- [ ] 现场尽调企业实际经营状况
- [ ] 核查抵押物权属及评估价值合理性
- [ ] 了解实控人个人信用及资产状况
- [ ] 关注主要客户和供应商的稳定性
- [ ] 核实关联交易的公允性

---

## 五、闭环反馈说明

若本次贷款审批通过并成功放款:
1. 还款表现数据将反馈至风险评估模型,优化PD预测准确性
2. 若发生逾期或违约,案例将录入知识库用于同类风险识别
3. 企业画像将定期更新,持续监控经营状况变化

---

**报告生成时间**: {reports.get('report_time', '-')}
**报告编号**: {reports.get('report_id', '-')}
"""
    return report


def extract_red_arguments(debate_history: str) -> str:
    """提取红方核心论点"""
    lines = debate_history.split('\n')
    red_lines = [line.replace("红方业务推介官: ", "") for line in lines if line.startswith("红方")]
    if red_lines:
        return "\n".join([f"- {line}" for line in red_lines[:3]])
    return "暂无红方论点"


def extract_blue_arguments(debate_history: str) -> str:
    """提取蓝方核心质疑"""
    lines = debate_history.split('\n')
    blue_lines = [line.replace("蓝方风控审查官: ", "") for line in lines if line.startswith("蓝方")]
    if blue_lines:
        return "\n".join([f"- {line}" for line in blue_lines[:3]])
    return "暂无蓝方质疑"


def extract_key_controversies(debate_history: str) -> str:
    """提取关键争议点"""
    return """
1. 现金流稳定性与还款能力匹配度
2. 应收账款回收风险
3. 行业竞争格局对企业未来发展的影响
"""


def get_pd_evaluation(pd: float) -> str:
    if pd < 2:
        return "低风险"
    elif pd < 5:
        return "中低风险"
    elif pd < 10:
        return "中高风险"
    else:
        return "高风险"


def get_lgd_evaluation(lgd: float) -> str:
    if lgd < 25:
        return "损失较小"
    elif lgd < 40:
        return "损失中等"
    else:
        return "损失较大"
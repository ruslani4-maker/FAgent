"""
测试信贷分析流程
"""
import os
import sys

# 设置 API Key
os.environ["DEEPSEEK_API_KEY"] = "sk-cb8da52067dc4786aae229bd05b70de5"

# 添加项目根目录到路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from graph.credit.credit_graph import CreditReviewGraph
from config.credit_config import DEFAULT_CONFIG

print("=" * 60)
print("  测试信贷审贷分析")
print("=" * 60)

# 使用更简单的配置
config = DEFAULT_CONFIG.copy()
config["max_debate_rounds"] = 1  # 只进行1轮辩论

print(f"\n配置信息:")
print(f"  LLM Provider: {config['llm_provider']}")
print(f"  Quick LLM: {config['quick_think_llm']}")
print(f"  Deep LLM: {config['deep_think_llm']}")
print(f"  Max Debate Rounds: {config['max_debate_rounds']}")

print("\n开始分析...")

try:
    graph = CreditReviewGraph(debug=True, config=config)
    result = graph.propagate(
        enterprise_name="测试科技有限公司",
        loan_amount=100,
        loan_term=12,
        loan_purpose="流动资金周转",
        guarantee_type="抵押"
    )

    print("\n" + "=" * 60)
    print("  分析结果")
    print("=" * 60)
    print(f"企业名称: {result['enterprise_name']}")
    print(f"最终决策: {result['final_decision']}")
    print(f"PD估计: {result['pd_estimate']}%")
    print(f"LGD估计: {result['lgd_estimate']}%")

    if result.get('final_report'):
        print(f"\n报告长度: {len(result['final_report'])} 字符")

    print("\n测试成功!")

except Exception as e:
    import traceback
    print(f"\n错误: {e}")
    print(traceback.format_exc())
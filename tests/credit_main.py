"""
智能信贷审贷系统主入口

Usage:
    python credit_main.py

或:
    from graph.credit.credit_graph import CreditReviewGraph
    from config.credit_config import DEFAULT_CONFIG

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

import os
import sys

# 添加项目根目录到路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from graph.credit.credit_graph import CreditReviewGraph
from config.credit_config import DEFAULT_CONFIG


def main():
    """主函数 - 交互式信贷审贷分析"""

    print("=" * 60)
    print("       智能信贷审贷系统 (AI Credit Decision System)")
    print("       基于红蓝对抗机制的多Agent风险分析框架")
    print("=" * 60)
    print()

    # 收集用户输入
    print("请输入企业贷款申请信息:")
    print("-" * 40)

    enterprise_name = input("企业名称: ").strip()
    if not enterprise_name:
        enterprise_name = "示例科技有限公司"
        print(f"使用默认企业名称: {enterprise_name}")

    loan_amount_input = input("贷款金额(万元,默认500): ").strip()
    loan_amount = float(loan_amount_input) if loan_amount_input else 500

    loan_term_input = input("贷款期限(月,默认12): ").strip()
    loan_term = int(loan_term_input) if loan_term_input else 12

    loan_purpose = input("贷款用途(默认:流动资金周转): ").strip()
    if not loan_purpose:
        loan_purpose = "流动资金周转"

    guarantee_type = input("担保方式(抵押/质押/保证/信用,默认:抵押): ").strip()
    if not guarantee_type:
        guarantee_type = "抵押"

    enterprise_id = input("统一社会信用代码(可选): ").strip()

    print()
    print("=" * 60)
    print("开始执行信贷审贷分析...")
    print("=" * 60)
    print()

    # 创建配置 - 使用 DeepSeek
    config = DEFAULT_CONFIG.copy()
    config["max_debate_rounds"] = 3  # 红蓝辩论轮次

    # 检查 DeepSeek API Key
    if not os.environ.get("DEEPSEEK_API_KEY"):
        print("警告: 未设置 DEEPSEEK_API_KEY 环境变量")
        print("请设置环境变量后重试:")
        print("  Windows PowerShell: $env:DEEPSEEK_API_KEY='your_api_key'")
        print("  Linux/Mac: export DEEPSEEK_API_KEY='your_api_key'")
        print()
        print("你可以在 https://platform.deepseek.com/ 获取 API Key")
        return

    # 创建审贷图实例
    graph = CreditReviewGraph(
        debug=True,  # 打印中间过程
        config=config,
    )

    try:
        # 执行分析
        result = graph.propagate(
            enterprise_name=enterprise_name,
            loan_amount=loan_amount,
            loan_term=loan_term,
            loan_purpose=loan_purpose,
            guarantee_type=guarantee_type,
            enterprise_id=enterprise_id,
        )

        # 输出结果
        print()
        print("=" * 60)
        print("                    分析完成")
        print("=" * 60)
        print()

        print(graph.get_decision_summary())
        print()

        print("-" * 40)
        print("最终报告:")
        print("-" * 40)
        print(result["final_report"])

    except Exception as e:
        print(f"分析过程中出现错误: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
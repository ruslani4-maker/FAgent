"""
模拟数据提供者
用于测试和演示
"""

from typing import Optional


class MockDataProvider:
    """模拟数据提供者

    提供模拟的企业数据用于测试和演示。
    实际应用中应替换为真实API或数据库查询。
    """

    def __init__(self):
        self._data_cache = {}

    def get_enterprise_info(self, enterprise_name: str) -> str:
        """获取企业基本信息"""
        return f"""企业名称: {enterprise_name}
统一社会信用代码: 91110100MA00XXXXX
企业类型: 有限责任公司
成立日期: 2015-06-15
注册资本: 5,000万元人民币
法定代表人: 张三
经营状态: 存续(在营)"""

    def get_financial_summary(self, enterprise_name: str) -> str:
        """获取财务摘要"""
        return f"""[模拟数据] {enterprise_name} 财务摘要:

最近三年营业收入:
- 2024年: 12,000万元
- 2023年: 10,500万元
- 2022年: 9,000万元

最近三年净利润:
- 2024年: 1,500万元
- 2023年: 1,350万元
- 2022年: 1,125万元

核心财务指标:
- 资产负债率: 43.8%
- 流动比率: 2.0
- 毛利率: 25.0%
- 净利率: 12.5%
- ROE: 33.3%"""

    def get_compliance_status(self, enterprise_name: str) -> str:
        """获取合规状态"""
        return f"""[模拟数据] {enterprise_name} 合规状态:

工商状态: 正常
司法诉讼: 3件(作为原告2件,作为被告1件)
失信记录: 无
税务评级: B级
环保合规: 良好"""

    def get_relationship_summary(self, enterprise_name: str) -> str:
        """获取关系摘要"""
        return f"""[模拟数据] {enterprise_name} 关系摘要:

实控人: 张三 (持股60%)
关联企业: 3家
主要供应商: 5家(前5大占比59%)
主要客户: 5家(前5大占比59%)"""
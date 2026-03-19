"""
数据转换脚本：将Excel数据转换为知识图谱JSON格式
优化版本2 - 确保各类节点均衡分布
"""

import pandas as pd
import json
import os
from collections import defaultdict

def load_excel_files():
    """加载Excel文件"""
    data_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'data')

    # 读取供应商数据
    supplier_file = os.path.join(data_dir, '上市公司供应商名称及采购额.xlsx')
    df_supplier = pd.read_excel(supplier_file)

    # 读取客户数据
    customer_file1 = os.path.join(data_dir, '上市公司客户名称及收入_1.xlsx')
    customer_file2 = os.path.join(data_dir, '上市公司客户名称及收入_2.xlsx')
    df_customer1 = pd.read_excel(customer_file1)
    df_customer2 = pd.read_excel(customer_file2)
    df_customer = pd.concat([df_customer1, df_customer2], ignore_index=True)

    return df_supplier, df_customer

def clean_data(df):
    """清理数据，移除标题行和无效数据"""
    df = df.iloc[1:].copy()
    df = df.dropna(subset=['Scode', 'Coname'])
    return df

def build_knowledge_graph(df_supplier, df_customer, max_nodes=500):
    """构建知识图谱数据"""

    # 存储各类节点
    listed_companies = {}  # 上市公司
    suppliers = {}  # 供应商
    customers = {}  # 客户
    links = []  # 关系

    # 用于判断是否为上市公司
    listed_codes = set()

    # 第一遍：收集所有上市公司代码
    print("收集上市公司信息...")
    for _, row in df_supplier.iterrows():
        code = str(row['Scode']).strip()
        if code and len(code) == 6:
            listed_codes.add(code)
        lst_code = str(row['LstScode']).strip() if pd.notna(row['LstScode']) else None
        if lst_code and len(lst_code) == 6:
            listed_codes.add(lst_code)

    for _, row in df_customer.sample(n=min(30000, len(df_customer)), random_state=42).iterrows():
        code = str(row['Scode']).strip()
        if code and len(code) == 6:
            listed_codes.add(code)
        lst_code = str(row['LstScode']).strip() if pd.notna(row['LstScode']) else None
        if lst_code and len(lst_code) == 6:
            listed_codes.add(lst_code)

    print(f"找到 {len(listed_codes)} 个上市公司代码")

    # 处理供应商数据
    print("处理供应商数据...")
    for _, row in df_supplier.iterrows():
        try:
            company_name = str(row['Coname']).strip()
            company_code = str(row['Scode']).strip()
            supplier_name = str(row['Suplnm']).strip() if pd.notna(row['Suplnm']) else None
            supplier_code = str(row['LstScode']).strip() if pd.notna(row['LstScode']) else None
            amount = row['Suplpa'] if pd.notna(row['Suplpa']) else None
            ratio = row['Suplpart'] if pd.notna(row['Suplpart']) else None

            if not company_name or company_name == 'nan':
                continue
            if not supplier_name or supplier_name == 'nan':
                continue

            # 添加上市公司
            if company_name not in listed_companies:
                listed_companies[company_name] = {
                    'id': company_name,
                    'name': company_name,
                    'code': company_code,
                    'type': '上市公司',
                    'category': 0
                }

            # 判断供应商类型
            is_listed = (supplier_code and supplier_code != 'nan' and len(supplier_code) == 6 and supplier_code in listed_codes)

            if is_listed:
                # 供应商也是上市公司
                if supplier_name not in listed_companies:
                    listed_companies[supplier_name] = {
                        'id': supplier_name,
                        'name': supplier_name,
                        'code': supplier_code,
                        'type': '上市公司',
                        'category': 0
                    }
            else:
                # 普通供应商
                if supplier_name not in suppliers:
                    suppliers[supplier_name] = {
                        'id': supplier_name,
                        'name': supplier_name,
                        'code': '',
                        'type': '供应商',
                        'category': 1
                    }

            # 添加关系
            links.append({
                'source': company_name,
                'target': supplier_name,
                'type': '采购',
                'amount': float(amount) if pd.notna(amount) and str(amount) != 'nan' else None,
                'ratio': float(ratio) if pd.notna(ratio) and str(ratio) != 'nan' else None
            })

        except Exception as e:
            continue

    # 处理客户数据（采样）
    print("处理客户数据...")
    sample_size = min(50000, len(df_customer))
    for _, row in df_customer.sample(n=sample_size, random_state=42).iterrows():
        try:
            company_name = str(row['Coname']).strip()
            company_code = str(row['Scode']).strip()
            customer_name = str(row['Custnm']).strip() if pd.notna(row['Custnm']) else None
            customer_code = str(row['LstScode']).strip() if pd.notna(row['LstScode']) else None
            amount = row['Custinc'] if pd.notna(row['Custinc']) else None
            ratio = row['Custincrt'] if pd.notna(row['Custincrt']) else None

            if not company_name or company_name == 'nan':
                continue
            if not customer_name or customer_name == 'nan':
                continue

            # 添加上市公司
            if company_name not in listed_companies:
                listed_companies[company_name] = {
                    'id': company_name,
                    'name': company_name,
                    'code': company_code,
                    'type': '上市公司',
                    'category': 0
                }

            # 判断客户类型
            is_listed = (customer_code and customer_code != 'nan' and len(customer_code) == 6 and customer_code in listed_codes)

            if is_listed:
                if customer_name not in listed_companies:
                    listed_companies[customer_name] = {
                        'id': customer_name,
                        'name': customer_name,
                        'code': customer_code,
                        'type': '上市公司',
                        'category': 0
                    }
            else:
                if customer_name not in customers:
                    customers[customer_name] = {
                        'id': customer_name,
                        'name': customer_name,
                        'code': '',
                        'type': '客户',
                        'category': 2
                    }

            # 添加关系
            links.append({
                'source': company_name,
                'target': customer_name,
                'type': '销售',
                'amount': float(amount) if pd.notna(amount) and str(amount) != 'nan' else None,
                'ratio': float(ratio) if pd.notna(ratio) and str(ratio) != 'nan' else None
            })

        except Exception as e:
            continue

    print(f"上市公司: {len(listed_companies)}")
    print(f"供应商: {len(suppliers)}")
    print(f"客户: {len(customers)}")
    print(f"关系数: {len(links)}")

    # 筛选节点：各类节点按比例保留
    max_listed = max_nodes // 2  # 250
    max_suppliers = max_nodes // 4  # 125
    max_customers = max_nodes // 4  # 125

    # 统计每个节点的连接数
    node_links = defaultdict(int)
    for link in links:
        node_links[link['source']] += 1
        node_links[link['target']] += 1

    # 按连接数排序各类节点
    sorted_listed = sorted(listed_companies.items(), key=lambda x: node_links[x[0]], reverse=True)[:max_listed]
    sorted_suppliers = sorted(suppliers.items(), key=lambda x: node_links[x[0]], reverse=True)[:max_suppliers]
    sorted_customers = sorted(customers.items(), key=lambda x: node_links[x[0]], reverse=True)[:max_customers]

    # 合并节点
    all_nodes = {}
    for name, node in sorted_listed:
        all_nodes[name] = node
    for name, node in sorted_suppliers:
        all_nodes[name] = node
    for name, node in sorted_customers:
        all_nodes[name] = node

    # 筛选关系
    filtered_links = [l for l in links if l['source'] in all_nodes and l['target'] in all_nodes]

    # 如果链接太少，添加更多节点
    if len(filtered_links) < 100:
        # 添加更多供应商
        for name, node in sorted(suppliers.items(), key=lambda x: node_links[x[0]], reverse=True)[:500]:
            if name not in all_nodes:
                all_nodes[name] = node
        # 添加更多客户
        for name, node in sorted(customers.items(), key=lambda x: node_links[x[0]], reverse=True)[:500]:
            if name not in all_nodes:
                all_nodes[name] = node
        # 重新筛选关系
        filtered_links = [l for l in links if l['source'] in all_nodes and l['target'] in all_nodes]

    nodes_list = list(all_nodes.values())

    stats = {
        'totalNodes': len(nodes_list),
        'totalLinks': len(filtered_links),
        'listedCompanies': len([n for n in nodes_list if n['category'] == 0]),
        'suppliers': len([n for n in nodes_list if n['category'] == 1]),
        'customers': len([n for n in nodes_list if n['category'] == 2])
    }

    print(f"\n最终节点数: {stats['totalNodes']}")
    print(f"最终关系数: {stats['totalLinks']}")
    print(f"上市公司: {stats['listedCompanies']}")
    print(f"供应商: {stats['suppliers']}")
    print(f"客户: {stats['customers']}")

    return {
        'nodes': nodes_list,
        'links': filtered_links,
        'categories': [
            {'name': '上市公司'},
            {'name': '供应商'},
            {'name': '客户'}
        ],
        'stats': stats
    }

def main():
    """主函数"""
    print("=" * 50)
    print("构建企业关系知识图谱")
    print("=" * 50)

    df_supplier, df_customer = load_excel_files()
    df_supplier = clean_data(df_supplier)
    df_customer = clean_data(df_customer)

    print(f"供应商数据: {len(df_supplier)} 条")
    print(f"客户数据: {len(df_customer)} 条\n")

    graph_data = build_knowledge_graph(df_supplier, df_customer, max_nodes=600)

    output_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'data')
    output_file = os.path.join(output_dir, 'knowledge_graph.json')

    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(graph_data, f, ensure_ascii=False, indent=2)

    print(f"\n已保存到: {output_file}")

if __name__ == '__main__':
    main()
import pandas as pd
import os

files = [
    r"c:\Users\27851\Desktop\科研\HQagent\TradingAgents-main\data\上市公司供应商名称及采购额.xlsx",
    r"c:\Users\27851\Desktop\科研\HQagent\TradingAgents-main\data\上市公司客户名称及收入_1.xlsx",
    r"c:\Users\27851\Desktop\科研\HQagent\TradingAgents-main\data\上市公司客户名称及收入_2.xlsx"
]

for f in files:
    print(f"--- {os.path.basename(f)} ---")
    try:
        df = pd.read_excel(f)
        print(df.columns.tolist())
        print(df.head(2))
    except Exception as e:
        print(f"Error reading {f}: {e}")
    print("\n")

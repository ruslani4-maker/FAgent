"""清理 app.py 中残留的 generate_local_response 函数内容（355~393行）"""

with open(r'c:\Users\27851\Desktop\科研\HQagent\TradingAgents-main\web\app.py', 'r', encoding='utf-8') as f:
    lines = f.readlines()

# 找到残留内容的起止行（从 "在信贷风险管理中" 到下一个 @app.route 前的空行）
start = None
end = None
for i, line in enumerate(lines):
    stripped = line.strip()
    # 第354行之后开始找残留
    if i >= 353 and start is None:
        if stripped and not stripped.startswith('#') and not stripped.startswith('@') and not stripped.startswith('def ') and not stripped.startswith('if __name__'):
            # 这一行不像正常Python代码，是残留内容的开始
            start = i
    if start is not None and stripped.startswith('@app.route'):
        end = i
        break

print(f"残留内容位置: 行{start+1 if start else '?'} 到 行{end if end else '?'}")

if start is not None and end is not None:
    # 删除残留行（包括其之前的空行）
    # 往前找多余空行
    while start > 0 and lines[start-1].strip() == '':
        start -= 1
    del lines[start:end]
    print(f"已删除残留行，文件现在共 {len(lines)} 行")

with open(r'c:\Users\27851\Desktop\科研\HQagent\TradingAgents-main\web\app.py', 'w', encoding='utf-8') as f:
    f.writelines(lines)
print("文件已保存")

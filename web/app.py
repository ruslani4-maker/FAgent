"""
智能金融分析平台 - Flask Web应用
整合信贷审贷系统和股票交易分析系统
"""

import os
import sys
import json
import traceback
import threading
import queue
import requests
from datetime import datetime, date
from flask import Flask, render_template, request, jsonify, Response
from flask_cors import CORS
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()

# 设置 DeepSeek API Key (如果环境变量未设置)
DEEPSEEK_API_KEY = os.environ.get("DEEPSEEK_API_KEY", "sk-2c11a6f71fb64bdaa3f6c7b941e0cee9")
DEEPSEEK_API_URL = "https://api.deepseek.com/v1/chat/completions"

# 添加项目路径
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, project_root)

# 导入信贷分析模块
from graph.credit.credit_graph import CreditReviewGraph
from config.credit_config import DEFAULT_CONFIG as CREDIT_DEFAULT_CONFIG

# 导入股票分析模块
from graph.trading.trading_graph import TradingAgentsGraph
from config.trading_config import DEFAULT_CONFIG as TRADING_DEFAULT_CONFIG

app = Flask(__name__,
            template_folder='templates',
            static_folder='static')
CORS(app)

app.config['SECRET_KEY'] = os.urandom(24)

# ========================================
# 信贷分析相关
# ========================================

# 存储分析历史
analysis_history = [
    {
        'id': '2024031501',
        'enterprise_name': '深圳市腾讯计算机系统有限公司',
        'loan_amount': 5000,
        'loan_term': 36,
        'loan_purpose': '流动资金周转',
        'guarantee_type': '信用',
        'final_decision': 'approved',
        'pd_estimate': 0.85,
        'lgd_estimate': 25.5,
        'timestamp': '2024-03-15 14:30:22',
        'full_data': {
            'enterprise_name': '深圳市腾讯计算机系统有限公司',
            'loan_amount': 5000,
            'loan_term': 36,
            'loan_purpose': '流动资金周转',
            'guarantee_type': '信用',
            'final_decision': 'approved',
            'pd_estimate': 0.85,
            'lgd_estimate': 25.5,
            'financial_report': '企业财务状况良好，近三年营业收入稳步增长，年均增长率达15%。资产负债率保持在45%左右的健康水平，现金流充裕。盈利能力强，毛利率维持在50%以上。',
            'compliance_report': '企业合规经营，无重大违法违规记录。工商登记信息完整，税务缴纳正常，未被列入经营异常名录。无司法诉讼风险提示。',
            'debate_history': '红方：该企业作为互联网龙头企业，具有强大的市场竞争力和稳定的现金流，信用风险较低。\n\n蓝方：需关注互联网行业监管政策变化风险，以及用户增长放缓对业务的影响。\n\n裁判：综合评估，企业信用状况优良，建议准入。',
            'judge_decision': '综合评估结论：该企业财务稳健、合规经营、行业地位突出。违约概率(PD)为0.85%，属于低风险水平。建议准入，额度可按申请金额批准。',
            'final_report': '【企业综合风险深度分析报告】\n\n企业名称：深圳市腾讯计算机系统有限公司\n申请金额：5000万元\n申请期限：36个月\n\n一、企业概况\n该企业是国内领先的互联网服务提供商，主营社交、游戏、金融科技等业务。\n\n二、风险评估\n违约概率(PD)：0.85% - 低风险\n违约损失率(LGD)：25.5%\n\n三、审贷建议\n建议准入。'
        }
    },
    {
        'id': '2024031402',
        'enterprise_name': '杭州阿里巴巴网络科技有限公司',
        'loan_amount': 8000,
        'loan_term': 24,
        'loan_purpose': '项目融资',
        'guarantee_type': '抵押',
        'final_decision': 'conditionally_approved',
        'pd_estimate': 2.35,
        'lgd_estimate': 35.2,
        'timestamp': '2024-03-14 10:15:08',
        'full_data': {
            'enterprise_name': '杭州阿里巴巴网络科技有限公司',
            'loan_amount': 8000,
            'loan_term': 24,
            'loan_purpose': '项目融资',
            'guarantee_type': '抵押',
            'final_decision': 'conditionally_approved',
            'pd_estimate': 2.35,
            'lgd_estimate': 35.2,
            'financial_report': '企业规模庞大，营收规模居行业前列。但近期受行业监管政策影响，部分业务增长放缓。资产负债率约55%，处于合理区间。需关注现金流波动情况。',
            'compliance_report': '企业曾因反垄断调查被处罚，已完成整改。目前合规状况良好，需持续关注后续监管动态。无其他重大合规风险。',
            'debate_history': '红方：企业市场地位稳固，抵押物价值充足，具备较强的还款能力。\n\n蓝方：行业监管政策存在不确定性，反垄断风险持续，建议谨慎审批。\n\n裁判：风险可控但有需关注事项，建议有条件准入。',
            'judge_decision': '该企业存在一定的行业政策风险，建议有条件准入：1.压缩额度至6000万元；2.追加集团担保；3.设置贷后监测指标。',
            'final_report': '【企业综合风险深度分析报告】\n\n企业名称：杭州阿里巴巴网络科技有限公司\n申请金额：8000万元\n建议额度：6000万元\n\n一、风险提示\n行业监管政策变化风险，历史合规问题。\n\n二、准入条件\n1.额度压缩25%\n2.追加担保措施\n3.加强贷后管理\n\n三、最终建议\n有条件准入。'
        }
    }
]

# 缓存知识图谱数据
graph_data_cache = None

# ========================================
# 股票分析相关
# ========================================

# 全局状态 for 股票分析任务
task_queue = queue.Queue()
task_results = {}
task_status = {}


def run_stock_analysis_task(task_id, ticker, trade_date, config):
    """Run trading analysis in background thread"""
    try:
        task_status[task_id] = {
            'status': 'running',
            'progress': 0,
            'stage': 'Initializing...',
            'messages': [],
            'reports': {}
        }

        # Custom callback to capture progress
        class ProgressCallback:
            def __init__(self, task_id):
                self.task_id = task_id

            def log(self, stage, message):
                task_status[self.task_id]['stage'] = stage
                task_status[self.task_id]['messages'].append({
                    'time': datetime.now().strftime('%H:%M:%S'),
                    'stage': stage,
                    'message': message
                })

        progress = ProgressCallback(task_id)
        progress.log('Initialization', f'Starting analysis for {ticker} on {trade_date}')

        # Initialize trading agents
        task_status[task_id]['progress'] = 10
        progress.log('Setup', 'Initializing trading agents...')

        ta = TradingAgentsGraph(debug=True, config=config)

        task_status[task_id]['progress'] = 20
        progress.log('Analysis', 'Running multi-agent analysis...')

        # Run propagation
        final_state, decision = ta.propagate(ticker, trade_date)

        task_status[task_id]['progress'] = 90
        progress.log('Processing', 'Processing results...')

        # Store results
        result = {
            'ticker': ticker,
            'trade_date': trade_date,
            'decision': decision,
            'market_report': final_state.get('market_report', ''),
            'sentiment_report': final_state.get('sentiment_report', ''),
            'news_report': final_state.get('news_report', ''),
            'fundamentals_report': final_state.get('fundamentals_report', ''),
            'investment_plan': final_state.get('investment_plan', ''),
            'final_trade_decision': final_state.get('final_trade_decision', ''),
            'investment_debate': {
                'bull_history': final_state.get('investment_debate_state', {}).get('bull_history', []),
                'bear_history': final_state.get('investment_debate_state', {}).get('bear_history', []),
                'judge_decision': final_state.get('investment_debate_state', {}).get('judge_decision', '')
            },
            'risk_debate': {
                'aggressive_history': final_state.get('risk_debate_state', {}).get('aggressive_history', []),
                'conservative_history': final_state.get('risk_debate_state', {}).get('conservative_history', []),
                'neutral_history': final_state.get('risk_debate_state', {}).get('neutral_history', []),
                'judge_decision': final_state.get('risk_debate_state', {}).get('judge_decision', '')
            }
        }

        task_results[task_id] = result
        task_status[task_id]['status'] = 'completed'
        task_status[task_id]['progress'] = 100
        progress.log('Complete', 'Analysis completed successfully!')

    except Exception as e:
        task_status[task_id]['status'] = 'error'
        task_status[task_id]['error'] = str(e)
        task_status[task_id]['messages'].append({
            'time': datetime.now().strftime('%H:%M:%S'),
            'stage': 'Error',
            'message': str(e)
        })


# ========================================
# 页面路由
# ========================================

@app.route('/')
def index():
    """主页"""
    return render_template('index.html')


# ========================================
# 信贷分析API
# ========================================

@app.route('/api/credit/analyze', methods=['POST'])
def credit_analyze():
    """执行信贷分析API"""
    try:
        data = request.json
        print(f"[API] 收到分析请求: {data}")

        enterprise_name = data.get('enterprise_name', '示例科技有限公司')
        loan_amount = float(data.get('loan_amount', 500))
        loan_term = int(data.get('loan_term', 12))
        loan_purpose = data.get('loan_purpose', '流动资金周转')
        guarantee_type = data.get('guarantee_type', '抵押')
        enterprise_id = data.get('enterprise_id', '')
        debate_rounds = int(data.get('debate_rounds', 3))

        print(f"[API] 参数: 企业={enterprise_name}, 金额={loan_amount}, 期限={loan_term}")

        # 创建配置
        config = CREDIT_DEFAULT_CONFIG.copy()
        config["max_debate_rounds"] = debate_rounds

        print(f"[API] 开始执行分析...")
        # 执行分析
        graph = CreditReviewGraph(debug=False, config=config)
        result = graph.propagate(
            enterprise_name=enterprise_name,
            loan_amount=loan_amount,
            loan_term=loan_term,
            loan_purpose=loan_purpose,
            guarantee_type=guarantee_type,
            enterprise_id=enterprise_id
        )
        print(f"[API] 分析完成: {result.get('final_decision', 'N/A')}")

        # 保存历史 - 包含完整数据用于详情展示
        history_item = {
            'id': datetime.now().strftime('%Y%m%d%H%M%S'),
            'enterprise_name': enterprise_name,
            'loan_amount': loan_amount,
            'loan_term': loan_term,
            'loan_purpose': loan_purpose,
            'guarantee_type': guarantee_type,
            'final_decision': result.get('final_decision', ''),
            'pd_estimate': result.get('pd_estimate', 0),
            'lgd_estimate': result.get('lgd_estimate', 0),
            'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'full_data': result  # 完整数据用于详情展示
        }
        analysis_history.insert(0, history_item)
        if len(analysis_history) > 50:
            analysis_history.pop()

        return jsonify({
            'success': True,
            'data': result
        })

    except Exception as e:
        error_msg = str(e)
        error_trace = traceback.format_exc()
        print(f"[API ERROR] {error_msg}")
        print(f"[API ERROR TRACE]\n{error_trace}")
        return jsonify({
            'success': False,
            'error': error_msg,
            'trace': error_trace if app.debug else None
        }), 500


@app.route('/api/credit/history')
def get_credit_history():
    """获取信贷分析历史"""
    return jsonify({
        'success': True,
        'data': analysis_history
    })


@app.route('/api/credit/chat', methods=['POST'])
def credit_chat():
    """智能助手对话API - 接入DeepSeek"""
    try:
        data = request.get_json(force=True) or {}
        message = data.get('message', '')
        history = data.get('history', [])

        if not message:
            return jsonify({'success': True, 'response': '请输入您的问题。'})

        # 构建系统提示词，包含本系统的核心知识
        system_prompt = """你是一个专业的智能金融助手，专门为本平台的用户提供帮助。
本平台整合了信贷审贷系统和股票交易分析系统：
1. 信贷审贷系统：使用红蓝对抗机制，红方（业务推介官）做风险支持论证，蓝方（风控审查官）做风险质疑审查，裁判量化生成PD（违约概率）和LGD（违约损失率）。
2. 股票分析系统：基于多Agent协作框架，包含市场分析师、情绪分析师、新闻分析师、基本面分析师、研究员、交易员、风控官等角色协同工作。
3. 企业知识图谱：可视化展示企业间的供应链、客户关系网络。
请用专业且友好的中文回答用户的问题，深入解释金融专业知识。"""

        messages = [{"role": "system", "content": system_prompt}]

        # 添加历史记录（最近10条）
        for h in history[-10:]:
            messages.append(h)

        # 添加当前消息
        messages.append({"role": "user", "content": message})

        # 调用DeepSeek API
        print(f"[Chat] 调用DeepSeek API, 用户消息: {message[:30]}...")
        resp = requests.post(
            DEEPSEEK_API_URL,
            headers={
                "Authorization": "Bearer " + DEEPSEEK_API_KEY,
                "Content-Type": "application/json"
            },
            json={
                "model": "deepseek-chat",
                "messages": messages,
                "max_tokens": 2000,
                "temperature": 0.7,
                "stream": False
            },
            timeout=60
        )

        print(f"[Chat] DeepSeek响应状态码: {resp.status_code}")
        if resp.status_code == 200:
            result = resp.json()
            reply = result.get('choices', [{}])[0].get('message', {}).get('content', '')
            return jsonify({'success': True, 'response': reply})
        else:
            print(f"[Chat Error] DeepSeek返回异常: {resp.text[:200]}")
            return jsonify({
                'success': True,
                'response': f"抱歉，智能助手连接出现异常（状态码: {resp.status_code}）。请确认 DeepSeek API Key 有效或稍后再试。"
            })

    except Exception as e:
        print(f"[Chat Error] 异常: {str(e)}")
        return jsonify({'success': False, 'error': str(e)})


def generate_local_response(message):
    """本地备用回复"""
    message_lower = message.lower()
    if 'pd' in message_lower or '违约概率' in message:
        return "PD（违约概率）是衡量借款人违约可能性的指标。"
    if 'lgd' in message_lower or '违约损失率' in message:
        return "LGD（违约损失率）是违约后损失金额占风险暴露的比例。"
    return "感谢您的提问，请稍后再试。"


@app.route('/api/graph/data')
def get_graph_data():
    """获取知识图谱数据 - 从JSON文件加载真实数据"""
    global graph_data_cache

    if graph_data_cache:
        return jsonify(graph_data_cache)

    try:
        # 从JSON文件加载知识图谱数据
        json_file = os.path.join(project_root, 'data', 'knowledge_graph.json')
        with open(json_file, 'r', encoding='utf-8') as f:
            data = json.load(f)

        # 转换数据格式以适配前端
        nodes = []
        for node in data.get('nodes', []):
            nodes.append({
                'id': node['id'],
                'name': node['name'],
                'type': 'enterprise' if node['category'] == 0 else ('supplier' if node['category'] == 1 else 'customer'),
                'category': node['category'],
                'code': node.get('code', ''),
                'risk': 'low'
            })

        links = []
        for link in data.get('links', []):
            links.append({
                'source': link['source'],
                'target': link['target'],
                'relation': link['type'],
                'type': 'supply' if link['type'] == '采购' else 'sale',
                'amount': link.get('amount'),
                'ratio': link.get('ratio')
            })

        result = {
            'success': True,
            'data': {
                'nodes': nodes,
                'links': links,
                'categories': data.get('categories', []),
                'stats': data.get('stats', {})
            }
        }

        graph_data_cache = result
        return jsonify(result)

    except Exception as e:
        print(f"加载知识图谱数据失败: {e}")
        return jsonify({
            'success': False,
            'error': str(e),
            'data': {'nodes': [], 'links': []}
        })


# ========================================
# 股票分析API
# ========================================

@app.route('/api/stock/config', methods=['GET'])
def get_stock_config():
    """Get default configuration"""
    return jsonify(TRADING_DEFAULT_CONFIG)


@app.route('/api/stock/analyze', methods=['POST'])
def start_stock_analysis():
    """Start a new stock analysis task"""
    data = request.json
    ticker = data.get('ticker', 'NVDA').upper()
    trade_date = data.get('trade_date', date.today().strftime('%Y-%m-%d'))

    # Build config from request
    config = TRADING_DEFAULT_CONFIG.copy()

    if 'llm_provider' in data:
        config['llm_provider'] = data['llm_provider']
    if 'deep_think_llm' in data:
        config['deep_think_llm'] = data['deep_think_llm']
    if 'quick_think_llm' in data:
        config['quick_think_llm'] = data['quick_think_llm']
    if 'max_debate_rounds' in data:
        config['max_debate_rounds'] = int(data['max_debate_rounds'])
    if 'max_risk_discuss_rounds' in data:
        config['max_risk_discuss_rounds'] = int(data['max_risk_discuss_rounds'])
    if 'data_vendors' in data:
        config['data_vendors'] = data['data_vendors']

    task_id = f"{ticker}_{trade_date}_{datetime.now().strftime('%H%M%S')}"

    # Start background task
    thread = threading.Thread(
        target=run_stock_analysis_task,
        args=(task_id, ticker, trade_date, config)
    )
    thread.daemon = True
    thread.start()

    return jsonify({'task_id': task_id, 'status': 'started'})


@app.route('/api/stock/status/<task_id>')
def get_stock_status(task_id):
    """Get status of running stock task"""
    if task_id not in task_status:
        return jsonify({'error': 'Task not found'}), 404

    status = task_status[task_id].copy()
    if task_id in task_results:
        status['result'] = task_results[task_id]

    return jsonify(status)


@app.route('/api/stock/results/<task_id>')
def get_stock_results(task_id):
    """Get results of completed stock task"""
    if task_id not in task_results:
        return jsonify({'error': 'Results not found'}), 404

    return jsonify(task_results[task_id])


@app.route('/api/stock/llm-providers')
def get_llm_providers():
    """Get available LLM providers and models"""
    providers = {
        'openai': {
            'name': 'OpenAI',
            'models': ['gpt-4o', 'gpt-4o-mini', 'gpt-4-turbo', 'gpt-3.5-turbo']
        },
        'google': {
            'name': 'Google (Gemini)',
            'models': ['gemini-2.0-flash', 'gemini-1.5-pro', 'gemini-1.5-flash']
        },
        'anthropic': {
            'name': 'Anthropic (Claude)',
            'models': ['claude-3-5-sonnet-20241022', 'claude-3-opus-20240229', 'claude-3-haiku-20240307']
        },
        'deepseek': {
            'name': 'DeepSeek',
            'models': ['deepseek-chat', 'deepseek-reasoner']
        },
        'xai': {
            'name': 'xAI (Grok)',
            'models': ['grok-beta']
        },
        'openrouter': {
            'name': 'OpenRouter',
            'models': ['openai/gpt-4o', 'anthropic/claude-3.5-sonnet', 'google/gemini-pro']
        },
        'ollama': {
            'name': 'Ollama (Local)',
            'models': ['llama3.1', 'llama3.2', 'mistral', 'qwen2.5']
        }
    }
    return jsonify(providers)


if __name__ == '__main__':
    print("=" * 60)
    print("  智能金融分析平台 - 整合信贷审贷与股票交易分析")
    print("  访问地址: http://localhost:8080")
    print("=" * 60)
    app.run(debug=False, host='0.0.0.0', port=8080, threaded=True)
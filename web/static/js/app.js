/**
 * 智能金融分析平台 - 前端交互脚本
 * 整合信贷审贷和股票分析功能
 */

// ========================================
// 全局状态
// ========================================
let creditResult = null;
let stockTaskId = null;
let stockStatusInterval = null;
let historyData = [];
let chatHistory = [];
let graphData = null;
let graphSimulation = null;
let fullGraphData = null;  // 完整图谱数据
let currentDepth = 1;  // 当前展开层数

// ========================================
// 页面初始化
// ========================================
document.addEventListener('DOMContentLoaded', function() {
    initNavigation();
    initCreditForm();
    initStockForm();
    initTabs();
    initRadioGroup();
    initGlobalChat();
    initKnowledgeGraph();
    initResearchTabs();
    loadHistory();
    renderResearchList();

    // 设置股票日期默认值
    const dateInput = document.getElementById('trade_date');
    if (dateInput) {
        const today = new Date().toISOString().split('T')[0];
        dateInput.value = today;
    }
});

// ========================================
// 页面导航
// ========================================
function switchPage(pageName) {
    // 更新导航状态
    document.querySelectorAll('.nav-item').forEach(item => {
        item.classList.remove('active');
        if (item.dataset.page === pageName) {
            item.classList.add('active');
        }
    });

    // 切换页面
    document.querySelectorAll('.page').forEach(page => {
        page.classList.remove('active');
    });
    document.getElementById(`page-${pageName}`).classList.add('active');

    // 关闭移动菜单
    document.getElementById('navMenu').classList.remove('open');

    // 页面特定初始化
    if (pageName === 'history') {
        renderHistory();
    } else if (pageName === 'graph') {
        setTimeout(() => {
            if (!graphSimulation) {
                initKnowledgeGraph();
            }
        }, 100);
    }
}

function initNavigation() {
    document.querySelectorAll('.nav-item').forEach(item => {
        item.addEventListener('click', () => {
            switchPage(item.dataset.page);
        });
    });

    document.getElementById('navToggle').addEventListener('click', () => {
        document.getElementById('navMenu').classList.toggle('open');
    });
}

// ========================================
// Tab切换
// ========================================
function initTabs() {
    document.addEventListener('click', (e) => {
        if (e.target.classList.contains('tab-btn')) {
            const tabBtns = e.target.parentElement.querySelectorAll('.tab-btn');
            tabBtns.forEach(btn => btn.classList.remove('active'));
            e.target.classList.add('active');

            const tabId = 'tab-' + e.target.dataset.tab;
            const tabContents = e.target.closest('.tabs-container').querySelectorAll('.tab-content');
            tabContents.forEach(content => content.classList.remove('active'));
            document.getElementById(tabId).classList.add('active');
        }
    });
}

// ========================================
// Radio Group
// ========================================
function initRadioGroup() {
    document.querySelectorAll('.radio-group').forEach(group => {
        group.querySelectorAll('.radio-item').forEach(item => {
            item.addEventListener('click', () => {
                group.querySelectorAll('.radio-item').forEach(i => i.classList.remove('active'));
                item.classList.add('active');
                item.querySelector('input').checked = true;
            });
        });
    });
}

// ========================================
// 信贷审贷分析
// ========================================
function initCreditForm() {
    const form = document.getElementById('creditForm');
    if (form) {
        form.addEventListener('submit', handleCreditSubmit);
    }

    const newBtn = document.getElementById('newCreditAnalysisBtn');
    if (newBtn) {
        newBtn.addEventListener('click', resetCreditForm);
    }
}

async function handleCreditSubmit(e) {
    e.preventDefault();

    const formData = {
        enterprise_name: document.getElementById('enterprise_name').value || '平安银行',
        enterprise_id: document.getElementById('enterprise_id').value,
        loan_amount: document.getElementById('loan_amount').value || 500,
        loan_term: document.getElementById('loan_term').value,
        loan_purpose: document.getElementById('loan_purpose').value,
        guarantee_type: document.querySelector('input[name="guarantee_type"]:checked').value,
        debate_rounds: document.getElementById('debate_rounds').value
    };

    // 显示Agent动画
    document.getElementById('creditAgentAnimation').style.display = 'flex';
    document.getElementById('creditFormCard').style.display = 'none';
    document.getElementById('creditResultSection').style.display = 'none';
    document.getElementById('creditResultCard').style.display = 'none';

    // 模拟数据（平安银行为例）
    const mockData = {
        enterprise_name: formData.enterprise_name,
        loan_amount: formData.loan_amount,
        final_decision: 'approved',
        pd_estimate: 1.25,
        lgd_estimate: 18.5,
        financial_report: '平安银行财务状况稳健，资产规模持续增长，不良贷款率控制在合理水平。盈利能力较强，ROE保持在12%以上。',
        compliance_report: '企业合规经营，无重大违法违规记录。监管评级良好，符合银行业监管要求。',
        debate_history: '红方：平安银行作为全国性股份制银行，零售业务优势明显，风险控制能力强，建议准入。\n\n蓝方：需关注宏观经济下行对银行业的影响，以及息差收窄压力。\n\n裁判：综合评估，企业信用状况优良，风险可控，建议准入。',
        judge_decision: '综合评估结论：平安银行作为全国性股份制商业银行，经营稳健，风险控制能力较强。违约概率(PD)为1.25%，属于低风险水平。建议准入，额度可按申请金额批准。',
        final_report: '【企业综合风险深度分析报告】\n\n企业名称：平安银行\n申请金额：' + formData.loan_amount + '万元\n申请期限：' + formData.loan_term + '个月\n\n一、企业概况\n平安银行是中国平安集团旗下的重要成员，为全国性股份制商业银行。\n\n二、风险评估\n违约概率(PD)：1.25% - 低风险\n违约损失率(LGD)：18.5%\n\n三、审贷建议\n建议准入。'
    };

    // 启动Agent动画，动画完成后显示结果
    animateCreditAgents(() => {
        completeCreditAnimation(mockData, formData);
        displayCreditResult(mockData);
    });
}

function animateCreditAgents(onComplete) {
    const agents = ['collector', 'red', 'blue', 'judge'];
    const statusMessages = [
        '正在采集企业数据...',
        '红方正在进行风险论证...',
        '蓝方正在进行风险审查...',
        '裁判正在综合评估...'
    ];

    let currentIndex = 0;

    function animateStep() {
        if (currentIndex >= agents.length) {
            // 动画完成，调用回调
            if (onComplete) onComplete();
            return;
        }

        const agent = agents[currentIndex];
        const index = currentIndex;

        // 重置所有agent状态
        agents.forEach(a => {
            const el = document.getElementById(`credit-agent-${a}`);
            if (el) {
                el.classList.remove('active', 'completed');
            }
        });

        // 设置当前agent为active
        const currentAgent = document.getElementById(`credit-agent-${agent}`);
        if (currentAgent) {
            currentAgent.classList.add('active');
        }

        // 更新状态文本
        document.getElementById('creditAnimationStatus').textContent = statusMessages[index];

        // 前面的agent标记为completed
        for (let i = 0; i < index; i++) {
            const prevAgent = document.getElementById(`credit-agent-${agents[i]}`);
            if (prevAgent) {
                prevAgent.classList.remove('active');
                prevAgent.classList.add('completed');
            }
        }

        currentIndex++;
        setTimeout(animateStep, 1500);
    }

    animateStep();
}

function completeCreditAnimation(data, formData) {
    // 标记所有agent为completed
    const agents = ['collector', 'red', 'blue', 'judge'];
    agents.forEach(agent => {
        const el = document.getElementById(`credit-agent-${agent}`);
        if (el) {
            el.classList.remove('active');
            el.classList.add('completed');
        }
    });

    document.getElementById('creditAnimationStatus').textContent = '分析完成！';

    // 更新结果卡片内容
    const cardTitle = document.querySelector('#creditResultCard .result-card-title');
    if (cardTitle) {
        cardTitle.textContent = formData.enterprise_name || '平安银行';
    }

    const cardDate = document.querySelector('#creditResultCard .result-card-date');
    if (cardDate) {
        cardDate.textContent = new Date().toLocaleDateString('zh-CN');
    }

    const cardAmount = document.querySelector('#creditResultCard .result-card-amount');
    if (cardAmount) {
        cardAmount.textContent = formData.loan_amount + '万元';
    }

    const cardPd = document.getElementById('cardPdValue');
    if (cardPd) {
        cardPd.textContent = (data.pd_estimate || 1.25).toFixed(2) + '%';
    }

    const cardLgd = document.getElementById('cardLgdValue');
    if (cardLgd) {
        cardLgd.textContent = (data.lgd_estimate || 18.5).toFixed(1) + '%';
    }

    const cardDecision = document.getElementById('cardDecision');
    if (cardDecision) {
        const decision = data.final_decision || 'approved';
        const decisionText = decision === 'approved' ? '建议准入' :
                            decision === 'conditionally_approved' ? '有条件准入' : '建议拒绝';
        const decisionClass = decision === 'approved' ? 'approved' :
                             decision === 'conditionally_approved' ? 'conditional' : 'rejected';
        cardDecision.innerHTML = `<span class="decision-badge ${decisionClass}">${decisionText}</span>`;
    }

    // 显示结果卡片
    document.getElementById('creditResultCard').style.display = 'block';
}

function displayCreditResult(data) {
    document.getElementById('creditAgentAnimation').style.display = 'flex';
    document.getElementById('creditResultSection').style.display = 'block';

    // 决策结果
    const decision = data.final_decision || 'approved';
    const decisionMap = {
        'approved': { text: '建议准入', desc: '综合风险评估通过，建议进入下一审批环节', icon: 'check', class: 'approved' },
        'conditionally_approved': { text: '有条件准入', desc: '存在一定风险，建议附加条件准入', icon: 'exclamation', class: 'conditional' },
        'rejected': { text: '建议拒绝', desc: '风险过高，不符合准入条件', icon: 'times', class: 'rejected' }
    };

    const decisionInfo = decisionMap[decision] || decisionMap['approved'];
    document.getElementById('decisionText').textContent = decisionInfo.text;
    document.getElementById('decisionDesc').textContent = decisionInfo.desc;

    const banner = document.getElementById('decisionBanner');
    banner.className = 'decision-banner ' + decisionInfo.class;

    const icon = document.getElementById('decisionIcon');
    icon.innerHTML = `<i class="fas fa-${decisionInfo.icon}"></i>`;

    // 风险指标
    const pd = data.pd_estimate || 0;
    const lgd = data.lgd_estimate || 0;

    document.getElementById('pdValue').textContent = pd.toFixed(2) + '%';
    document.getElementById('lgdValue').textContent = lgd.toFixed(1) + '%';

    // 设置进度条
    document.getElementById('pdBar').style.width = Math.min(pd * 10, 100) + '%';
    document.getElementById('lgdBar').style.width = Math.min(lgd, 100) + '%';

    // 报告内容
    document.getElementById('enterpriseInfo').innerHTML = `
        <div style="display: grid; grid-template-columns: repeat(2, 1fr); gap: 16px;">
            <div><strong>企业名称：</strong>${data.enterprise_name || '-'}</div>
            <div><strong>贷款金额：</strong>${data.loan_amount || '-'} 万元</div>
            <div><strong>贷款期限：</strong>${data.loan_term || '-'} 个月</div>
            <div><strong>担保方式：</strong>${data.guarantee_type || '-'}</div>
        </div>
    `;

    document.getElementById('judgePreview').textContent = data.judge_decision || '';
    document.getElementById('financialReport').textContent = data.financial_report || '暂无财务分析报告';
    document.getElementById('complianceReport').textContent = data.compliance_report || '暂无合规分析报告';
    document.getElementById('debateTranscript').textContent = data.debate_history || '暂无辩论记录';
    document.getElementById('judgeOpinion').textContent = data.judge_decision || '暂无裁判意见';
    document.getElementById('fullReport').textContent = data.final_report || '暂无完整报告';
}

function resetCreditForm() {
    document.getElementById('creditFormCard').style.display = 'block';
    document.getElementById('creditAgentAnimation').style.display = 'none';
    document.getElementById('creditResultSection').style.display = 'none';
    document.getElementById('creditResultCard').style.display = 'none';
    document.getElementById('creditForm').reset();

    // 重置Agent状态
    const agents = ['collector', 'red', 'blue', 'judge'];
    agents.forEach(agent => {
        const el = document.getElementById(`credit-agent-${agent}`);
        if (el) {
            el.classList.remove('active', 'completed');
        }
    });
}

// ========================================
// 股票分析
// ========================================
function initStockForm() {
    const form = document.getElementById('stockForm');
    if (form) {
        form.addEventListener('submit', handleStockSubmit);
    }

    // LLM提供商变更
    const providerSelect = document.getElementById('llm_provider');
    if (providerSelect) {
        providerSelect.addEventListener('change', loadModelsForProvider);
    }
}

async function loadModelsForProvider() {
    const provider = document.getElementById('llm_provider').value;
    const modelSelect = document.getElementById('deep_think_llm');

    try {
        const response = await fetch('/api/stock/llm-providers');
        const providers = await response.json();

        if (providers[provider]) {
            modelSelect.innerHTML = '';
            providers[provider].models.forEach(model => {
                const option = document.createElement('option');
                option.value = model;
                option.textContent = model;
                modelSelect.appendChild(option);
            });
        }
    } catch (error) {
        console.error('Error loading models:', error);
    }
}

async function handleStockSubmit(e) {
    e.preventDefault();

    const formData = {
        ticker: document.getElementById('ticker').value.toUpperCase() || '000001.SZ',
        trade_date: document.getElementById('trade_date').value,
        llm_provider: document.getElementById('llm_provider').value,
        deep_think_llm: document.getElementById('deep_think_llm').value,
        quick_think_llm: document.getElementById('deep_think_llm').value,
        max_debate_rounds: document.getElementById('max_debate_rounds').value,
        max_risk_discuss_rounds: document.getElementById('max_risk_discuss_rounds').value,
        data_vendors: {
            core_stock_apis: 'yfinance',
            technical_indicators: 'yfinance',
            fundamental_data: 'yfinance',
            news_data: 'yfinance'
        }
    };

    // 显示Agent动画
    document.getElementById('stockFormCard').style.display = 'none';
    document.getElementById('stockAgentAnimation').style.display = 'flex';
    document.getElementById('stockResultSection').style.display = 'none';
    document.getElementById('stockResultCard').style.display = 'none';

    // 重置所有agent状态
    resetStockAgents();

    // 模拟数据（平安银行为例）
    const mockResult = {
        ticker: formData.ticker || '000001.SZ',
        trade_date: formData.trade_date,
        decision: 'buy',
        market_report: '平安银行(000001.SZ)当前股价10.85元，市盈率5.2倍，市净率0.65倍。近期股价在10.5-11.2元区间震荡，成交量温和放大。技术指标显示MACD金叉，KDJ进入超卖区域反弹。',
        sentiment_report: '市场情绪整体偏乐观。机构研报平均目标价12.5元，较当前价格有15%上涨空间。北向资金连续3日净流入，累计增持约2000万股。',
        news_report: '近期利好：1) 季报业绩超预期，净利润同比增长8.5%；2) 资产质量持续改善，不良率降至1.02%；3) 分红预案公布，每10股派现2.18元。',
        fundamentals_report: '平安银行基本面稳健：总资产规模突破5万亿，零售业务占比提升至58%。净息差2.05%，处于行业中等水平。ROE达11.5%，ROA为0.85%。',
        investment_plan: '建议分批建仓，首次买入30%仓位，回调至10.5元附近加仓。止损位设在9.8元，止盈目标12.8元。',
        final_trade_decision: '【交易决策】买入\n\n综合分析结论：平安银行作为优质股份制银行，估值处于历史低位，基本面稳健，技术面出现企稳信号。建议适量买入，控制仓位在30%以内。',
        investment_debate: {
            bull_history: ['平安银行零售转型成效显著，估值修复空间大，建议积极配置。'],
            bear_history: ['需关注宏观经济下行风险和息差收窄压力。'],
            judge_decision: '多方观点更有说服力，当前估值具备安全边际，建议买入。'
        },
        risk_debate: {
            aggressive_history: ['激进投资者可加杠杆，目标收益20%。'],
            conservative_history: ['保守投资者建议观望，等待更明确信号。'],
            neutral_history: ['中性策略，控制仓位，分批建仓。'],
            judge_decision: '建议采用中性策略，控制风险。'
        }
    };

    // 启动股票Agent动画
    animateStockAgentsSequence(() => {
        showStockResults(mockResult);
    });
}

function showStockProgress() {
    document.getElementById('stockFormCard').style.display = 'none';
    document.getElementById('stockAgentAnimation').style.display = 'flex';
    document.getElementById('stockResultSection').style.display = 'none';
    document.getElementById('stockResultCard').style.display = 'none';

    // 重置所有agent状态
    resetStockAgents();
}

function resetStockAgents() {
    const agents = ['analysts', 'researcher', 'trader', 'risk', 'decision'];
    agents.forEach(agent => {
        const el = document.getElementById(`stock-agent-${agent}`);
        if (el) {
            el.classList.remove('active', 'completed');
        }
    });
}

function animateStockAgentsSequence(onComplete) {
    const agents = ['analysts', 'researcher', 'trader', 'risk', 'decision'];
    const statusMessages = [
        '分析师团队正在分析市场数据...',
        '研究员正在进行辩论分析...',
        '交易员正在制定交易策略...',
        '风控官正在评估风险...',
        '正在生成最终决策...'
    ];

    let currentIndex = 0;

    function animateStep() {
        if (currentIndex >= agents.length) {
            // 动画完成，调用回调
            if (onComplete) onComplete();
            return;
        }

        const agent = agents[currentIndex];
        const index = currentIndex;

        // 更新所有agent状态
        agents.forEach((a, i) => {
            const el = document.getElementById(`stock-agent-${a}`);
            if (el) {
                el.classList.remove('active');
                if (i < index) {
                    el.classList.add('completed');
                } else {
                    el.classList.remove('completed');
                }
            }
        });

        // 设置当前agent为active
        const currentAgent = document.getElementById(`stock-agent-${agent}`);
        if (currentAgent) {
            currentAgent.classList.add('active');
        }

        // 更新状态文本
        document.getElementById('stockAnimationStatus').textContent = statusMessages[index];

        currentIndex++;
        setTimeout(animateStep, 1200);
    }

    animateStep();
}

function startStockStatusCheck(taskId) {
    if (stockStatusInterval) {
        clearInterval(stockStatusInterval);
    }

    stockStatusInterval = setInterval(() => {
        checkStockStatus(taskId);
    }, 1000);
}

async function checkStockStatus(taskId) {
    try {
        const response = await fetch(`/api/stock/status/${taskId}`);
        const status = await response.json();

        updateStockProgress(status);

        if (status.status === 'completed') {
            clearInterval(stockStatusInterval);
            showStockResults(status.result);
        } else if (status.status === 'error') {
            clearInterval(stockStatusInterval);
            showStockError(status.error);
        }
    } catch (error) {
        console.error('Error checking status:', error);
    }
}

function updateStockProgress(status) {
    // 更新Agent动画
    animateStockAgents(status.stage);

    if (status.messages) {
        const logMessages = document.getElementById('stockLogMessages');
        if (logMessages) {
            logMessages.innerHTML = status.messages.map(msg => `
                <div class="log-message">
                    <span class="log-time">${msg.time}</span>
                    <span class="log-stage">[${msg.stage}]</span>
                    <span class="log-text">${msg.message}</span>
                </div>
            `).join('');
            logMessages.scrollTop = logMessages.scrollHeight;
        }
    }
}

function updateStockPipelineStages(stage) {
    const stages = {
        'Initialization': ['stage-analysts'],
        'Setup': ['stage-analysts'],
        'Analysis': ['stage-analysts', 'stage-researchers'],
        'Market Analysis': ['stage-analysts'],
        'Sentiment Analysis': ['stage-analysts'],
        'News Analysis': ['stage-analysts'],
        'Fundamental Analysis': ['stage-analysts'],
        'Research Debate': ['stage-researchers'],
        'Trading Decision': ['stage-trader'],
        'Risk Assessment': ['stage-risk'],
        'Processing': ['stage-risk', 'stage-decision'],
        'Complete': ['stage-analysts', 'stage-researchers', 'stage-trader', 'stage-risk', 'stage-decision']
    };

    document.querySelectorAll('.pipeline-stage').forEach(el => {
        el.classList.remove('active', 'completed');
    });

    if (stages[stage]) {
        stages[stage].forEach(stageId => {
            const element = document.getElementById(stageId);
            if (element) {
                if (stage === 'Complete') {
                    element.classList.add('completed');
                } else {
                    element.classList.add('active');
                }
            }
        });
    }
}

function resetStockPipeline() {
    document.querySelectorAll('.pipeline-stage').forEach(el => {
        el.classList.remove('active', 'completed');
    });
}

function showStockResults(result) {
    // 完成所有Agent动画
    const agents = ['analysts', 'researcher', 'trader', 'risk', 'decision'];
    agents.forEach(agent => {
        const el = document.getElementById(`stock-agent-${agent}`);
        if (el) {
            el.classList.remove('active');
            el.classList.add('completed');
        }
    });
    document.getElementById('stockAnimationStatus').textContent = '分析完成！';

    // 显示结果卡片
    const cardTitle = document.querySelector('#stockResultCard .result-card-title');
    if (cardTitle) {
        cardTitle.textContent = result.ticker || '平安银行 (000001.SZ)';
    }

    const cardDate = document.querySelector('#stockResultCard .result-card-date');
    if (cardDate) {
        cardDate.textContent = result.trade_date || new Date().toLocaleDateString('zh-CN');
    }

    const cardDecision = document.getElementById('stockCardDecision');
    if (cardDecision) {
        const decision = (result.decision || 'buy').toLowerCase();
        const decisionText = decision === 'buy' ? '买入' : decision === 'sell' ? '卖出' : '持有';
        cardDecision.textContent = decisionText;
        cardDecision.className = 'metric-value ' + decision;
    }

    document.getElementById('stockResultCard').style.display = 'block';

    // 显示结果区域
    document.getElementById('stockAgentAnimation').style.display = 'flex';
    document.getElementById('stockResultSection').style.display = 'block';

    // Decision
    const decisionContent = document.getElementById('stockDecisionContent');
    if (decisionContent && result.final_trade_decision) {
        decisionContent.textContent = result.final_trade_decision;
    }

    // Reports
    if (result.market_report) {
        document.getElementById('marketReport').textContent = result.market_report;
    }
    if (result.sentiment_report) {
        document.getElementById('sentimentReport').textContent = result.sentiment_report;
    }
    if (result.news_report) {
        document.getElementById('newsReport').textContent = result.news_report;
    }
    if (result.fundamentals_report) {
        document.getElementById('fundamentalsReport').textContent = result.fundamentals_report;
    }

    // Debate
    if (result.investment_debate) {
        if (result.investment_debate.bull_history) {
            document.getElementById('bullContent').textContent =
                Array.isArray(result.investment_debate.bull_history)
                    ? result.investment_debate.bull_history.join('\n\n')
                    : result.investment_debate.bull_history;
        }
        if (result.investment_debate.bear_history) {
            document.getElementById('bearContent').textContent =
                Array.isArray(result.investment_debate.bear_history)
                    ? result.investment_debate.bear_history.join('\n\n')
                    : result.investment_debate.bear_history;
        }
        if (result.investment_debate.judge_decision) {
            document.getElementById('stockJudgeDecision').textContent = result.investment_debate.judge_decision;
        }
    }

    // Risk debate
    if (result.risk_debate) {
        const riskDebate = document.getElementById('riskDebate');
        let riskHtml = '';

        if (result.risk_debate.aggressive_history) {
            riskHtml += `<div class="risk-perspective aggressive">
                <h4><i class="fas fa-bolt"></i> 激进观点</h4>
                <div>${Array.isArray(result.risk_debate.aggressive_history)
                    ? result.risk_debate.aggressive_history.join('<br><br>')
                    : result.risk_debate.aggressive_history}</div>
            </div>`;
        }
        if (result.risk_debate.conservative_history) {
            riskHtml += `<div class="risk-perspective conservative">
                <h4><i class="fas fa-shield-alt"></i> 保守观点</h4>
                <div>${Array.isArray(result.risk_debate.conservative_history)
                    ? result.risk_debate.conservative_history.join('<br><br>')
                    : result.risk_debate.conservative_history}</div>
            </div>`;
        }
        if (result.risk_debate.neutral_history) {
            riskHtml += `<div class="risk-perspective neutral">
                <h4><i class="fas fa-balance-scale"></i> 中立观点</h4>
                <div>${Array.isArray(result.risk_debate.neutral_history)
                    ? result.risk_debate.neutral_history.join('<br><br>')
                    : result.risk_debate.neutral_history}</div>
            </div>`;
        }

        riskDebate.innerHTML = riskHtml;
    }
}

function showStockError(message) {
    const stage = document.getElementById('stockCurrentStage');
    if (stage) {
        stage.innerHTML = `<span style="color: var(--danger-color);">错误: ${message}</span>`;
    }
}

// ========================================
// 历史记录
// ========================================
async function loadHistory() {
    try {
        const response = await fetch('/api/credit/history');
        const result = await response.json();
        if (result.success) {
            historyData = result.data.map(item => ({...item, type: 'credit'}));
            updateHistoryStats();
            renderHistory();
        }
    } catch (error) {
        console.error('Error loading history:', error);
    }
}

function updateHistoryStats() {
    const total = historyData.length;
    const approved = historyData.filter(item =>
        item.final_decision === 'approved' || item.final_decision === 'conditionally_approved'
    ).length;
    const rejected = historyData.filter(item =>
        item.final_decision === 'rejected'
    ).length;

    document.getElementById('totalCount').textContent = total;
    document.getElementById('approvedCount').textContent = approved;
    document.getElementById('rejectedCount').textContent = rejected;
}

function renderHistory() {
    const container = document.getElementById('historyList');
    if (!container) return;

    if (historyData.length === 0) {
        container.innerHTML = `
            <div class="empty-state">
                <div class="empty-icon"><i class="fas fa-folder-open"></i></div>
                <h2 class="empty-title">暂无分析记录</h2>
                <p class="empty-desc">开始您的第一次分析，所有结果将在这里展示</p>
                <button type="button" class="btn btn-primary btn-lg" onclick="switchPage('credit')">
                    <i class="fas fa-plus"></i>
                    新建分析
                </button>
            </div>
        `;
        return;
    }

    container.innerHTML = historyData.map(item => {
        const typeIcon = item.type === 'credit' ? 'university' : 'chart-line';
        const typeLabel = item.type === 'credit' ? '信贷审贷' : '股票分析';

        // 计算PD风险等级
        let pdClass = 'low';
        if (item.pd_estimate > 5) pdClass = 'high';
        else if (item.pd_estimate > 2) pdClass = 'medium';

        return `
        <div class="history-card ${item.type}" onclick="viewHistoryDetail('${item.id}')">
            <div class="history-card-header">
                <div class="history-icon ${item.type}">
                    <i class="fas fa-${typeIcon}"></i>
                </div>
                <div class="history-info">
                    <h3>${item.enterprise_name || item.ticker}</h3>
                    <p><i class="fas fa-clock"></i> ${item.timestamp}</p>
                </div>
                <div class="history-status ${item.final_decision}">
                    ${getDecisionLabel(item.final_decision)}
                </div>
            </div>
            <div class="history-card-body">
                <div class="history-card-metrics">
                    <div class="history-metric">
                        <div class="history-metric-label">违约概率 (PD)</div>
                        <div class="history-metric-value ${pdClass}">${item.pd_estimate ? item.pd_estimate.toFixed(2) + '%' : '-'}</div>
                    </div>
                    <div class="history-metric">
                        <div class="history-metric-label">违约损失率 (LGD)</div>
                        <div class="history-metric-value">${item.lgd_estimate ? item.lgd_estimate.toFixed(1) + '%' : '-'}</div>
                    </div>
                    <div class="history-metric">
                        <div class="history-metric-label">贷款金额</div>
                        <div class="history-metric-value">${item.loan_amount ? item.loan_amount + '万' : '-'}</div>
                    </div>
                </div>
                <div class="history-card-footer">
                    <span class="history-type-tag">
                        <i class="fas fa-${typeIcon}"></i>
                        ${typeLabel}
                    </span>
                    <span class="history-action-btn">
                        查看详情 <i class="fas fa-arrow-right"></i>
                    </span>
                </div>
            </div>
        </div>
    `}).join('');
}

function getDecisionLabel(decision) {
    const labels = {
        'approved': '准入',
        'conditionally_approved': '有条件',
        'rejected': '拒绝',
        'buy': '买入',
        'sell': '卖出',
        'hold': '持有'
    };
    return labels[decision] || decision;
}

function filterHistory() {
    const search = document.getElementById('searchInput').value.toLowerCase();
    const cards = document.querySelectorAll('.history-card');
    cards.forEach(card => {
        const text = card.textContent.toLowerCase();
        card.style.display = text.includes(search) ? 'flex' : 'none';
    });
}

function viewHistoryDetail(id) {
    const item = historyData.find(h => h.id === id);
    if (!item || !item.full_data) return;

    const modalBody = document.getElementById('modalBody');
    modalBody.innerHTML = `
        <div class="modal-report">
            <h3>${item.enterprise_name}</h3>
            <div class="modal-meta">
                <span><i class="fas fa-calendar"></i> ${item.timestamp}</span>
                <span><i class="fas fa-money-bill"></i> ${item.loan_amount}万元</span>
            </div>
            <div class="report-section">
                <h4>风险评估</h4>
                <p>PD: ${item.pd_estimate}% | LGD: ${item.lgd_estimate}%</p>
            </div>
            <div class="report-section">
                <h4>财务分析</h4>
                <p>${item.full_data.financial_report || '-'}</p>
            </div>
            <div class="report-section">
                <h4>合规分析</h4>
                <p>${item.full_data.compliance_report || '-'}</p>
            </div>
            <div class="report-section">
                <h4>裁判意见</h4>
                <p>${item.full_data.judge_decision || '-'}</p>
            </div>
        </div>
    `;

    document.getElementById('detailModal').classList.add('active');
}

function closeModal() {
    document.getElementById('detailModal').classList.remove('active');
}

// ========================================
// 知识图谱
// ========================================
async function initKnowledgeGraph() {
    try {
        const response = await fetch('/api/graph/data');
        const result = await response.json();

        if (result.success) {
            fullGraphData = result.data;  // 保存完整数据
            graphData = result.data;
            renderGraph();
        }
    } catch (error) {
        console.error('Error loading graph:', error);
    }
}

// 设置展开层数
function setDepth(depth) {
    currentDepth = depth;

    // 更新按钮状态
    document.querySelectorAll('.depth-btn').forEach(btn => {
        btn.classList.remove('active');
        if (parseInt(btn.dataset.depth) === depth) {
            btn.classList.add('active');
        }
    });

    // 如果有搜索词，重新搜索
    const searchInput = document.getElementById('graphSearchInput');
    if (searchInput && searchInput.value.trim()) {
        searchGraphNode();
    }
}

// 搜索企业节点
function searchGraphNode() {
    const query = document.getElementById('graphSearchInput').value.trim().toLowerCase();

    if (!query || !fullGraphData) {
        // 如果没有搜索词，显示全部数据
        graphData = fullGraphData;
        renderGraph();
        return;
    }

    // 找到匹配的节点
    const matchedNodes = fullGraphData.nodes.filter(n =>
        n.name.toLowerCase().includes(query) ||
        (n.code && n.code.toLowerCase().includes(query))
    );

    if (matchedNodes.length === 0) {
        alert('未找到匹配的企业');
        return;
    }

    // 收集相关节点（按层级展开）
    const relatedNodeIds = new Set();
    matchedNodes.forEach(n => relatedNodeIds.add(n.id));

    // 按层级展开
    for (let level = 0; level < currentDepth; level++) {
        const currentLevelNodes = new Set(relatedNodeIds);
        fullGraphData.links.forEach(link => {
            const sourceId = link.source.id || link.source;
            const targetId = link.target.id || link.target;

            if (currentLevelNodes.has(sourceId)) {
                relatedNodeIds.add(targetId);
            }
            if (currentLevelNodes.has(targetId)) {
                relatedNodeIds.add(sourceId);
            }
        });
    }

    // 筛选节点和关系
    const filteredNodes = fullGraphData.nodes.filter(n => relatedNodeIds.has(n.id));
    const filteredLinks = fullGraphData.links.filter(link => {
        const sourceId = link.source.id || link.source;
        const targetId = link.target.id || link.target;
        return relatedNodeIds.has(sourceId) && relatedNodeIds.has(targetId);
    });

    // 更新图谱数据
    graphData = {
        nodes: filteredNodes,
        links: filteredLinks,
        categories: fullGraphData.categories,
        stats: {
            totalNodes: filteredNodes.length,
            totalLinks: filteredLinks.length
        }
    };

    renderGraph();

    // 显示第一个匹配节点的信息
    showNodeInfo(matchedNodes[0]);
}

function renderGraph() {
    const container = document.getElementById('graphCanvas');
    if (!container || !graphData) return;

    const width = container.clientWidth;
    const height = container.clientHeight || 500;

    // 清除现有SVG
    container.innerHTML = '';

    const svg = d3.select('#graphCanvas')
        .append('svg')
        .attr('width', width)
        .attr('height', height);

    // 定义颜色 - 根据类别
    const colorScale = d3.scaleOrdinal()
        .domain([0, 1, 2])
        .range(['#2c5282', '#38a169', '#d69e2e']);  // 上市公司-蓝色, 供应商-绿色, 客户-黄色

    // 创建力导向图
    graphSimulation = d3.forceSimulation(graphData.nodes)
        .force('link', d3.forceLink(graphData.links).id(d => d.id || d.name))
        .force('charge', d3.forceManyBody().strength(-200))
        .force('center', d3.forceCenter(width / 2, height / 2))
        .force('collision', d3.forceCollide().radius(30));

    // 绘制连线
    const link = svg.append('g')
        .selectAll('line')
        .data(graphData.links)
        .enter().append('line')
        .attr('stroke', d => d.relation === '采购' ? '#38a169' : '#d69e2e')
        .attr('stroke-opacity', 0.5)
        .attr('stroke-width', 1.5);

    // 绘制节点
    const node = svg.append('g')
        .selectAll('circle')
        .data(graphData.nodes)
        .enter().append('circle')
        .attr('r', d => d.category === 0 ? 12 : 8)  // 上市公司节点更大
        .attr('fill', d => colorScale(d.category))
        .attr('stroke', '#fff')
        .attr('stroke-width', 2)
        .call(d3.drag()
            .on('start', dragstarted)
            .on('drag', dragged)
            .on('end', dragended))
        .on('click', (event, d) => showNodeInfo(d));

    // 节点标签 - 只显示上市公司名称
    const label = svg.append('g')
        .selectAll('text')
        .data(graphData.nodes)
        .enter().append('text')
        .text(d => d.category === 0 ? d.name : '')  // 只显示上市公司标签
        .attr('font-size', 10)
        .attr('dx', 15)
        .attr('dy', 4)
        .attr('fill', '#333');

    // 更新统计
    document.getElementById('nodeCount').textContent = graphData.nodes.length;
    document.getElementById('linkCount').textContent = graphData.links.length;

    // tick函数
    graphSimulation.on('tick', () => {
        link
            .attr('x1', d => d.source.x)
            .attr('y1', d => d.source.y)
            .attr('x2', d => d.target.x)
            .attr('y2', d => d.target.y);

        node
            .attr('cx', d => d.x)
            .attr('cy', d => d.y);

        label
            .attr('x', d => d.x)
            .attr('y', d => d.y);
    });
}

function showNodeInfo(node) {
    const panel = document.getElementById('nodeInfoPanel');
    const typeNames = {0: '上市公司', 1: '供应商', 2: '客户'};

    // 查找该节点的所有关系
    const relations = [];
    if (fullGraphData) {
        fullGraphData.links.forEach(link => {
            const sourceId = link.source.id || link.source;
            const targetId = link.target.id || link.target;

            if (sourceId === node.id) {
                relations.push({type: link.relation, target: targetId, direction: '出'});
            }
            if (targetId === node.id) {
                relations.push({type: link.relation, target: sourceId, direction: '入'});
            }
        });
    }

    panel.innerHTML = `
        <div class="node-info-content">
            <h4>${node.name}</h4>
            <p><strong>类型：</strong>${typeNames[node.category] || node.type}</p>
            ${node.code ? `<p><strong>股票代码：</strong>${node.code}</p>` : ''}
            <p><strong>关联企业数：</strong>${relations.length}</p>
            ${relations.length > 0 ? `
                <div class="node-relations">
                    <strong>主要关系：</strong>
                    <ul>
                        ${relations.slice(0, 5).map(r => `<li>${r.type} → ${r.target.length > 10 ? r.target.substring(0, 10) + '...' : r.target}</li>`).join('')}
                    </ul>
                </div>
            ` : ''}
        </div>
    `;
}

function dragstarted(event) {
    if (!event.active) graphSimulation.alphaTarget(0.3).restart();
    event.subject.fx = event.subject.x;
    event.subject.fy = event.subject.y;
}

function dragged(event) {
    event.subject.fx = event.x;
    event.subject.fy = event.y;
}

function dragended(event) {
    if (!event.active) graphSimulation.alphaTarget(0);
    event.subject.fx = null;
    event.subject.fy = null;
}

function handleGraphSearchKeypress(event) {
    if (event.key === 'Enter') {
        searchGraphNode();
    }
}

function zoomIn() {
    // 实现放大
}

function zoomOut() {
    // 实现缩小
}

function resetGraph() {
    if (graphSimulation) {
        graphSimulation.alpha(1).restart();
    }
}

// ========================================
// 全局聊天助手
// ========================================
function initGlobalChat() {
    // 初始化
}

function toggleGlobalChat() {
    const sidebar = document.getElementById('globalChatSidebar');
    sidebar.classList.toggle('open');
    document.getElementById('chatBadge').style.display = 'none';
}

function clearChat() {
    document.getElementById('chatMessages').innerHTML = `
        <div class="chat-message assistant">
            <div class="message-avatar"><i class="fas fa-robot"></i></div>
            <div class="message-content">
                <p>您好！我是智能金融助手，可以为您解答信贷分析、股票分析、风险管理等方面的问题。</p>
            </div>
        </div>
    `;
    chatHistory = [];
}

function handleChatKeypress(event) {
    if (event.key === 'Enter') {
        sendChatMessage();
    }
}

async function sendChatMessage() {
    const input = document.getElementById('chatInput');
    const message = input.value.trim();
    if (!message) return;

    // 添加用户消息
    addChatMessage('user', message);
    input.value = '';

    try {
        const response = await fetch('/api/credit/chat', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ message, history: chatHistory })
        });

        const result = await response.json();
        if (result.success) {
            addChatMessage('assistant', result.response);
            chatHistory.push({ role: 'user', content: message });
            chatHistory.push({ role: 'assistant', content: result.response });
        }
    } catch (error) {
        addChatMessage('assistant', '抱歉，我遇到了一些问题，请稍后再试。');
    }
}

function addChatMessage(role, content) {
    const container = document.getElementById('chatMessages');
    const div = document.createElement('div');
    div.className = `chat-message ${role}`;
    div.innerHTML = `
        <div class="message-avatar">
            <i class="fas fa-${role === 'user' ? 'user' : 'robot'}"></i>
        </div>
        <div class="message-content">
            <p>${content}</p>
        </div>
    `;
    container.appendChild(div);
    container.scrollTop = container.scrollHeight;
}

function sendSuggestion(text) {
    document.getElementById('chatInput').value = text;
    sendChatMessage();
}

// ========================================
// 工具函数
// ========================================
function addLog(type, message) {
    const container = document.getElementById(`${type}LogContent`);
    if (container) {
        const time = new Date().toLocaleTimeString();
        container.innerHTML += `<div class="log-entry">[${time}] ${message}</div>`;
        container.scrollTop = container.scrollHeight;
    }
}

function showError(type, message) {
    alert(`错误: ${message}`);
}

function downloadCreditReport() {
    if (!creditResult) return;

    const report = `
智能信贷审贷分析报告
====================

企业名称：${creditResult.enterprise_name}
贷款金额：${creditResult.loan_amount}万元
贷款期限：${creditResult.loan_term}个月
担保方式：${creditResult.guarantee_type}

风险评估
--------
违约概率(PD)：${creditResult.pd_estimate}%
违约损失率(LGD)：${creditResult.lgd_estimate}%

审贷结论：${creditResult.final_decision}

财务分析报告
${creditResult.financial_report}

合规分析报告
${creditResult.compliance_report}

裁判意见
${creditResult.judge_decision}
    `;

    const blob = new Blob([report], { type: 'text/plain;charset=utf-8' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `信贷分析报告_${creditResult.enterprise_name}_${new Date().toISOString().split('T')[0]}.txt`;
    a.click();
    URL.revokeObjectURL(url);
}

// ========================================
// 研究资讯
// ========================================
let researchData = [
    {
        id: 1,
        category: 'policy',
        title: '央行发布新一轮信贷政策指导意见',
        summary: '人民银行发布关于加强小微企业信贷服务的指导意见，要求银行业金融机构进一步优化信贷结构，加大对小微企业的支持力度。',
        date: '2024-03-15',
        author: '金融研究部',
        views: 1256
    },
    {
        id: 2,
        category: 'risk',
        title: '房地产企业信用风险评估报告',
        summary: '本报告分析了当前房地产市场环境下主要房企的信用风险状况，提出了风险识别和防范的建议措施。',
        date: '2024-03-14',
        author: '风险管理部',
        views: 892
    },
    {
        id: 3,
        category: 'market',
        title: '2024年一季度信贷市场分析',
        summary: '一季度信贷投放整体平稳，企业贷款需求回升，个人消费贷款增速放缓。预计二季度信贷结构将进一步优化。',
        date: '2024-03-12',
        author: '市场分析部',
        views: 1534
    },
    {
        id: 4,
        category: 'case',
        title: '某制造企业信贷审贷案例分析',
        summary: '通过一个典型制造企业的信贷审贷案例，深入分析红蓝对抗机制在风险评估中的应用效果。',
        date: '2024-03-10',
        author: '案例研究部',
        views: 678
    },
    {
        id: 5,
        category: 'policy',
        title: '绿色信贷政策解读与实践',
        summary: '解读国家绿色信贷政策要点，分析银行业在绿色金融领域的创新实践和未来发展方向。',
        date: '2024-03-08',
        author: '政策研究部',
        views: 945
    }
];

function searchResearch() {
    const query = document.getElementById('researchSearchInput').value.toLowerCase();
    const filtered = researchData.filter(item =>
        item.title.toLowerCase().includes(query) ||
        item.summary.toLowerCase().includes(query)
    );
    renderResearchList(filtered);
}

function renderResearchList(data = researchData) {
    const container = document.getElementById('researchList');
    if (!container) return;

    const categoryLabels = {
        'policy': '政策解读',
        'market': '市场分析',
        'risk': '风险研究',
        'case': '案例分析'
    };

    if (data.length === 0) {
        container.innerHTML = `
            <div class="empty-state" style="padding: 60px;">
                <div class="empty-icon"><i class="fas fa-search"></i></div>
                <h3 style="color: var(--text-muted);">未找到相关资讯</h3>
            </div>
        `;
        return;
    }

    container.innerHTML = data.map(item => `
        <div class="research-card" onclick="viewResearchDetail(${item.id})">
            <div class="research-card-content">
                <div class="research-card-meta">
                    <span class="research-card-category ${item.category}">${categoryLabels[item.category]}</span>
                    <span class="research-card-date">${item.date}</span>
                </div>
                <h3 class="research-card-title">${item.title}</h3>
                <p class="research-card-summary">${item.summary}</p>
                <div class="research-card-footer">
                    <span class="research-card-author">
                        <i class="fas fa-user-circle"></i>
                        ${item.author}
                    </span>
                    <span class="research-card-stats">
                        <span class="research-card-stat">
                            <i class="fas fa-eye"></i> ${item.views}
                        </span>
                    </span>
                </div>
            </div>
        </div>
    `).join('');
}

function loadMoreResearch() {
    // 模拟加载更多
    const btn = document.getElementById('loadMoreBtn');
    btn.innerHTML = '<i class="fas fa-spinner fa-spin"></i> 加载中...';
    setTimeout(() => {
        btn.innerHTML = '<i class="fas fa-check"></i> 已加载全部';
        btn.disabled = true;
    }, 1000);
}

function viewResearchDetail(id) {
    const item = researchData.find(r => r.id === id);
    if (!item) return;

    const modalBody = document.getElementById('modalBody');
    modalBody.innerHTML = `
        <div class="modal-report">
            <h3>${item.title}</h3>
            <div class="modal-meta">
                <span><i class="fas fa-calendar"></i> ${item.date}</span>
                <span><i class="fas fa-user"></i> ${item.author}</span>
                <span><i class="fas fa-eye"></i> ${item.views}</span>
            </div>
            <div class="report-section">
                <p>${item.summary}</p>
            </div>
            <div class="report-section">
                <p>详细内容正在加载中...</p>
            </div>
        </div>
    `;

    document.getElementById('detailModal').classList.add('active');
}

function initResearchTabs() {
    document.querySelectorAll('.research-tab').forEach(tab => {
        tab.addEventListener('click', function() {
            document.querySelectorAll('.research-tab').forEach(t => t.classList.remove('active'));
            this.classList.add('active');

            const category = this.dataset.category;
            if (category === 'all') {
                renderResearchList();
            } else {
                const filtered = researchData.filter(item => item.category === category);
                renderResearchList(filtered);
            }
        });
    });
}
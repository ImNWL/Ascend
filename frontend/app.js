const API_BASE = 'http://localhost:8000';

let priceChart = null;
let rsiChart = null;

// 缩放控制函数
function resetZoom(chartType) {
    if (chartType === 'price' && priceChart) {
        priceChart.resetZoom();
    } else if (chartType === 'rsi' && rsiChart) {
        rsiChart.resetZoom();
    }
}

function zoomIn(chartType) {
    if (chartType === 'price' && priceChart) {
        priceChart.zoom(1.1);
    } else if (chartType === 'rsi' && rsiChart) {
        rsiChart.zoom(1.1);
    }
}

function zoomOut(chartType) {
    if (chartType === 'price' && priceChart) {
        priceChart.zoom(0.9);
    } else if (chartType === 'rsi' && rsiChart) {
        rsiChart.zoom(0.9);
    }
}

// 页面加载后自动分析TQQQ
window.addEventListener('load', () => {
    analyze();
});

// 回车键触发
document.getElementById('stockCode').addEventListener('keypress', (e) => {
    if (e.key === 'Enter') analyze();
});

async function analyze() {
    const stockCode = document.getElementById('stockCode').value.trim();
    if (!stockCode) {
        showError('请输入股票代码');
        return;
    }

    showLoading();
    hideError();
    hideResults();

    try {
        const response = await fetch(
            `${API_BASE}/api/stocks/${stockCode}?period=max&interval=1wk`
        );

        if (!response.ok) {
            const error = await response.json();
            throw new Error(error.detail || '获取数据失败');
        }

        const data = await response.json();
        displayResults(data);
    } catch (error) {
        showError(error.message);
    } finally {
        hideLoading();
    }
}

function displayResults(data) {
    // 只显示股票名称
    document.getElementById('stockName').textContent = 
        `${data.stock_name} (${data.stock_code})`;
    document.getElementById('latestData').innerHTML = '';

    // 绘制图表
    drawCharts(data);
    
    // 显示结果
    document.getElementById('results').classList.remove('hidden');
}

// 自定义蜡烛图插件
const candlestickPlugin = {
    id: 'candlestick',
    afterDatasetsDraw(chart, args, options) {
        const {ctx, chartArea: {left, right, top, bottom}, scales: {x, y}} = chart;
        const meta = chart.getDatasetMeta(0);
        
        if (!meta || !meta.data) return;
        
        const candleData = chart.config.data.datasets[0].candleData;
        if (!candleData) return;
        
        const barWidth = (right - left) / candleData.length * 0.7;
        
        candleData.forEach((candle, index) => {
            const xPos = x.getPixelForValue(index);
            const open = y.getPixelForValue(candle.open);
            const close = y.getPixelForValue(candle.close);
            const high = y.getPixelForValue(candle.high);
            const low = y.getPixelForValue(candle.low);
            
            const isUp = candle.close >= candle.open;
            const color = isUp ? '#26a69a' : '#ef5350';
            
            // 画上下影线
            ctx.strokeStyle = color;
            ctx.lineWidth = 1;
            ctx.beginPath();
            ctx.moveTo(xPos, high);
            ctx.lineTo(xPos, low);
            ctx.stroke();
            
            // 画实体
            ctx.fillStyle = color;
            const bodyTop = Math.min(open, close);
            const bodyHeight = Math.abs(close - open);
            ctx.fillRect(xPos - barWidth/2, bodyTop, barWidth, bodyHeight || 1);
        });
    }
};

function drawCharts(data) {
    const dates = data.data.map(d => d.date);
    
    // 准备蜡烛图数据
    const candleData = data.data.map(d => ({
        open: d.open,
        high: d.high,
        low: d.low,
        close: d.close
    }));
    
    // 为了定位，使用收盘价作为占位数据
    const closePrices = data.data.map(d => d.close);
    
    // SMA数据
    const sma10 = data.data.map(d => d.sma_10);
    const sma20 = data.data.map(d => d.sma_20);
    const sma40 = data.data.map(d => d.sma_40);

    // 价格图表 - 蜡烛图 + SMA线
    if (priceChart) priceChart.destroy();
    const priceCtx = document.getElementById('priceChart').getContext('2d');
    priceChart = new Chart(priceCtx, {
        type: 'line',
        data: {
            labels: dates,
            datasets: [
                {
                    label: '价格',
                    data: closePrices,
                    candleData: candleData,  // 蜡烛图数据
                    borderColor: 'transparent',
                    backgroundColor: 'transparent',
                    pointRadius: 0,
                    pointHoverRadius: 5,
                    order: 2
                },
                {
                    label: 'SMA-10',
                    data: sma10,
                    borderColor: '#4CAF50',
                    borderWidth: 2,
                    pointRadius: 0,
                    pointHoverRadius: 5,
                    tension: 0.1,
                    fill: false,
                    order: 1
                },
                {
                    label: 'SMA-20',
                    data: sma20,
                    borderColor: '#FF9800',
                    borderWidth: 2,
                    pointRadius: 0,
                    pointHoverRadius: 5,
                    tension: 0.1,
                    fill: false,
                    order: 1
                },
                {
                    label: 'SMA-40',
                    data: sma40,
                    borderColor: '#f44336',
                    borderWidth: 2,
                    pointRadius: 0,
                    pointHoverRadius: 5,
                    tension: 0.1,
                    fill: false,
                    order: 1
                }
            ]
        },
        options: {
            responsive: true,
            maintainAspectRatio: true,
            interaction: {
                mode: 'index',
                intersect: false
            },
            plugins: {
                title: {
                    display: true,
                    text: '价格走势 & 移动平均线',
                    font: { size: 18, weight: 'bold' }
                },
                legend: {
                    position: 'top'
                },
                tooltip: {
                    position: 'nearest',
                    yAlign: 'bottom',
                    xAlign: 'center',
                    caretPadding: 50,
                    callbacks: {
                        label: function(context) {
                            const dataIndex = context.dataIndex;
                            const d = data.data[dataIndex];
                            
                            if (context.dataset.label === '价格') {
                                return [
                                    `开: $${d.open.toFixed(2)}`,
                                    `高: $${d.high.toFixed(2)}`,
                                    `低: $${d.low.toFixed(2)}`,
                                    `收: $${d.close.toFixed(2)}`
                                ];
                            } else if (context.dataset.label.startsWith('SMA')) {
                                const value = context.parsed.y;
                                return value ? `${context.dataset.label}: $${value.toFixed(2)}` : null;
                            }
                            return null;
                        }
                    }
                }
            },
            scales: {
                x: {
                    display: true,
                    ticks: {
                        maxTicksLimit: 20
                    }
                },
                y: {
                    display: true,
                    title: {
                        display: true,
                        text: '价格 ($)'
                    }
                }
            }
        },
        plugins: [
            candlestickPlugin,
            {
                id: 'zoom',
                zoom: {
                    wheel: {
                        enabled: true,
                        speed: 0.1
                    },
                    pinch: {
                        enabled: true
                    },
                    mode: 'x'
                },
                pan: {
                    enabled: true,
                    mode: 'x',
                    modifierKey: 'ctrl'
                },
                limits: {
                    x: {min: 'original', max: 'original'}
                }
            }
        ]
    });

    // RSI图表
    if (rsiChart) rsiChart.destroy();
    const rsiCtx = document.getElementById('rsiChart').getContext('2d');
    rsiChart = new Chart(rsiCtx, {
        type: 'line',
        data: {
            labels: dates,
            datasets: [
                {
                    label: 'RSI',
                    data: data.data.map(d => d.rsi),
                    borderColor: '#9C27B0',
                    backgroundColor: 'rgba(156, 39, 176, 0.1)',
                    borderWidth: 2,
                    pointRadius: 0,
                    pointHoverRadius: 5,
                    tension: 0.1,
                    fill: true
                }
            ]
        },
        options: {
            responsive: true,
            maintainAspectRatio: true,
            interaction: {
                mode: 'index',
                intersect: false
            },
            plugins: {
                title: {
                    display: true,
                    text: 'RSI 相对强弱指标',
                    font: { size: 18, weight: 'bold' }
                },
                legend: {
                    position: 'top'
                },
                tooltip: {
                    position: 'nearest',
                    yAlign: 'bottom',
                    xAlign: 'center',
                    caretPadding: 50,
                    callbacks: {
                        label: function(context) {
                            const value = context.parsed.y;
                            return value ? `RSI: ${value.toFixed(2)}` : 'RSI: N/A';
                        }
                    }
                }
            },
            scales: {
                x: {
                    display: true,
                    ticks: {
                        maxTicksLimit: 20
                    }
                },
                y: {
                    display: true,
                    min: 0,
                    max: 100,
                    title: {
                        display: true,
                        text: 'RSI'
                    },
                    grid: {
                        drawOnChartArea: true,
                        color: function(context) {
                            if (context.tick.value === 70) {
                                return 'rgba(255, 0, 0, 0.3)';
                            } else if (context.tick.value === 30) {
                                return 'rgba(0, 255, 0, 0.3)';
                            }
                            return 'rgba(0, 0, 0, 0.1)';
                        },
                        lineWidth: function(context) {
                            if (context.tick.value === 70 || context.tick.value === 30) {
                                return 2;
                            }
                            return 1;
                        }
                    }
                }
            }
        },
        plugins: [
            {
                id: 'zoom',
                zoom: {
                    wheel: {
                        enabled: true,
                        speed: 0.1
                    },
                    pinch: {
                        enabled: true
                    },
                    mode: 'x'
                },
                pan: {
                    enabled: true,
                    mode: 'x',
                    modifierKey: 'ctrl'
                },
                limits: {
                    x: {min: 'original', max: 'original'}
                }
            }
        ]
    });
}

function showLoading() {
    document.getElementById('loading').classList.remove('hidden');
}

function hideLoading() {
    document.getElementById('loading').classList.add('hidden');
}

function showError(message) {
    const errorDiv = document.getElementById('error');
    errorDiv.textContent = message;
    errorDiv.classList.remove('hidden');
}

function hideError() {
    document.getElementById('error').classList.add('hidden');
}

function hideResults() {
    document.getElementById('results').classList.add('hidden');
}

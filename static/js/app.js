/**
 * Financial Dashboard - Main Application Logic
 */

// DOM Elements
const tickerInput = document.getElementById('ticker');
const daysBackInput = document.getElementById('days-back');
const loadDataBtn = document.getElementById('load-data-btn');
const loading = document.getElementById('loading');
const errorMessage = document.getElementById('error-message');
const dashboardContent = document.getElementById('dashboard-content');
const metricsGrid = document.getElementById('metrics-grid');
const returnsChart = document.getElementById('returns-chart');
const garchForecast = document.getElementById('garch-forecast');
const modelInfo = document.getElementById('model-info');

// API Base URL
const API_BASE = window.location.origin;

// Event Listeners
loadDataBtn.addEventListener('click', loadDashboardData);

// Allow Enter key to trigger load
tickerInput.addEventListener('keypress', (e) => {
    if (e.key === 'Enter') loadDashboardData();
});

daysBackInput.addEventListener('keypress', (e) => {
    if (e.key === 'Enter') loadDashboardData();
});

/**
 * Main function to load all dashboard data
 */
async function loadDashboardData() {
    const ticker = tickerInput.value.trim().toUpperCase();
    const daysBack = parseInt(daysBackInput.value) || 365;

    if (!ticker) {
        showError('Please enter a stock ticker');
        return;
    }

    // Show loading, hide content and errors
    loading.classList.add('active');
    dashboardContent.classList.remove('active');
    errorMessage.classList.remove('active');
    loadDataBtn.disabled = true;

    try {
        // Fetch all data in parallel
        const [stockData, metrics, garch] = await Promise.all([
            fetchStockData(ticker, daysBack),
            fetchPerformanceMetrics(ticker, daysBack),
            fetchGARCHForecast(ticker, daysBack)
        ]);

        // Render all components
        renderMetrics(metrics, stockData);
        renderTradingViewWidget(ticker);
        renderReturnsChart(stockData, garch); // Pass GARCH data
        renderGARCHForecast(garch);

        // Show dashboard
        dashboardContent.classList.add('active');

    } catch (error) {
        showError(error.message);
    } finally {
        loading.classList.remove('active');
        loadDataBtn.disabled = false;
    }
}

/**
 * Fetch stock data from API
 */
async function fetchStockData(ticker, daysBack) {
    const response = await fetch(`${API_BASE}/api/stock-data?ticker=${ticker}&days_back=${daysBack}`);

    if (!response.ok) {
        const error = await response.json();
        throw new Error(error.error || 'Error loading data');
    }

    return await response.json();
}

/**
 * Fetch performance metrics from API
 */
async function fetchPerformanceMetrics(ticker, daysBack) {
    const response = await fetch(`${API_BASE}/api/performance-metrics?ticker=${ticker}&days_back=${daysBack}`);

    if (!response.ok) {
        const error = await response.json();
        throw new Error(error.error || 'Error calculating metrics');
    }

    return await response.json();
}

/**
 * Fetch GARCH forecast from API
 */
async function fetchGARCHForecast(ticker, daysBack) {
    const response = await fetch(`${API_BASE}/api/garch-forecast?ticker=${ticker}&days_back=${daysBack}`);

    if (!response.ok) {
        const error = await response.json();
        throw new Error(error.error || 'Error forecasting GARCH');
    }

    return await response.json();
}

/**
 * Render performance metrics cards
 */
function renderMetrics(metrics, stockData) {
    const metricCards = [
        {
            label: 'Live price',
            value: stockData.current_price ? `$${stockData.current_price.toFixed(2)}` : 'N/A',
            description: 'Live price',
            positive: true
        },
        {
            label: 'Sharpe ratio',
            value: metrics.sharpe_ratio !== null ? metrics.sharpe_ratio.toFixed(3) : 'N/A',
            description: 'Sharpe ratio',
            positive: metrics.sharpe_ratio > 0
        },
        {
            label: 'Sortino ratio',
            value: metrics.sortino_ratio !== null ? metrics.sortino_ratio.toFixed(3) : 'N/A',
            description: 'Sortino ratio',
            positive: metrics.sortino_ratio > 0
        },
        {
            label: 'Cumulative return',
            value: metrics.cumulative_return !== null ? `${metrics.cumulative_return.toFixed(2)}%` : 'N/A',
            description: 'Cumulative return',
            positive: metrics.cumulative_return > 0
        },
        {
            label: 'Annualized volatility',
            value: metrics.volatility !== null ? `${metrics.volatility.toFixed(2)}%` : 'N/A',
            description: 'Annualized volatility',
            positive: false
        },
        {
            label: 'Maximum drawdown',
            value: metrics.max_drawdown !== null ? `${metrics.max_drawdown.toFixed(2)}%` : 'N/A',
            description: 'Maximum drawdown',
            positive: false
        }
    ];

    metricsGrid.innerHTML = metricCards.map(card => `
        <div class="metric-card">
            <div class="metric-label">${card.label}</div>
            <div class="metric-value ${card.positive && card.value !== 'N/A' ? (parseFloat(card.value) > 0 ? 'positive' : 'negative') : ''}">
                ${card.value}
            </div>
            <div class="metric-description">${card.description}</div>
        </div>
    `).join('');
}

/**
 * Render TradingView Widget
 */
function renderTradingViewWidget(ticker) {
    // Clear previous widget if any
    document.getElementById('tradingview_widget').innerHTML = '';

    new TradingView.widget({
        "width": "100%",
        "height": "100%",
        "symbol": ticker,
        "interval": "D",
        "timezone": "Etc/UTC",
        "theme": "dark",
        "style": "1",
        "locale": "en", // Changed to English
        "toolbar_bg": "#f1f3f6",
        "enable_publishing": false,
        "allow_symbol_change": true,
        "container_id": "tradingview_widget",
        "hide_side_toolbar": true,
        "details": true,
        "hotlist": true,
        "calendar": true,
        "studies": [
            "BB@tv-basicstudies"
        ]
    });
}

/**
 * Render daily returns chart using Plotly
 */
/**
 * Render Volatility Comparison Chart
 * Compares Absolute Returns (Realized Volatility Proxy) vs GARCH Forecast
 */
function renderReturnsChart(data, garchData) {
    // Calculate Absolute Returns (Realized Volatility Proxy)
    const absReturns = data.returns.map(r => Math.abs(r));

    const traces = [
        {
            x: data.dates,
            y: absReturns,
            type: 'bar',
            name: 'Realized Volatility (|Returns|)',
            marker: {
                color: 'rgba(255, 255, 255, 0.2)', // Subtle gray for background context
                line: { width: 0 }
            }
        }
    ];

    // Add GARCH Conditional Volatility if available
    if (garchData && garchData.conditional_volatility) {
        // Align data (GARCH might have dropped initial NaNs)
        const lenDiff = data.dates.length - garchData.conditional_volatility.length;
        const alignedDates = lenDiff > 0 ? data.dates.slice(lenDiff) : data.dates;

        traces.push({
            x: alignedDates,
            y: garchData.conditional_volatility,
            type: 'scatter',
            mode: 'lines',
            name: 'GARCH Volatility (Estimated)',
            line: {
                color: '#ff8c00', // Bloomberg Orange
                width: 2
            }
        });
    }

    const layout = {
        paper_bgcolor: 'rgba(0,0,0,0)',
        plot_bgcolor: 'rgba(0,0,0,0)',
        font: {
            color: '#ffffff',
            family: 'Inter, sans-serif'
        },
        xaxis: {
            title: 'Date',
            gridcolor: 'rgba(255, 140, 0, 0.1)',
            showgrid: true
        },
        yaxis: {
            title: 'Volatility (%)',
            gridcolor: 'rgba(255, 140, 0, 0.1)',
            showgrid: true,
            zeroline: true,
            zerolinecolor: 'rgba(255, 140, 0, 0.3)',
            zerolinewidth: 2
        },
        hovermode: 'x unified',
        hoverlabel: {
            bgcolor: '#1e1e1e',
            bordercolor: '#ff8c00',
            font: {
                color: '#ffffff',
                family: 'Inter, sans-serif'
            }
        },
        margin: { t: 40, r: 20, b: 60, l: 60 },
        legend: {
            orientation: 'h',
            y: 1.1,
            font: {
                color: '#ffffff'
            }
        }
    };

    const config = {
        responsive: true,
        displayModeBar: true,
        displaylogo: false,
        modeBarButtonsToRemove: ['select2d', 'lasso2d']
    };

    Plotly.newPlot(returnsChart, traces, layout, config);
}

function renderGARCHForecast(data) {
    if (!data.success) {
        garchForecast.innerHTML = `
            <div style="grid-column: 1 / -1; padding: 2rem; text-align: center; color: var(--accent-danger);">
                <p>❌ ${data.error}</p>
            </div>
        `;
        modelInfo.innerHTML = '';
        return;
    }

    garchForecast.innerHTML = `
        <div class="forecast-item">
            <div class="forecast-label">Forecast Volatility (1 day)</div>
            <div class="forecast-value">${data.forecast_volatility_pct.toFixed(4)}%</div>
        </div>
        <div class="forecast-item">
            <div class="forecast-label">Annualized Volatility</div>
            <div class="forecast-value">${data.annualized_volatility_pct.toFixed(2)}%</div>
        </div>
    `;

    // Display model parameters
    const params = data.model_parameters;
    const paramsList = Object.entries(params)
        .map(([key, value]) => `<strong>${key}:</strong> ${value.toFixed(6)}`)
        .join(' | ');

    modelInfo.innerHTML = `
        <strong>${data.model_type}(${data.model_order.p},${data.model_order.q})</strong> - ${data.distribution}<br>
        ${data.num_observations} observations<br>
        Parameters: ${paramsList}
    `;

    // Render Diagnostics if data is available
    if (data.std_resid && data.returns) {
        renderDiagnostics(data);
    }
}

/**
 * Render Diagnostic Charts (Distribution & QQ Plot)
 */
function renderDiagnostics(data) {
    // 1. Distribution Chart (Standardized Residuals vs Fitted Distribution)
    // We use standardized residuals because that's what the GARCH model fits (D(0,1))

    const distTraces = [
        {
            x: data.std_resid,
            type: 'histogram',
            histnorm: 'probability density',
            name: 'Standardized Residuals',
            marker: { color: 'rgba(255, 255, 255, 0.3)', opacity: 0.7 }
        },
        {
            x: data.pdf_data.x,
            y: data.pdf_data.normal_pdf,
            type: 'scatter',
            mode: 'lines',
            name: 'Normal Dist. (0,1)',
            line: { color: '#00ff00', width: 2, dash: 'dash' }
        },
        {
            x: data.pdf_data.x,
            y: data.pdf_data.fitted_pdf,
            type: 'scatter',
            mode: 'lines',
            name: `GARCH Dist. (${data.distribution})`,
            line: { color: '#ff8c00', width: 3 }
        }
    ];

    const distLayout = {
        title: {
            text: 'Residuals Distribution',
            font: { color: '#ffffff', size: 14 }
        },
        paper_bgcolor: 'rgba(0,0,0,0)',
        plot_bgcolor: 'rgba(0,0,0,0)',
        font: { color: '#ffffff', family: 'Inter, sans-serif' },
        xaxis: { title: 'Standardized Residuals (σ)', gridcolor: 'rgba(255, 140, 0, 0.1)' },
        yaxis: { title: 'Density', gridcolor: 'rgba(255, 140, 0, 0.1)' },
        showlegend: true,
        legend: { orientation: 'h', y: 1.1, font: { color: '#ffffff' } },
        margin: { t: 40, r: 20, b: 40, l: 40 },
        hoverlabel: { bgcolor: '#1e1e1e', font: { color: '#ffffff' } }
    };

    Plotly.newPlot('distribution-chart', distTraces, distLayout, { responsive: true, displayModeBar: false });

    // 2. Q-Q Plot (Standardized Residuals vs Theoretical Quantiles)
    // Sort residuals
    const sortedResid = [...data.std_resid].sort((a, b) => a - b);
    const n = sortedResid.length;

    // Generate theoretical quantiles (Normal approximation for simplicity)
    const theoreticalQ = [];
    for (let i = 0; i < n; i++) {
        const p = (i + 0.5) / n;
        theoreticalQ.push(inverseNormal(p));
    }

    const qqTraces = [
        {
            x: theoreticalQ,
            y: sortedResid,
            type: 'scatter',
            mode: 'markers',
            name: 'Residuals',
            marker: { color: '#00bfff', size: 4 }
        },
        {
            x: [Math.min(...theoreticalQ), Math.max(...theoreticalQ)],
            y: [Math.min(...theoreticalQ), Math.max(...theoreticalQ)],
            type: 'scatter',
            mode: 'lines',
            name: 'Reference (Normal)',
            line: { color: '#ff4500', width: 2 }
        }
    ];

    const qqLayout = {
        title: {
            text: 'Residuals Q-Q Plot',
            font: { color: '#ffffff', size: 14 }
        },
        paper_bgcolor: 'rgba(0,0,0,0)',
        plot_bgcolor: 'rgba(0,0,0,0)',
        font: { color: '#ffffff', family: 'Inter, sans-serif' },
        xaxis: { title: 'Theoretical Quantiles', gridcolor: 'rgba(255, 140, 0, 0.1)', zeroline: false },
        yaxis: { title: 'Empirical Quantiles', gridcolor: 'rgba(255, 140, 0, 0.1)', zeroline: false },
        showlegend: true,
        legend: { orientation: 'h', y: 1.1, font: { color: '#ffffff' } },
        margin: { t: 40, r: 20, b: 40, l: 40 },
        hoverlabel: { bgcolor: '#1e1e1e', font: { color: '#ffffff' } }
    };

    Plotly.newPlot('qq-plot', qqTraces, qqLayout, { responsive: true, displayModeBar: false });

    // 3. Volatility Distribution Chart (Histogram of Conditional Volatility)
    const volTraces = [
        {
            x: data.conditional_volatility,
            type: 'histogram',
            name: 'Conditional Volatility',
            marker: { color: '#9370db', opacity: 0.7 } // Medium Purple
        }
    ];

    const volLayout = {
        title: {
            text: 'Volatility Distribution',
            font: { color: '#ffffff', size: 14 }
        },
        paper_bgcolor: 'rgba(0,0,0,0)',
        plot_bgcolor: 'rgba(0,0,0,0)',
        font: { color: '#ffffff', family: 'Inter, sans-serif' },
        xaxis: { title: 'Volatility (%)', gridcolor: 'rgba(255, 140, 0, 0.1)' },
        yaxis: { title: 'Frequency', gridcolor: 'rgba(255, 140, 0, 0.1)' },
        showlegend: false,
        margin: { t: 40, r: 20, b: 40, l: 40 },
        hoverlabel: { bgcolor: '#1e1e1e', font: { color: '#ffffff' } }
    };

    Plotly.newPlot('volatility-dist-chart', volTraces, volLayout, { responsive: true, displayModeBar: false });
}

// Helper: Inverse Normal Cumulative Distribution Function (Probit)
function inverseNormal(p) {
    var a1 = -39.6968302866538, a2 = 220.946098424521, a3 = -275.928510446969;
    var a4 = 138.357751867269, a5 = -30.6647980661472, a6 = 2.50662827745924;
    var b1 = -54.4760987982241, b2 = 161.585836858041, b3 = -155.698979859887;
    var b4 = 66.8013118877197, b5 = -13.2806815528857, c1 = -7.78489400243029e-03;
    var c2 = -0.322396458041136, c3 = -2.40075827716184, c4 = -2.54973253934373;
    var c5 = 4.37466414146497, c6 = 2.93816398269878, d1 = 7.78469570904146e-03;
    var d2 = 0.32246712907004, d3 = 2.445134137143, d4 = 3.75440866190742;
    var p_low = 0.02425, p_high = 1 - p_low;
    var q, r;
    if (0 < p && p < p_low) {
        q = Math.sqrt(-2 * Math.log(p));
        return (((((c1 * q + c2) * q + c3) * q + c4) * q + c5) * q + c6) /
            ((((d1 * q + d2) * q + d3) * q + d4) * q + 1);
    } else if (p_low <= p && p <= p_high) {
        q = p - 0.5;
        r = q * q;
        return (((((a1 * r + a2) * r + a3) * r + a4) * r + a5) * r + a6) * q /
            (((((b1 * r + b2) * r + b3) * r + b4) * r + b5) * r + 1);
    } else if (p_high < p && p < 1) {
        q = Math.sqrt(-2 * Math.log(1 - p));
        return -(((((c1 * q + c2) * q + c3) * q + c4) * q + c5) * q + c6) /
            ((((d1 * q + d2) * q + d3) * q + d4) * q + 1);
    }
}

/**
 * Show error message
 */
function showError(message) {
    errorMessage.textContent = `❌ ${message}`;
    errorMessage.classList.add('active');

    // Auto-hide after 5 seconds
    setTimeout(() => {
        errorMessage.classList.remove('active');
    }, 5000);
}

// Custom Resize Logic
document.addEventListener('DOMContentLoaded', () => {
    const resizeHandle = document.getElementById('resize-handle');
    const chartContainer = document.getElementById('tv-chart-container');

    if (resizeHandle && chartContainer) {
        let isResizing = false;
        let startY;
        let startHeight;
        let overlay;

        resizeHandle.addEventListener('mousedown', (e) => {
            isResizing = true;
            startY = e.clientY;
            startHeight = parseInt(document.defaultView.getComputedStyle(chartContainer).height, 10);

            // Create overlay to capture mouse events over iframe
            overlay = document.createElement('div');
            overlay.style.position = 'fixed';
            overlay.style.top = '0';
            overlay.style.left = '0';
            overlay.style.width = '100%';
            overlay.style.height = '100%';
            overlay.style.zIndex = '9999';
            overlay.style.cursor = 'ns-resize';
            document.body.appendChild(overlay);

            e.preventDefault(); // Prevent text selection
        });

        document.addEventListener('mousemove', (e) => {
            if (!isResizing) return;
            const dy = e.clientY - startY;
            chartContainer.style.height = `${startHeight + dy}px`;
        });

        document.addEventListener('mouseup', () => {
            if (isResizing) {
                isResizing = false;
                document.documentElement.style.cursor = '';
                if (overlay) {
                    document.body.removeChild(overlay);
                    overlay = null;
                }
            }
        });
    }

    // Optional: Auto-load default ticker
    // loadDashboardData();
});

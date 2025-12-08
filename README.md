![GARCH Preview](https://raw.githubusercontent.com/Lancelot-Dallain/Easy_GARCH/main/GARCH_photo.png)

# Easy GARCH - Financial Volatility Dashboard

A professional-grade financial dashboard for analyzing stock performance and forecasting volatility using advanced GARCH models. This application fetches real-time data, calculates key performance metrics, and provides sophisticated volatility forecasts to aid in risk management and trading decisions.

## 🚀 Features

### 📊 Real-time Market Data
*   **Live Stock Prices**: Fetches up-to-the-minute stock data via the Finnhub API.
*   **Interactive Charts**: Integrated TradingView widget for professional price analysis with Bollinger Bands and other indicators.
*   **Historical Data**: Analyze stock performance over customizable timeframes (e.g., last 1 year, 2 years).

### 📈 Advanced GARCH Modeling
*   **Automated Model Selection**: The system automatically selects the optimal GARCH model (Standard GARCH, GJR-GARCH, EGARCH) based on information criteria (AIC/BIC).
*   **Distribution Fitting**: Fits multiple error distributions (Normal, Student's t, Skewed Student's t) to accurately capture market nuances like fat tails and skewness.
*   **Volatility Forecasting**: Provides 1-day ahead volatility forecasts and annualized volatility estimates.

### 📉 Risk & Performance Metrics
*   **Key Ratios**: Calculates Sharpe Ratio, Sortino Ratio, and Maximum Drawdown.
*   **Volatility Analysis**: Compares realized volatility against GARCH-predicted volatility.
*   **Diagnostic Plots**:
    *   **Residual Analysis**: Histograms and Q-Q plots to verify model assumptions.
    *   **Volatility Distribution**: Visualizes the spread of conditional volatility over time.

### 🌍 Fully Localized
*   **English Interface**: Designed for a global audience with clear, English-language controls and explanations.

---

## 🛠️ Prerequisites

Before you begin, ensure you have the following installed:
*   **Python 3.8+**: [Download Python](https://www.python.org/downloads/)
*   **Git**: [Download Git](https://git-scm.com/downloads)

You will also need a **Finnhub API Key**:
1.  Go to [Finnhub.io](https://finnhub.io/).
2.  Register for a free account.
3.  Copy your API key from the dashboard.

---

## 📥 Installation

1.  **Clone the Repository**
    ```bash
    git clone https://github.com/yourusername/GARCH.git
    cd GARCH
    ```

2.  **Create a Virtual Environment** (Recommended)
    It's best practice to run this project in an isolated environment.
    *   **Windows**:
        ```bash
        python -m venv venv
        venv\Scripts\activate
        ```
    *   **macOS/Linux**:
        ```bash
        python3 -m venv venv
        source venv/bin/activate
        ```

3.  **Install Dependencies**
    ```bash
    pip install -r requirements.txt
    ```

---

## ⚙️ Configuration

Security is paramount. Never commit your API keys to version control. This project uses environment variables for configuration.

1.  **Set the Environment Variable**
    *   **Windows (Command Prompt)**:
        ```cmd
        set FINNHUB_API_KEY=your_actual_api_key_here
        ```
    *   **Windows (PowerShell)**:
        ```powershell
        $env:FINNHUB_API_KEY="your_actual_api_key_here"
        ```
    *   **macOS/Linux**:
        ```bash
        export FINNHUB_API_KEY=your_actual_api_key_here
        ```

    *Alternatively, you can create a `.env` file (if you install `python-dotenv`) or simply set it in your IDE's run configuration.*

2.  **Adjust Settings (Optional)**
    Open `config.py` to tweak default settings:
    *   `RISK_FREE_RATE`: Default is 4% (0.04).
    *   `DEFAULT_DAYS_BACK`: Default is 365 days.
    *   `MIN_GARCH_OBSERVATIONS`: Minimum data points required for modeling.

---

## 🖥️ Usage

1.  **Start the Application**
    Make sure your virtual environment is active and the API key is set.
    ```bash
    python app.py
    ```

2.  **Access the Dashboard**
    Open your web browser and navigate to:
    `http://127.0.0.1:5000/`

3.  **Analyze a Stock**
    *   Enter a valid ticker symbol (e.g., `AAPL`, `MSFT`, `GOOGL`) in the search bar.
    *   Click **"Load Data"**.
    *   The dashboard will populate with price charts, metrics, and GARCH volatility forecasts.

---

## 📂 Project Structure

```text
GARCH/
├── app.py              # Main Flask application entry point
├── config.py           # Configuration settings and environment variables
├── data_fetcher.py     # Logic for fetching data from Yahoo Finance & Finnhub
├── garch_model.py      # Core GARCH modeling and forecasting logic
├── metrics.py          # Calculation of financial performance metrics
├── requirements.txt    # List of Python dependencies
├── static/             # CSS, JavaScript, and images
│   ├── css/
│   └── js/
└── templates/          # HTML templates for the frontend
    └── index.html
```


"""
Configuration settings for the Financial Dashboard
"""

# Risk-free rate for Sharpe ratio calculation (annualized)
# Using US 10-year Treasury yield as proxy (adjust as needed)
RISK_FREE_RATE = 0.04  # 4%

# Default date range for historical data
DEFAULT_DAYS_BACK = 365  # 1 year of data

# GARCH model parameters
GARCH_P = 1  # GARCH order
GARCH_Q = 1  # ARCH order

# Minimum data points required for GARCH model
MIN_GARCH_OBSERVATIONS = 25

# Trading days per year for annualization
TRADING_DAYS_PER_YEAR = 252

# Flask settings
DEBUG = True
PORT = 5000
HOST = '127.0.0.1'

# API settings
CACHE_TIMEOUT = 300  # Cache data for 5 minutes

# Finnhub API Key
# REPLACE 'YOUR_API_KEY' WITH YOUR ACTUAL KEY OR SET THE ENVIRONMENT VARIABLE
import os
FINNHUB_API_KEY = os.getenv('FINNHUB_API_KEY')
if not FINNHUB_API_KEY:
    # You can raise an error here or handle it gracefully in the app
    # For now, we'll just print a warning
    print("WARNING: FINNHUB_API_KEY not found in environment variables.")

"""
Module to fetch stock data using a hybrid approach:
- Yahoo Finance for historical data (charts, metrics, GARCH)
- Finnhub for real-time current price
"""

import finnhub
import yfinance as yf
import pandas as pd
from datetime import datetime, timedelta
import config

class DataFetcher:
    """Fetches and manages stock data from Yahoo Finance and Finnhub"""
    
    def __init__(self):
        # Initialize Finnhub client
        self.finnhub_client = finnhub.Client(api_key=config.FINNHUB_API_KEY)
        
        self.cache = {}
        self.cache_time = {}
    
    def get_stock_data(self, ticker, days_back=None):
        """
        Fetch historical stock data for a given ticker from Yahoo Finance
        
        Args:
            ticker (str): Stock ticker symbol (e.g., 'AAPL')
            days_back (int): Number of days of historical data to fetch
        
        Returns:
            pd.DataFrame: DataFrame with Date, Open, High, Low, Close, Volume
        """
        if days_back is None:
            days_back = config.DEFAULT_DAYS_BACK
        
        ticker = ticker.upper().strip()
        cache_key = f"{ticker}_{days_back}"
        
        # Check cache
        if cache_key in self.cache:
            cache_age = (datetime.now() - self.cache_time[cache_key]).total_seconds()
            if cache_age < config.CACHE_TIMEOUT:
                return self.cache[cache_key].copy()
        
        try:
            # Calculate date range
            end_date = datetime.now()
            start_date = end_date - timedelta(days=days_back)
            
            # Fetch data from Yahoo Finance
            stock = yf.Ticker(ticker)
            df = stock.history(start=start_date, end=end_date)
            
            if df.empty:
                raise ValueError(f"No data available for ticker: {ticker}")
            
            # Reset index to make Date a column
            df = df.reset_index()
            
            # Keep only relevant columns
            columns_to_keep = ['Date', 'Open', 'High', 'Low', 'Close', 'Volume']
            df = df[columns_to_keep]
            
            # Ensure timezone naive datetime for consistency
            if df['Date'].dt.tz is not None:
                df['Date'] = df['Date'].dt.tz_localize(None)
            
            # Cache the data
            self.cache[cache_key] = df.copy()
            self.cache_time[cache_key] = datetime.now()
            
            return df
        
        except Exception as e:
            raise ValueError(f"Error fetching historical data for {ticker}: {str(e)}")
    
    def get_current_price(self, ticker):
        """
        Get the most recent closing price for a ticker from Finnhub (Real-time)
        
        Args:
            ticker (str): Stock ticker symbol
        
        Returns:
            float: Most recent price
        """
        try:
            ticker = ticker.upper().strip()
            # Finnhub quote endpoint: {'c': current, 'd': change, 'dp': percent change, 'h': high, 'l': low, 'o': open, 'pc': prev close}
            quote = self.finnhub_client.quote(ticker)
            
            if quote['c'] == 0 and quote['h'] == 0:
                 raise ValueError(f"No current price available for {ticker}")
                 
            return quote['c']
        except Exception as e:
            # Fallback to Yahoo Finance if Finnhub fails
            print(f"WARNING: Finnhub quote failed ({str(e)}), falling back to Yahoo Finance")
            try:
                stock = yf.Ticker(ticker)
                return stock.history(period='1d')['Close'].iloc[-1]
            except:
                raise ValueError(f"Error fetching current price for {ticker}")
    
    def validate_ticker(self, ticker):
        """
        Check if a ticker is valid using Finnhub
        """
        try:
            ticker = ticker.upper().strip()
            quote = self.finnhub_client.quote(ticker)
            return not (quote['c'] == 0 and quote['h'] == 0)
        except:
            # Fallback validation
            try:
                stock = yf.Ticker(ticker)
                return len(stock.history(period='1d')) > 0
            except:
                return False

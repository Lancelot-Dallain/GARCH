"""
Module to calculate performance metrics for stock data
"""

import pandas as pd
import numpy as np
import config


class PerformanceMetrics:
    """Calculate various performance metrics for stock returns"""
    
    @staticmethod
    def calculate_daily_returns(df):
        """
        Calculate daily percentage returns
        
        Args:
            df (pd.DataFrame): DataFrame with 'Close' column
        
        Returns:
            pd.Series: Daily percentage returns
        """
        return df['Close'].pct_change() * 100  # Convert to percentage
    
    @staticmethod
    def calculate_sharpe_ratio(returns, risk_free_rate=None):
        """
        Calculate Sharpe ratio (risk-adjusted return)
        
        Args:
            returns (pd.Series): Daily returns (in percentage)
            risk_free_rate (float): Annual risk-free rate (default from config)
        
        Returns:
            float: Sharpe ratio
        """
        if risk_free_rate is None:
            risk_free_rate = config.RISK_FREE_RATE
        
        # Remove NaN values
        returns = returns.dropna()
        
        if len(returns) < 2:
            return None
        
        # Convert annual risk-free rate to daily
        daily_rf = (1 + risk_free_rate) ** (1/config.TRADING_DAYS_PER_YEAR) - 1
        daily_rf_pct = daily_rf * 100  # Convert to percentage
        
        # Calculate excess returns
        excess_returns = returns - daily_rf_pct
        
        # Sharpe ratio = mean(excess returns) / std(returns)
        # Annualized by multiplying by sqrt(252)
        if returns.std() == 0:
            return None
        
        sharpe = (excess_returns.mean() / returns.std()) * np.sqrt(config.TRADING_DAYS_PER_YEAR)
        return sharpe
    
    @staticmethod
    def calculate_sortino_ratio(returns, risk_free_rate=None):
        """
        Calculate Sortino ratio (downside risk-adjusted return)
        
        Args:
            returns (pd.Series): Daily returns (in percentage)
            risk_free_rate (float): Annual risk-free rate (default from config)
        
        Returns:
            float: Sortino ratio
        """
        if risk_free_rate is None:
            risk_free_rate = config.RISK_FREE_RATE
        
        # Remove NaN values
        returns = returns.dropna()
        
        if len(returns) < 2:
            return None
        
        # Convert annual risk-free rate to daily
        daily_rf = (1 + risk_free_rate) ** (1/config.TRADING_DAYS_PER_YEAR) - 1
        daily_rf_pct = daily_rf * 100
        
        # Calculate excess returns
        excess_returns = returns - daily_rf_pct
        
        # Calculate downside returns (only negative returns)
        downside_returns = returns[returns < 0]
        
        if len(downside_returns) == 0 or downside_returns.std() == 0:
            return None
        
        # Sortino ratio = mean(excess returns) / std(downside returns)
        # Annualized by multiplying by sqrt(252)
        sortino = (excess_returns.mean() / downside_returns.std()) * np.sqrt(config.TRADING_DAYS_PER_YEAR)
        return sortino
    
    @staticmethod
    def calculate_max_drawdown(df):
        """
        Calculate maximum drawdown (largest peak-to-trough decline)
        
        Args:
            df (pd.DataFrame): DataFrame with 'Close' column
        
        Returns:
            float: Maximum drawdown as percentage
        """
        prices = df['Close']
        
        # Calculate cumulative maximum
        cummax = prices.cummax()
        
        # Calculate drawdown
        drawdown = (prices - cummax) / cummax * 100
        
        # Return maximum drawdown (most negative value)
        return drawdown.min()
    
    @staticmethod
    def calculate_volatility(returns):
        """
        Calculate annualized volatility
        
        Args:
            returns (pd.Series): Daily returns (in percentage)
        
        Returns:
            float: Annualized volatility as percentage
        """
        returns = returns.dropna()
        
        if len(returns) < 2:
            return None
        
        # Annualized volatility
        return returns.std() * np.sqrt(config.TRADING_DAYS_PER_YEAR)
    
    @staticmethod
    def calculate_cumulative_return(df):
        """
        Calculate cumulative return over the period
        
        Args:
            df (pd.DataFrame): DataFrame with 'Close' column
        
        Returns:
            float: Cumulative return as percentage
        """
        if len(df) < 2:
            return None
        
        first_price = df['Close'].iloc[0]
        last_price = df['Close'].iloc[-1]
        
        return ((last_price - first_price) / first_price) * 100
    
    @staticmethod
    def calculate_all_metrics(df):
        """
        Calculate all performance metrics
        
        Args:
            df (pd.DataFrame): DataFrame with price data
        
        Returns:
            dict: Dictionary with all metrics
        """
        returns = PerformanceMetrics.calculate_daily_returns(df)
        
        return {
            'sharpe_ratio': PerformanceMetrics.calculate_sharpe_ratio(returns),
            'sortino_ratio': PerformanceMetrics.calculate_sortino_ratio(returns),
            'max_drawdown': PerformanceMetrics.calculate_max_drawdown(df),
            'volatility': PerformanceMetrics.calculate_volatility(returns),
            'cumulative_return': PerformanceMetrics.calculate_cumulative_return(df),
            'num_observations': len(df)
        }

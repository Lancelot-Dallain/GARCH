"""
Flask application for Financial Dashboard
"""

from flask import Flask, render_template, jsonify, request
from flask_cors import CORS
import pandas as pd
import config
from data_fetcher import DataFetcher
from metrics import PerformanceMetrics
from garch_model import GARCHModel

app = Flask(__name__)
CORS(app)

# Initialize components
data_fetcher = DataFetcher()


@app.route('/')
def index():
    """Render main dashboard page"""
    return render_template('index.html')


@app.route('/api/stock-data', methods=['GET'])
def get_stock_data():
    """
    Fetch stock data from Yahoo Finance
    Query params: ticker, days_back (optional)
    """
    ticker = request.args.get('ticker')
    days_back = request.args.get('days_back', type=int)
    print(f"DEBUG: Received request for ticker={ticker}, days_back={days_back}")
    
    if not ticker:
        return jsonify({'error': 'Ticker symbol is required'}), 400
    
    try:
        df = data_fetcher.get_stock_data(ticker, days_back)
        
        # Try to get real-time price from Finnhub
        try:
            current_price = data_fetcher.get_current_price(ticker)
            # If we have a current price, we could append it or just send it as extra data
            # For now, let's just add it to the response metadata
            real_time_price = current_price
        except Exception as e:
            print(f"Warning: Could not fetch real-time price: {e}")
            real_time_price = None

        # Calculate daily returns
        df['Returns'] = PerformanceMetrics.calculate_daily_returns(df)
        
        # Convert DataFrame to JSON-friendly format
        data = {
            'ticker': ticker.upper(),
            'dates': df['Date'].dt.strftime('%Y-%m-%d').tolist(),
            'open': df['Open'].tolist(),
            'high': df['High'].tolist(),
            'low': df['Low'].tolist(),
            'close': df['Close'].tolist(),
            'volume': df['Volume'].tolist(),
            'returns': df['Returns'].fillna(0).tolist(),
            'current_price': real_time_price
        }
        
        return jsonify(data)
    
    except ValueError as e:
        return jsonify({'error': str(e)}), 404
    except Exception as e:
        return jsonify({'error': f'Internal server error: {str(e)}'}), 500


@app.route('/api/performance-metrics', methods=['GET'])
def get_performance_metrics():
    """
    Calculate performance metrics
    Query params: ticker, days_back (optional)
    """
    ticker = request.args.get('ticker')
    days_back = request.args.get('days_back', type=int)
    
    if not ticker:
        return jsonify({'error': 'Ticker symbol is required'}), 400
    
    try:
        df = data_fetcher.get_stock_data(ticker, days_back)
        metrics = PerformanceMetrics.calculate_all_metrics(df)
        
        # Format metrics for display
        formatted_metrics = {
            'ticker': ticker.upper(),
            'sharpe_ratio': round(metrics['sharpe_ratio'], 3) if metrics['sharpe_ratio'] is not None else None,
            'sortino_ratio': round(metrics['sortino_ratio'], 3) if metrics['sortino_ratio'] is not None else None,
            'max_drawdown': round(metrics['max_drawdown'], 2) if metrics['max_drawdown'] is not None else None,
            'volatility': round(metrics['volatility'], 2) if metrics['volatility'] is not None else None,
            'cumulative_return': round(metrics['cumulative_return'], 2) if metrics['cumulative_return'] is not None else None,
            'num_observations': metrics['num_observations']
        }
        
        return jsonify(formatted_metrics)
    
    except ValueError as e:
        return jsonify({'error': str(e)}), 404
    except Exception as e:
        return jsonify({'error': f'Internal server error: {str(e)}'}), 500


@app.route('/api/garch-forecast', methods=['GET'])
def get_garch_forecast():
    """
    Fit GARCH model and forecast volatility
    Query params: ticker, days_back (optional)
    """
    ticker = request.args.get('ticker')
    days_back = request.args.get('days_back', type=int)
    
    if not ticker:
        return jsonify({'error': 'Ticker symbol is required'}), 400
    
    try:
        df = data_fetcher.get_stock_data(ticker, days_back)
        returns = PerformanceMetrics.calculate_daily_returns(df)
        
        # Fit GARCH model
        garch = GARCHModel()
        result = garch.fit_and_forecast(returns)
        
        if not result['success']:
            return jsonify({
                'success': False,
                'error': result['error']
            })
        
        return jsonify({
            'success': True,
            'ticker': ticker.upper(),
            'forecast_volatility_pct': round(result['forecast'], 4),
            'annualized_volatility_pct': round(result['annualized_forecast'], 2),
            'model_parameters': result['parameters'],
            'aic': round(result['aic'], 2),
            'bic': round(result['bic'], 2),
            'num_observations': result['num_observations'],
            'model_order': result['model_order'],
            'model_type': result['model_type'],
            'distribution': result['distribution'],
            'conditional_volatility': result['conditional_volatility'],
            'std_resid': result['std_resid'],
            'returns': result['returns'],
            'pdf_data': result['pdf_data']
        })
    
    except ValueError as e:
        return jsonify({'error': str(e)}), 404
    except Exception as e:
        return jsonify({'error': f'Internal server error: {str(e)}'}), 500


if __name__ == '__main__':
    app.run(host=config.HOST, port=config.PORT, debug=config.DEBUG)

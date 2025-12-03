import pandas as pd
import numpy as np
from arch import arch_model
from config import GARCH_P, GARCH_Q, MIN_GARCH_OBSERVATIONS
from scipy.stats import skew, kurtosis

class GARCHModel:
    def __init__(self, p=GARCH_P, q=GARCH_Q):
        self.p = p
        self.q = q
        self.fitted_model = None

    def find_best_model(self, returns):
        """
        Finds the best GARCH-type model based on BIC.
        Analyzes distribution (fat tails, skew) and leverage effects.
        """
        best_bic = float('inf')
        best_model = None
        best_params = (1, 1)
        best_model_type = 'GARCH'
        best_dist = 'Normal'
        
        # 1. Analyze Distribution (for logging/info, but we'll test all anyway)
        # ret_skew = skew(returns)
        # ret_kurt = kurtosis(returns)
        
        # 2. Define Comprehensive Search Space
        # We always test all combinations to ensure the best fit and adaptation
        distributions = ['Normal', 't', 'skewt']
        model_types = ['GARCH', 'GJR-GARCH', 'EGARCH']
            
        # Grid Search
        # We keep p, q at (1,1) as it's the gold standard for daily financial data
        # allowing for robust convergence while capturing dynamics via model type and distribution.
        
        for m_type in model_types:
            for dist in distributions:
                try:
                    # Map model type to arch_model arguments
                    vol_model = m_type
                    if m_type == 'GJR-GARCH':
                        vol_model = 'GARCH'
                        o = 1 # Asymmetric term
                    else:
                        o = 0
                        
                    # Create model
                    if m_type == 'EGARCH':
                        am = arch_model(returns, vol='EGARCH', p=1, q=1, dist=dist.lower())
                    else:
                        am = arch_model(returns, vol='GARCH', p=1, o=o, q=1, dist=dist.lower())
                        
                    res = am.fit(disp='off')
                    
                    # Use BIC for model selection (penalizes complexity to avoid overfitting)
                    if res.bic < best_bic:
                        best_bic = res.bic
                        best_model = res
                        best_params = (1, 1)
                        best_model_type = m_type
                        best_dist = dist
                        
                except Exception as e:
                    continue
                    
        return best_model, best_params, best_model_type, best_dist

    def fit_and_forecast(self, returns):
        """
        Fits the optimized GARCH model and forecasts the next day's volatility.
        """
        # Drop NaNs from returns (e.g. first day of pct_change)
        returns = returns.dropna()
        
        # Returns are already in percentage from PerformanceMetrics.calculate_daily_returns
        # No need to multiply by 100 again
        
        if len(returns) < MIN_GARCH_OBSERVATIONS:
            raise ValueError(f"Not enough data points. Need at least {MIN_GARCH_OBSERVATIONS}.")

        # Find best model
        self.fitted_model, (self.p, self.q), model_type, dist = self.find_best_model(returns)
        
        if self.fitted_model is None:
             # Fallback to standard GARCH(1,1) Normal if optimization fails
             am = arch_model(returns, vol='Garch', p=1, o=0, q=1, dist='Normal')
             self.fitted_model = am.fit(disp='off')
             model_type = 'GARCH'
             dist = 'Normal'

        # Forecast
        forecast = self.fitted_model.forecast(horizon=1)
        
        # Extract next day's predicted variance
        next_day_variance = forecast.variance.iloc[-1, 0]
        
        # Convert to volatility (std dev)
        forecasted_volatility = np.sqrt(next_day_variance)
        
        # Annualized volatility (assuming 252 trading days)
        annualized_volatility = forecasted_volatility * np.sqrt(252)
        
        # Get model parameters
        params = self.fitted_model.params
        
        # Get diagnostics
        aic = self.fitted_model.aic
        bic = self.fitted_model.bic
        
        # Get conditional volatility (sigma) for the whole period
        conditional_volatility = self.fitted_model.conditional_volatility
        
        # Get standardized residuals
        std_resid = self.fitted_model.std_resid
        
        # Generate PDF data for visualization
        # Range for PDF (standardized residuals are usually within -5 to 5)
        x_axis = np.linspace(-5, 5, 100)
        
        # 1. Fitted Distribution PDF
        try:
            # The model distribution object can calculate PDF given the parameters
            # We need to extract distribution parameters from the full params
            dist_params = []
            if dist == 't':
                # For Student's t, parameter is usually 'nu'
                if 'nu' in params:
                    dist_params = [params['nu']]
            elif dist == 'skewt':
                # For Skew Student's t, parameters are 'nu' (or 'eta') and 'lambda'
                # arch package might use 'nu' or 'eta' for degrees of freedom
                nu_param = params.get('nu', params.get('eta'))
                lambda_param = params.get('lambda')
                if nu_param is not None and lambda_param is not None:
                    dist_params = [nu_param, lambda_param]
            
            print(f"DEBUG: Generating PDF for dist={dist}, params={dist_params}")
            
            # Use the distribution attached to the model to calculate PDF
            fitted_pdf = self.fitted_model.model.distribution.pdf(x_axis, dist_params)
        except Exception as e:
            print(f"ERROR generating PDF: {e}")
            # Fallback to normal if PDF generation fails
            fitted_pdf = (1 / np.sqrt(2 * np.pi)) * np.exp(-0.5 * x_axis**2)
        
        # 2. Standard Normal PDF (for comparison)
        normal_pdf = (1 / np.sqrt(2 * np.pi)) * np.exp(-0.5 * x_axis**2)
        
        # 3. Volatility Distribution (Histogram Data)
        # We'll return the raw conditional volatility values so the frontend can histogram them
        # But we can also pre-calculate a density estimate if needed. 
        # For now, sending raw values is flexible for Plotly.
        
        return {
            'success': True,
            'forecast': float(forecasted_volatility),
            'annualized_forecast': float(annualized_volatility),
            'parameters': {k: float(v) for k, v in params.items()},
            'aic': float(aic),
            'bic': float(bic),
            'num_observations': len(returns),
            'model_order': {'p': 1, 'q': 1}, # Fixed 1,1
            'model_type': model_type,
            'distribution': dist,
            'conditional_volatility': conditional_volatility.dropna().tolist(),
            'std_resid': std_resid.dropna().tolist(),
            'returns': returns.tolist(),
            'pdf_data': {
                'x': x_axis.tolist(),
                'fitted_pdf': fitted_pdf.tolist(),
                'normal_pdf': normal_pdf.tolist()
            }
        }

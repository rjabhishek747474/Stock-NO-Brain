"""Forecast API endpoints - Monte Carlo and scenario analysis."""

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional
import httpx
import pandas as pd
import numpy as np

from app.core.config import settings

router = APIRouter()


class ForecastRequest(BaseModel):
    symbol: str
    years: int = 5
    simulations: int = 1000
    initial_investment: float = 10000


@router.post("/monte-carlo")
async def monte_carlo_forecast(data: ForecastRequest):
    """Run Monte Carlo simulation for long-term forecasting."""
    symbol = data.symbol.upper()
    
    # Fetch historical data
    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{settings.MARKET_SERVICE_URL}/api/market/stocks/{symbol}/prices",
                params={"period": "5y", "interval": "1d"},
                timeout=30.0,
            )
            if response.status_code != 200:
                raise HTTPException(status_code=404, detail=f"Data for {symbol} not found")
            price_data = response.json()
    except httpx.RequestError:
        raise HTTPException(status_code=503, detail="Market data service unavailable")
    
    prices = price_data.get("prices", [])
    df = pd.DataFrame(prices)
    df['close'] = pd.to_numeric(df['close'])
    
    # Calculate daily returns
    returns = df['close'].pct_change().dropna()
    mean_return = returns.mean()
    std_return = returns.std()
    
    # Monte Carlo simulation
    trading_days = 252 * data.years
    simulations = min(data.simulations, 1000)  # Cap at 1000
    
    simulation_results = []
    for _ in range(simulations):
        daily_returns = np.random.normal(mean_return, std_return, trading_days)
        price_path = data.initial_investment * np.cumprod(1 + daily_returns)
        simulation_results.append(price_path[-1])
    
    # Calculate percentiles
    simulation_results = np.array(simulation_results)
    
    result = {
        "symbol": symbol,
        "years": data.years,
        "simulations": simulations,
        "initial_investment": data.initial_investment,
        "current_price": float(df['close'].iloc[-1]),
        "historical_mean_daily_return": round(mean_return * 100, 4),
        "historical_volatility": round(std_return * 100, 2),
        "projections": {
            "percentile_5": round(np.percentile(simulation_results, 5), 2),
            "percentile_25": round(np.percentile(simulation_results, 25), 2),
            "median": round(np.percentile(simulation_results, 50), 2),
            "percentile_75": round(np.percentile(simulation_results, 75), 2),
            "percentile_95": round(np.percentile(simulation_results, 95), 2),
            "mean": round(np.mean(simulation_results), 2),
        },
        "probability_of_profit": round((simulation_results > data.initial_investment).mean() * 100, 1),
        "probability_of_doubling": round((simulation_results > data.initial_investment * 2).mean() * 100, 1),
    }
    
    return result


@router.post("/scenarios")
async def scenario_analysis(data: ForecastRequest):
    """Generate bull, bear, and base case scenarios."""
    symbol = data.symbol.upper()
    
    # Fetch current data
    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{settings.MARKET_SERVICE_URL}/api/market/stocks/{symbol}/prices",
                params={"period": "5y", "interval": "1d"},
                timeout=30.0,
            )
            if response.status_code != 200:
                raise HTTPException(status_code=404, detail=f"Data for {symbol} not found")
            price_data = response.json()
    except httpx.RequestError:
        raise HTTPException(status_code=503, detail="Market data service unavailable")
    
    prices = price_data.get("prices", [])
    df = pd.DataFrame(prices)
    df['close'] = pd.to_numeric(df['close'])
    
    current_price = float(df['close'].iloc[-1])
    returns = df['close'].pct_change().dropna()
    
    # Define scenarios based on historical data
    annual_return = returns.mean() * 252
    annual_volatility = returns.std() * np.sqrt(252)
    
    # Bull case: +1.5 std dev
    bull_annual_return = annual_return + 1.5 * annual_volatility
    
    # Bear case: -1.5 std dev
    bear_annual_return = annual_return - 1.5 * annual_volatility
    
    # Base case: historical average
    base_annual_return = annual_return
    
    years = data.years
    initial = data.initial_investment
    
    scenarios = {
        "bull": {
            "name": "Bull Case",
            "description": "Strong market conditions, company outperforms",
            "annual_return_percent": round(bull_annual_return * 100, 1),
            "final_value": round(initial * ((1 + bull_annual_return) ** years), 2),
            "total_return_percent": round(((1 + bull_annual_return) ** years - 1) * 100, 1),
        },
        "base": {
            "name": "Base Case",
            "description": "Historical average performance",
            "annual_return_percent": round(base_annual_return * 100, 1),
            "final_value": round(initial * ((1 + base_annual_return) ** years), 2),
            "total_return_percent": round(((1 + base_annual_return) ** years - 1) * 100, 1),
        },
        "bear": {
            "name": "Bear Case",
            "description": "Challenging market conditions",
            "annual_return_percent": round(bear_annual_return * 100, 1),
            "final_value": round(initial * ((1 + bear_annual_return) ** years), 2),
            "total_return_percent": round(((1 + bear_annual_return) ** years - 1) * 100, 1),
        },
    }
    
    return {
        "symbol": symbol,
        "current_price": current_price,
        "initial_investment": initial,
        "years": years,
        "historical_annual_return": round(annual_return * 100, 1),
        "historical_volatility": round(annual_volatility * 100, 1),
        "scenarios": scenarios,
    }


@router.get("/metrics/{symbol}")
async def get_risk_metrics(symbol: str):
    """Calculate risk metrics for a stock."""
    symbol = symbol.upper()
    
    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{settings.MARKET_SERVICE_URL}/api/market/stocks/{symbol}/prices",
                params={"period": "2y", "interval": "1d"},
                timeout=30.0,
            )
            if response.status_code != 200:
                raise HTTPException(status_code=404, detail=f"Data for {symbol} not found")
            price_data = response.json()
    except httpx.RequestError:
        raise HTTPException(status_code=503, detail="Market data service unavailable")
    
    prices = price_data.get("prices", [])
    df = pd.DataFrame(prices)
    df['close'] = pd.to_numeric(df['close'])
    
    returns = df['close'].pct_change().dropna()
    
    # Calculate metrics
    annual_return = returns.mean() * 252
    annual_volatility = returns.std() * np.sqrt(252)
    
    # Sharpe ratio (assuming 2% risk-free rate)
    risk_free = 0.02
    sharpe = (annual_return - risk_free) / annual_volatility if annual_volatility > 0 else 0
    
    # Max drawdown
    cumulative = (1 + returns).cumprod()
    peak = cumulative.expanding().max()
    drawdown = (cumulative - peak) / peak
    max_drawdown = drawdown.min()
    
    # Value at Risk (95%)
    var_95 = np.percentile(returns, 5)
    
    # Sortino ratio
    downside_returns = returns[returns < 0]
    downside_std = downside_returns.std() * np.sqrt(252)
    sortino = (annual_return - risk_free) / downside_std if downside_std > 0 else 0
    
    return {
        "symbol": symbol,
        "metrics": {
            "annual_return_percent": round(annual_return * 100, 2),
            "annual_volatility_percent": round(annual_volatility * 100, 2),
            "sharpe_ratio": round(sharpe, 2),
            "sortino_ratio": round(sortino, 2),
            "max_drawdown_percent": round(abs(max_drawdown) * 100, 2),
            "var_95_daily_percent": round(abs(var_95) * 100, 2),
            "positive_days_percent": round((returns > 0).mean() * 100, 1),
        },
    }

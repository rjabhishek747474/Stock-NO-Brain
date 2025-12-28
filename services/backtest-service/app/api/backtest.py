"""Backtest API endpoints."""

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional, List
import httpx
import pandas as pd
import numpy as np
from datetime import datetime

from app.core.config import settings

router = APIRouter()


class BacktestRequest(BaseModel):
    symbol: str
    strategy: str = "sma_crossover"
    start_date: Optional[str] = None
    end_date: Optional[str] = None
    initial_capital: float = 10000
    params: Optional[dict] = None


# Strategy templates
STRATEGIES = {
    "sma_crossover": {
        "name": "SMA Crossover",
        "description": "Buy when short SMA crosses above long SMA, sell when it crosses below",
        "params": {"short_period": 20, "long_period": 50},
    },
    "rsi": {
        "name": "RSI Strategy",
        "description": "Buy when RSI < 30 (oversold), sell when RSI > 70 (overbought)",
        "params": {"period": 14, "oversold": 30, "overbought": 70},
    },
    "buy_hold": {
        "name": "Buy and Hold",
        "description": "Simple buy and hold strategy for comparison",
        "params": {},
    },
    "macd": {
        "name": "MACD Crossover",
        "description": "Trade on MACD line crossing signal line",
        "params": {"fast": 12, "slow": 26, "signal": 9},
    },
}


@router.get("/strategies")
async def list_strategies():
    """List available backtesting strategies."""
    return {
        "strategies": [
            {"id": k, **v}
            for k, v in STRATEGIES.items()
        ]
    }


@router.post("/run")
async def run_backtest(data: BacktestRequest):
    """Run a backtest with the specified strategy."""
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
            prices = price_data.get("prices", [])
    except httpx.RequestError:
        raise HTTPException(status_code=503, detail="Market data service unavailable")
    
    if not prices:
        raise HTTPException(status_code=400, detail="No price data available")
    
    # Convert to DataFrame
    df = pd.DataFrame(prices)
    df['date'] = pd.to_datetime(df['date'])
    df = df.set_index('date').sort_index()
    
    # Run simplified backtest based on strategy
    strategy = data.strategy
    params = data.params or STRATEGIES.get(strategy, {}).get("params", {})
    
    results = run_simple_backtest(df, strategy, params, data.initial_capital)
    
    return {
        "symbol": symbol,
        "strategy": strategy,
        "params": params,
        "initial_capital": data.initial_capital,
        "results": results,
    }


def run_simple_backtest(df: pd.DataFrame, strategy: str, params: dict, initial_capital: float) -> dict:
    """Run a simplified backtest."""
    
    if strategy == "buy_hold":
        # Simple buy and hold
        start_price = df['close'].iloc[0]
        end_price = df['close'].iloc[-1]
        total_return = (end_price / start_price - 1) * 100
        final_value = initial_capital * (end_price / start_price)
        
        return {
            "final_value": round(final_value, 2),
            "total_return_percent": round(total_return, 2),
            "total_trades": 1,
            "winning_trades": 1 if total_return > 0 else 0,
            "losing_trades": 0 if total_return > 0 else 1,
            "max_drawdown_percent": calculate_max_drawdown(df['close'].values),
            "sharpe_ratio": calculate_sharpe_ratio(df['close'].pct_change().dropna()),
        }
    
    elif strategy == "sma_crossover":
        short_period = params.get("short_period", 20)
        long_period = params.get("long_period", 50)
        
        df['sma_short'] = df['close'].rolling(window=short_period).mean()
        df['sma_long'] = df['close'].rolling(window=long_period).mean()
        
        # Generate signals
        df['signal'] = 0
        df.loc[df['sma_short'] > df['sma_long'], 'signal'] = 1
        df.loc[df['sma_short'] < df['sma_long'], 'signal'] = -1
        
        df['position'] = df['signal'].diff()
        
        # Count trades
        buys = (df['position'] == 2).sum()
        sells = (df['position'] == -2).sum()
        
        # Simplified return calculation
        df['returns'] = df['close'].pct_change()
        df['strategy_returns'] = df['signal'].shift(1) * df['returns']
        
        cumulative_return = (1 + df['strategy_returns'].fillna(0)).cumprod().iloc[-1]
        final_value = initial_capital * cumulative_return
        
        return {
            "final_value": round(final_value, 2),
            "total_return_percent": round((cumulative_return - 1) * 100, 2),
            "total_trades": buys + sells,
            "winning_trades": "N/A",  # Would need more complex tracking
            "losing_trades": "N/A",
            "max_drawdown_percent": calculate_max_drawdown((1 + df['strategy_returns'].fillna(0)).cumprod().values),
            "sharpe_ratio": calculate_sharpe_ratio(df['strategy_returns'].dropna()),
        }
    
    else:
        # Default to buy and hold for unknown strategies
        return run_simple_backtest(df, "buy_hold", {}, initial_capital)


def calculate_max_drawdown(values: np.ndarray) -> float:
    """Calculate maximum drawdown percentage."""
    peak = np.maximum.accumulate(values)
    drawdown = (values - peak) / peak
    return round(abs(drawdown.min()) * 100, 2)


def calculate_sharpe_ratio(returns: pd.Series, risk_free_rate: float = 0.02) -> float:
    """Calculate annualized Sharpe ratio."""
    if len(returns) < 2:
        return 0.0
    excess_returns = returns.mean() - risk_free_rate / 252
    if returns.std() == 0:
        return 0.0
    sharpe = excess_returns / returns.std() * np.sqrt(252)
    return round(sharpe, 2)


@router.get("/compare")
async def compare_strategies(
    symbol: str,
    strategies: str = "buy_hold,sma_crossover",
    period: str = "5y",
):
    """Compare multiple strategies on a symbol."""
    strat_list = [s.strip() for s in strategies.split(",")]
    
    # Fetch data once
    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{settings.MARKET_SERVICE_URL}/api/market/stocks/{symbol}/prices",
                params={"period": period, "interval": "1d"},
                timeout=30.0,
            )
            if response.status_code != 200:
                raise HTTPException(status_code=404, detail=f"Data for {symbol} not found")
            price_data = response.json()
    except httpx.RequestError:
        raise HTTPException(status_code=503, detail="Market data service unavailable")
    
    prices = price_data.get("prices", [])
    df = pd.DataFrame(prices)
    df['date'] = pd.to_datetime(df['date'])
    df = df.set_index('date').sort_index()
    
    results = {}
    for strat in strat_list:
        params = STRATEGIES.get(strat, {}).get("params", {})
        results[strat] = run_simple_backtest(df, strat, params, 10000)
    
    return {
        "symbol": symbol.upper(),
        "period": period,
        "comparison": results,
    }

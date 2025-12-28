"""
Portfolio Analytics API - New Feature
Advanced portfolio analysis and metrics
"""
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from typing import List, Optional, Dict
from datetime import datetime, timedelta
import numpy as np

from app.api.deps import get_current_user_id

router = APIRouter(prefix="/analytics", tags=["analytics"])


class PortfolioSummary(BaseModel):
    total_value: float
    cash_balance: float
    invested_value: float
    total_return: float
    total_return_percent: float
    day_change: float
    day_change_percent: float


class RiskMetrics(BaseModel):
    portfolio_beta: float
    sharpe_ratio: float
    sortino_ratio: float
    max_drawdown: float
    volatility: float
    var_95: float  # Value at Risk 95%


class DiversificationMetrics(BaseModel):
    sector_allocation: Dict[str, float]
    top_holdings: List[dict]
    concentration_ratio: float  # Top 5 holdings as % of portfolio


class PerformanceMetrics(BaseModel):
    daily_returns: List[dict]
    cumulative_return: float
    best_day: dict
    worst_day: dict
    win_rate: float  # % of positive days


# Mock portfolio data for demo
def get_mock_positions():
    return [
        {"symbol": "AAPL", "quantity": 50, "avg_cost": 150, "current_price": 175, "sector": "Technology"},
        {"symbol": "GOOGL", "quantity": 20, "avg_cost": 130, "current_price": 140, "sector": "Technology"},
        {"symbol": "JPM", "quantity": 30, "avg_cost": 140, "current_price": 155, "sector": "Finance"},
        {"symbol": "JNJ", "quantity": 25, "avg_cost": 160, "current_price": 165, "sector": "Healthcare"},
        {"symbol": "XOM", "quantity": 40, "avg_cost": 95, "current_price": 105, "sector": "Energy"},
    ]


@router.get("/summary")
async def get_portfolio_summary(
    user_id: str = Depends(get_current_user_id)
) -> PortfolioSummary:
    """Get portfolio summary with key metrics."""
    positions = get_mock_positions()
    cash = 25000
    
    invested = sum(p["quantity"] * p["avg_cost"] for p in positions)
    current = sum(p["quantity"] * p["current_price"] for p in positions)
    
    total_value = current + cash
    total_return = current - invested
    total_return_pct = (total_return / invested * 100) if invested > 0 else 0
    
    # Simulate day change
    day_change = total_value * 0.0123
    day_change_pct = 1.23
    
    return PortfolioSummary(
        total_value=round(total_value, 2),
        cash_balance=round(cash, 2),
        invested_value=round(current, 2),
        total_return=round(total_return, 2),
        total_return_percent=round(total_return_pct, 2),
        day_change=round(day_change, 2),
        day_change_percent=round(day_change_pct, 2),
    )


@router.get("/risk")
async def get_risk_metrics(
    user_id: str = Depends(get_current_user_id)
) -> RiskMetrics:
    """Get portfolio risk metrics."""
    # Simulated risk metrics
    return RiskMetrics(
        portfolio_beta=1.15,
        sharpe_ratio=1.45,
        sortino_ratio=1.82,
        max_drawdown=12.5,
        volatility=18.3,
        var_95=2850,
    )


@router.get("/diversification")
async def get_diversification(
    user_id: str = Depends(get_current_user_id)
) -> DiversificationMetrics:
    """Get portfolio diversification analysis."""
    positions = get_mock_positions()
    
    # Calculate sector allocation
    total_value = sum(p["quantity"] * p["current_price"] for p in positions)
    sector_values: Dict[str, float] = {}
    
    for p in positions:
        value = p["quantity"] * p["current_price"]
        sector = p["sector"]
        sector_values[sector] = sector_values.get(sector, 0) + value
    
    sector_allocation = {
        k: round(v / total_value * 100, 2) 
        for k, v in sector_values.items()
    }
    
    # Top holdings
    holdings = sorted(
        [
            {
                "symbol": p["symbol"],
                "value": p["quantity"] * p["current_price"],
                "percent": round(p["quantity"] * p["current_price"] / total_value * 100, 2)
            }
            for p in positions
        ],
        key=lambda x: x["value"],
        reverse=True
    )
    
    # Concentration ratio (top 5)
    top_5_value = sum(h["value"] for h in holdings[:5])
    concentration = round(top_5_value / total_value * 100, 2)
    
    return DiversificationMetrics(
        sector_allocation=sector_allocation,
        top_holdings=holdings[:5],
        concentration_ratio=concentration,
    )


@router.get("/performance")
async def get_performance(
    period: str = "1m",  # 1w, 1m, 3m, 6m, 1y, ytd, all
    user_id: str = Depends(get_current_user_id)
) -> PerformanceMetrics:
    """Get portfolio performance over time."""
    # Generate mock daily returns
    days = {"1w": 7, "1m": 30, "3m": 90, "6m": 180, "1y": 365}.get(period, 30)
    
    np.random.seed(42)
    returns = np.random.normal(0.001, 0.02, days)  # Mean 0.1%, std 2%
    
    daily_returns = [
        {
            "date": (datetime.now() - timedelta(days=i)).strftime("%Y-%m-%d"),
            "return_pct": round(float(returns[i]) * 100, 2)
        }
        for i in range(days)
    ]
    
    cumulative = float(np.prod(1 + returns) - 1) * 100
    
    best_idx = int(np.argmax(returns))
    worst_idx = int(np.argmin(returns))
    
    return PerformanceMetrics(
        daily_returns=daily_returns[:30],  # Limit to 30 days in response
        cumulative_return=round(cumulative, 2),
        best_day={
            "date": daily_returns[best_idx]["date"],
            "return_pct": round(float(returns[best_idx]) * 100, 2)
        },
        worst_day={
            "date": daily_returns[worst_idx]["date"],
            "return_pct": round(float(returns[worst_idx]) * 100, 2)
        },
        win_rate=round(np.sum(returns > 0) / len(returns) * 100, 2),
    )


@router.get("/comparison")
async def compare_to_benchmark(
    benchmark: str = "SPY",
    period: str = "1m",
    user_id: str = Depends(get_current_user_id)
):
    """Compare portfolio performance to a benchmark."""
    days = {"1w": 7, "1m": 30, "3m": 90, "6m": 180, "1y": 365}.get(period, 30)
    
    np.random.seed(42)
    portfolio_returns = np.random.normal(0.0012, 0.02, days)
    benchmark_returns = np.random.normal(0.0008, 0.015, days)
    
    portfolio_cumulative = float(np.prod(1 + portfolio_returns) - 1) * 100
    benchmark_cumulative = float(np.prod(1 + benchmark_returns) - 1) * 100
    
    return {
        "period": period,
        "benchmark": benchmark,
        "portfolio_return": round(portfolio_cumulative, 2),
        "benchmark_return": round(benchmark_cumulative, 2),
        "alpha": round(portfolio_cumulative - benchmark_cumulative, 2),
        "correlation": round(float(np.corrcoef(portfolio_returns, benchmark_returns)[0, 1]), 3),
    }

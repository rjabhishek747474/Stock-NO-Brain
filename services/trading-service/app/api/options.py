"""
Options Simulator API
Option chains, Greeks, and strategy payoff analysis.
"""

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime, timedelta
import math
from scipy.stats import norm

from app.api.deps import get_current_user_id

router = APIRouter(prefix="/options", tags=["options"])


# Black-Scholes pricing model
def black_scholes_call(S: float, K: float, T: float, r: float, sigma: float) -> float:
    """Calculate call option price using Black-Scholes."""
    if T <= 0:
        return max(0, S - K)
    
    d1 = (math.log(S / K) + (r + sigma**2 / 2) * T) / (sigma * math.sqrt(T))
    d2 = d1 - sigma * math.sqrt(T)
    
    call = S * norm.cdf(d1) - K * math.exp(-r * T) * norm.cdf(d2)
    return call


def black_scholes_put(S: float, K: float, T: float, r: float, sigma: float) -> float:
    """Calculate put option price using Black-Scholes."""
    if T <= 0:
        return max(0, K - S)
    
    d1 = (math.log(S / K) + (r + sigma**2 / 2) * T) / (sigma * math.sqrt(T))
    d2 = d1 - sigma * math.sqrt(T)
    
    put = K * math.exp(-r * T) * norm.cdf(-d2) - S * norm.cdf(-d1)
    return put


def calculate_greeks(S: float, K: float, T: float, r: float, sigma: float, option_type: str) -> dict:
    """Calculate option Greeks."""
    if T <= 0:
        return {"delta": 0, "gamma": 0, "theta": 0, "vega": 0, "rho": 0}
    
    d1 = (math.log(S / K) + (r + sigma**2 / 2) * T) / (sigma * math.sqrt(T))
    d2 = d1 - sigma * math.sqrt(T)
    
    # Delta
    if option_type == "call":
        delta = norm.cdf(d1)
    else:
        delta = norm.cdf(d1) - 1
    
    # Gamma (same for calls and puts)
    gamma = norm.pdf(d1) / (S * sigma * math.sqrt(T))
    
    # Theta
    theta_base = -(S * norm.pdf(d1) * sigma) / (2 * math.sqrt(T))
    if option_type == "call":
        theta = theta_base - r * K * math.exp(-r * T) * norm.cdf(d2)
    else:
        theta = theta_base + r * K * math.exp(-r * T) * norm.cdf(-d2)
    theta = theta / 365  # Per day
    
    # Vega (same for calls and puts)
    vega = S * math.sqrt(T) * norm.pdf(d1) / 100  # Per 1% change
    
    # Rho
    if option_type == "call":
        rho = K * T * math.exp(-r * T) * norm.cdf(d2) / 100
    else:
        rho = -K * T * math.exp(-r * T) * norm.cdf(-d2) / 100
    
    return {
        "delta": round(delta, 4),
        "gamma": round(gamma, 4),
        "theta": round(theta, 4),
        "vega": round(vega, 4),
        "rho": round(rho, 4),
    }


class OptionChainRequest(BaseModel):
    symbol: str
    current_price: float
    expiration_days: int = 30
    volatility: float = 0.25  # 25% annual volatility
    risk_free_rate: float = 0.05  # 5%


class OptionStrategyRequest(BaseModel):
    symbol: str
    current_price: float
    strategy: str  # covered_call, protective_put, straddle, strangle, iron_condor, bull_call_spread
    expiration_days: int = 30
    volatility: float = 0.25


@router.post("/chain")
async def generate_option_chain(
    data: OptionChainRequest,
    user_id: str = Depends(get_current_user_id),
):
    """
    Generate a simulated option chain for a stock.
    
    Returns calls and puts at various strike prices with Greeks.
    """
    S = data.current_price
    T = data.expiration_days / 365
    r = data.risk_free_rate
    sigma = data.volatility
    
    # Generate strikes around current price
    strike_step = round(S * 0.025, 0) or 1  # 2.5% increments
    strikes = [
        S + (i * strike_step)
        for i in range(-10, 11)
        if S + (i * strike_step) > 0
    ]
    
    calls = []
    puts = []
    
    for K in strikes:
        # Call option
        call_price = black_scholes_call(S, K, T, r, sigma)
        call_greeks = calculate_greeks(S, K, T, r, sigma, "call")
        
        calls.append({
            "strike": K,
            "type": "call",
            "bid": round(call_price * 0.98, 2),
            "ask": round(call_price * 1.02, 2),
            "last": round(call_price, 2),
            "volume": int(abs(1000 - (K - S) * 10)),
            "open_interest": int(abs(5000 - (K - S) * 50)),
            "implied_volatility": round(sigma * 100, 1),
            "in_the_money": S > K,
            **call_greeks,
        })
        
        # Put option
        put_price = black_scholes_put(S, K, T, r, sigma)
        put_greeks = calculate_greeks(S, K, T, r, sigma, "put")
        
        puts.append({
            "strike": K,
            "type": "put",
            "bid": round(put_price * 0.98, 2),
            "ask": round(put_price * 1.02, 2),
            "last": round(put_price, 2),
            "volume": int(abs(800 - (S - K) * 10)),
            "open_interest": int(abs(4000 - (S - K) * 50)),
            "implied_volatility": round(sigma * 100, 1),
            "in_the_money": S < K,
            **put_greeks,
        })
    
    expiration_date = (datetime.now() + timedelta(days=data.expiration_days)).strftime("%Y-%m-%d")
    
    return {
        "symbol": data.symbol.upper(),
        "underlying_price": S,
        "expiration_date": expiration_date,
        "days_to_expiration": data.expiration_days,
        "volatility": round(sigma * 100, 1),
        "risk_free_rate": round(r * 100, 2),
        "calls": calls,
        "puts": puts,
    }


@router.post("/strategy")
async def analyze_option_strategy(
    data: OptionStrategyRequest,
    user_id: str = Depends(get_current_user_id),
):
    """
    Analyze an option strategy and calculate payoff diagram.
    
    Supported strategies:
    - covered_call: Long stock + short call
    - protective_put: Long stock + long put
    - straddle: Long call + long put (same strike)
    - strangle: Long OTM call + long OTM put
    - bull_call_spread: Long call + short higher call
    - iron_condor: Short strangle + long wings
    """
    S = data.current_price
    T = data.expiration_days / 365
    r = data.risk_free_rate
    sigma = data.volatility
    
    strategy = data.strategy.lower()
    
    # Generate payoff points
    price_range = [S * (0.7 + i * 0.03) for i in range(21)]  # 70% to 130%
    
    if strategy == "covered_call":
        strike = round(S * 1.05, 2)  # 5% OTM call
        call_premium = black_scholes_call(S, strike, T, r, sigma)
        
        payoffs = []
        for price in price_range:
            stock_pnl = price - S
            option_pnl = call_premium - max(0, price - strike)
            payoffs.append({
                "price": round(price, 2),
                "pnl": round(stock_pnl + option_pnl, 2),
            })
        
        return {
            "strategy": "Covered Call",
            "description": f"Long stock + Short ${strike} Call",
            "max_profit": round((strike - S) + call_premium, 2),
            "max_loss": round(-S + call_premium, 2),
            "breakeven": round(S - call_premium, 2),
            "premium_received": round(call_premium, 2),
            "payoff": payoffs,
        }
    
    elif strategy == "protective_put":
        strike = round(S * 0.95, 2)  # 5% OTM put
        put_premium = black_scholes_put(S, strike, T, r, sigma)
        
        payoffs = []
        for price in price_range:
            stock_pnl = price - S
            option_pnl = max(0, strike - price) - put_premium
            payoffs.append({
                "price": round(price, 2),
                "pnl": round(stock_pnl + option_pnl, 2),
            })
        
        return {
            "strategy": "Protective Put",
            "description": f"Long stock + Long ${strike} Put",
            "max_profit": "Unlimited",
            "max_loss": round((S - strike) + put_premium, 2),
            "breakeven": round(S + put_premium, 2),
            "premium_paid": round(put_premium, 2),
            "payoff": payoffs,
        }
    
    elif strategy == "straddle":
        strike = round(S, 2)  # ATM
        call_premium = black_scholes_call(S, strike, T, r, sigma)
        put_premium = black_scholes_put(S, strike, T, r, sigma)
        total_premium = call_premium + put_premium
        
        payoffs = []
        for price in price_range:
            call_pnl = max(0, price - strike) - call_premium
            put_pnl = max(0, strike - price) - put_premium
            payoffs.append({
                "price": round(price, 2),
                "pnl": round(call_pnl + put_pnl, 2),
            })
        
        return {
            "strategy": "Long Straddle",
            "description": f"Long ${strike} Call + Long ${strike} Put",
            "max_profit": "Unlimited",
            "max_loss": round(total_premium, 2),
            "breakeven_upper": round(strike + total_premium, 2),
            "breakeven_lower": round(strike - total_premium, 2),
            "premium_paid": round(total_premium, 2),
            "payoff": payoffs,
        }
    
    elif strategy == "bull_call_spread":
        lower_strike = round(S * 0.97, 2)
        upper_strike = round(S * 1.03, 2)
        
        long_call = black_scholes_call(S, lower_strike, T, r, sigma)
        short_call = black_scholes_call(S, upper_strike, T, r, sigma)
        net_debit = long_call - short_call
        
        payoffs = []
        for price in price_range:
            long_pnl = max(0, price - lower_strike) - long_call
            short_pnl = short_call - max(0, price - upper_strike)
            payoffs.append({
                "price": round(price, 2),
                "pnl": round(long_pnl + short_pnl, 2),
            })
        
        return {
            "strategy": "Bull Call Spread",
            "description": f"Long ${lower_strike} Call + Short ${upper_strike} Call",
            "max_profit": round(upper_strike - lower_strike - net_debit, 2),
            "max_loss": round(net_debit, 2),
            "breakeven": round(lower_strike + net_debit, 2),
            "net_debit": round(net_debit, 2),
            "payoff": payoffs,
        }
    
    else:
        raise HTTPException(
            status_code=400,
            detail=f"Unknown strategy: {strategy}. Supported: covered_call, protective_put, straddle, bull_call_spread"
        )


@router.get("/calculator")
async def option_calculator(
    stock_price: float = Query(..., description="Current stock price"),
    strike: float = Query(..., description="Strike price"),
    days: int = Query(..., description="Days to expiration"),
    volatility: float = Query(default=25, description="Implied volatility (%)"),
    rate: float = Query(default=5, description="Risk-free rate (%)"),
    option_type: str = Query(default="call", description="call or put"),
    user_id: str = Depends(get_current_user_id),
):
    """Calculate option price and Greeks for a single option."""
    T = days / 365
    r = rate / 100
    sigma = volatility / 100
    
    if option_type.lower() == "call":
        price = black_scholes_call(stock_price, strike, T, r, sigma)
    else:
        price = black_scholes_put(stock_price, strike, T, r, sigma)
    
    greeks = calculate_greeks(stock_price, strike, T, r, sigma, option_type.lower())
    
    return {
        "option_type": option_type,
        "stock_price": stock_price,
        "strike": strike,
        "days_to_expiration": days,
        "volatility": volatility,
        "risk_free_rate": rate,
        "theoretical_price": round(price, 2),
        "intrinsic_value": round(
            max(0, stock_price - strike) if option_type.lower() == "call" 
            else max(0, strike - stock_price),
            2
        ),
        "time_value": round(price - max(0, stock_price - strike if option_type.lower() == "call" else strike - stock_price), 2),
        "greeks": greeks,
    }

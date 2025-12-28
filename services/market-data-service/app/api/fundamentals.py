"""
Fundamentals API endpoints.
"""

from fastapi import APIRouter, HTTPException
import logging

from app.services.yahoo_finance import yahoo_finance_service

router = APIRouter()
logger = logging.getLogger(__name__)


@router.get("/stocks/{symbol}/fundamentals")
async def get_fundamentals(symbol: str):
    """Get fundamental data for a stock."""
    data = await yahoo_finance_service.get_fundamentals(symbol.upper())
    
    if data is None:
        raise HTTPException(
            status_code=404,
            detail=f"Fundamentals for {symbol} not found"
        )
    
    return data


@router.get("/stocks/{symbol}/ratios")
async def get_financial_ratios(symbol: str):
    """Get key financial ratios with interpretations."""
    fundamentals = await yahoo_finance_service.get_fundamentals(symbol.upper())
    
    if fundamentals is None:
        raise HTTPException(
            status_code=404,
            detail=f"Ratios for {symbol} not found"
        )
    
    def interpret_ratio(name: str, value: float) -> dict:
        """Provide interpretation for a ratio."""
        if value is None:
            return {"value": None, "rating": "N/A", "interpretation": "Data not available"}
        
        interpretations = {
            "pe_ratio": {
                "low": (0, 15, "good", "Potentially undervalued"),
                "medium": (15, 25, "neutral", "Fairly valued"),
                "high": (25, float("inf"), "caution", "Potentially overvalued"),
            },
            "debt_to_equity": {
                "low": (0, 0.5, "good", "Low debt, financially stable"),
                "medium": (0.5, 1.5, "neutral", "Moderate debt levels"),
                "high": (1.5, float("inf"), "caution", "High debt, potential risk"),
            },
            "roe": {
                "low": (float("-inf"), 0.10, "caution", "Below average returns"),
                "medium": (0.10, 0.20, "neutral", "Average returns"),
                "high": (0.20, float("inf"), "good", "Strong returns on equity"),
            },
            "current_ratio": {
                "low": (0, 1, "caution", "May struggle with short-term obligations"),
                "medium": (1, 2, "good", "Healthy liquidity"),
                "high": (2, float("inf"), "neutral", "Very liquid, possibly inefficient capital use"),
            },
            "profit_margin": {
                "low": (float("-inf"), 0.05, "caution", "Low profitability"),
                "medium": (0.05, 0.15, "neutral", "Average profitability"),
                "high": (0.15, float("inf"), "good", "Strong profitability"),
            },
        }
        
        if name not in interpretations:
            return {"value": round(value, 4) if isinstance(value, float) else value, "rating": "neutral", "interpretation": ""}
        
        ranges = interpretations[name]
        for range_name, (low, high, rating, interp) in ranges.items():
            if low <= value < high:
                return {
                    "value": round(value, 4) if isinstance(value, float) else value,
                    "rating": rating,
                    "interpretation": interp,
                }
        
        return {"value": round(value, 4) if isinstance(value, float) else value, "rating": "neutral", "interpretation": ""}
    
    ratios = {
        "valuation": {
            "pe_ratio": interpret_ratio("pe_ratio", fundamentals.get("pe_ratio")),
            "forward_pe": interpret_ratio("pe_ratio", fundamentals.get("forward_pe")),
            "peg_ratio": {"value": fundamentals.get("peg_ratio"), "rating": "neutral", "interpretation": "PEG < 1 may indicate undervalued"},
            "price_to_book": {"value": fundamentals.get("price_to_book"), "rating": "neutral", "interpretation": ""},
            "price_to_sales": {"value": fundamentals.get("price_to_sales"), "rating": "neutral", "interpretation": ""},
        },
        "profitability": {
            "profit_margin": interpret_ratio("profit_margin", fundamentals.get("profit_margin")),
            "operating_margin": {"value": fundamentals.get("operating_margin"), "rating": "neutral", "interpretation": ""},
            "roe": interpret_ratio("roe", fundamentals.get("roe")),
            "roa": {"value": fundamentals.get("roa"), "rating": "neutral", "interpretation": ""},
        },
        "financial_health": {
            "debt_to_equity": interpret_ratio("debt_to_equity", fundamentals.get("debt_to_equity")),
            "current_ratio": interpret_ratio("current_ratio", fundamentals.get("current_ratio")),
            "quick_ratio": {"value": fundamentals.get("quick_ratio"), "rating": "neutral", "interpretation": ""},
        },
        "growth": {
            "revenue_growth": {"value": fundamentals.get("revenue_growth"), "rating": "neutral", "interpretation": ""},
            "earnings_growth": {"value": fundamentals.get("earnings_growth"), "rating": "neutral", "interpretation": ""},
        },
        "dividends": {
            "dividend_yield": {"value": fundamentals.get("dividend_yield"), "rating": "neutral", "interpretation": ""},
            "payout_ratio": {"value": fundamentals.get("payout_ratio"), "rating": "neutral", "interpretation": ""},
        },
    }
    
    return {
        "symbol": symbol.upper(),
        "ratios": ratios,
    }


@router.get("/stocks/{symbol}/financials")
async def get_financials(symbol: str):
    """Get financial statements (income, balance sheet, cash flow)."""
    data = await yahoo_finance_service.get_financials(symbol.upper())
    
    if data is None:
        raise HTTPException(
            status_code=404,
            detail=f"Financials for {symbol} not found"
        )
    
    return data

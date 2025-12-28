"""
Stock scoring engine - Rule-based explainable scoring.
"""

from typing import Dict, Any, Optional
import logging

logger = logging.getLogger(__name__)


class ScoringEngine:
    """Rule-based scoring engine for stock analysis."""
    
    # Scoring weights
    WEIGHTS = {
        "valuation": 0.25,
        "profitability": 0.25,
        "growth": 0.20,
        "financial_health": 0.20,
        "momentum": 0.10,
    }
    
    def calculate_score(self, fundamentals: Dict[str, Any]) -> Dict[str, Any]:
        """Calculate overall stock score with category breakdown."""
        
        scores = {}
        explanations = {}
        
        # Valuation Score
        valuation_score, valuation_exp = self._score_valuation(fundamentals)
        scores["valuation"] = valuation_score
        explanations["valuation"] = valuation_exp
        
        # Profitability Score
        profit_score, profit_exp = self._score_profitability(fundamentals)
        scores["profitability"] = profit_score
        explanations["profitability"] = profit_exp
        
        # Growth Score
        growth_score, growth_exp = self._score_growth(fundamentals)
        scores["growth"] = growth_score
        explanations["growth"] = growth_exp
        
        # Financial Health Score
        health_score, health_exp = self._score_financial_health(fundamentals)
        scores["financial_health"] = health_score
        explanations["financial_health"] = health_exp
        
        # Momentum Score (placeholder)
        momentum_score, momentum_exp = self._score_momentum(fundamentals)
        scores["momentum"] = momentum_score
        explanations["momentum"] = momentum_exp
        
        # Calculate weighted overall score
        overall_score = sum(
            scores[cat] * self.WEIGHTS[cat]
            for cat in self.WEIGHTS.keys()
        )
        
        # Determine rating
        if overall_score >= 80:
            rating = "Strong Buy"
        elif overall_score >= 60:
            rating = "Buy"
        elif overall_score >= 40:
            rating = "Hold"
        elif overall_score >= 20:
            rating = "Sell"
        else:
            rating = "Strong Sell"
        
        return {
            "overall_score": round(overall_score, 1),
            "rating": rating,
            "category_scores": scores,
            "explanations": explanations,
            "weights": self.WEIGHTS,
        }
    
    def _score_valuation(self, data: Dict) -> tuple[float, list]:
        """Score valuation metrics."""
        score = 50  # Base score
        explanations = []
        
        pe = data.get("pe_ratio")
        if pe is not None:
            if pe < 0:
                score -= 20
                explanations.append({"metric": "P/E Ratio", "value": pe, "impact": "negative", "reason": "Negative earnings"})
            elif pe < 15:
                score += 25
                explanations.append({"metric": "P/E Ratio", "value": pe, "impact": "positive", "reason": "Attractively valued"})
            elif pe < 25:
                score += 10
                explanations.append({"metric": "P/E Ratio", "value": pe, "impact": "neutral", "reason": "Fairly valued"})
            else:
                score -= 15
                explanations.append({"metric": "P/E Ratio", "value": pe, "impact": "negative", "reason": "Expensive valuation"})
        
        pb = data.get("price_to_book")
        if pb is not None:
            if pb < 1:
                score += 15
                explanations.append({"metric": "P/B Ratio", "value": pb, "impact": "positive", "reason": "Below book value"})
            elif pb < 3:
                score += 5
                explanations.append({"metric": "P/B Ratio", "value": pb, "impact": "neutral", "reason": "Reasonable"})
            else:
                score -= 10
                explanations.append({"metric": "P/B Ratio", "value": pb, "impact": "negative", "reason": "High premium to book"})
        
        return max(0, min(100, score)), explanations
    
    def _score_profitability(self, data: Dict) -> tuple[float, list]:
        """Score profitability metrics."""
        score = 50
        explanations = []
        
        roe = data.get("roe")
        if roe is not None:
            if roe > 0.20:
                score += 25
                explanations.append({"metric": "ROE", "value": f"{roe*100:.1f}%", "impact": "positive", "reason": "Excellent returns"})
            elif roe > 0.10:
                score += 10
                explanations.append({"metric": "ROE", "value": f"{roe*100:.1f}%", "impact": "neutral", "reason": "Good returns"})
            else:
                score -= 15
                explanations.append({"metric": "ROE", "value": f"{roe*100:.1f}%", "impact": "negative", "reason": "Below average returns"})
        
        margin = data.get("profit_margin")
        if margin is not None:
            if margin > 0.15:
                score += 20
                explanations.append({"metric": "Profit Margin", "value": f"{margin*100:.1f}%", "impact": "positive", "reason": "Strong profitability"})
            elif margin > 0.05:
                score += 5
            else:
                score -= 10
        
        return max(0, min(100, score)), explanations
    
    def _score_growth(self, data: Dict) -> tuple[float, list]:
        """Score growth metrics."""
        score = 50
        explanations = []
        
        rev_growth = data.get("revenue_growth")
        if rev_growth is not None:
            if rev_growth > 0.20:
                score += 25
                explanations.append({"metric": "Revenue Growth", "value": f"{rev_growth*100:.1f}%", "impact": "positive", "reason": "Strong growth"})
            elif rev_growth > 0.05:
                score += 10
            else:
                score -= 10
        
        earn_growth = data.get("earnings_growth")
        if earn_growth is not None:
            if earn_growth > 0.20:
                score += 20
            elif earn_growth > 0:
                score += 5
            else:
                score -= 15
        
        return max(0, min(100, score)), explanations
    
    def _score_financial_health(self, data: Dict) -> tuple[float, list]:
        """Score financial health metrics."""
        score = 50
        explanations = []
        
        debt_equity = data.get("debt_to_equity")
        if debt_equity is not None:
            if debt_equity < 0.5:
                score += 25
                explanations.append({"metric": "Debt/Equity", "value": debt_equity, "impact": "positive", "reason": "Low debt"})
            elif debt_equity < 1.5:
                score += 5
            else:
                score -= 20
                explanations.append({"metric": "Debt/Equity", "value": debt_equity, "impact": "negative", "reason": "High debt levels"})
        
        current = data.get("current_ratio")
        if current is not None:
            if current > 1.5:
                score += 15
            elif current > 1:
                score += 5
            else:
                score -= 15
        
        return max(0, min(100, score)), explanations
    
    def _score_momentum(self, data: Dict) -> tuple[float, list]:
        """Score momentum (placeholder - needs price data)."""
        return 50, [{"metric": "Momentum", "value": "N/A", "impact": "neutral", "reason": "Requires price history"}]


# Singleton
scoring_engine = ScoringEngine()

"""
Mind map generator for visual research.
"""

from typing import Dict, Any, List, Optional
import logging

logger = logging.getLogger(__name__)


class MindMapGenerator:
    """Generate mind map structure for stock research."""
    
    def generate(
        self,
        symbol: str,
        stock_info: Dict[str, Any],
        fundamentals: Dict[str, Any],
        score_data: Dict[str, Any],
    ) -> Dict[str, Any]:
        """Generate mind map data structure."""
        
        # Central node
        central = {
            "id": "root",
            "label": symbol.upper(),
            "type": "central",
            "data": {
                "name": stock_info.get("name", symbol),
                "price": stock_info.get("price"),
                "sector": stock_info.get("sector"),
            }
        }
        
        nodes = [central]
        edges = []
        
        # Fundamentals branch
        fund_node = {
            "id": "fundamentals",
            "label": "Fundamentals",
            "type": "category",
            "parent": "root",
        }
        nodes.append(fund_node)
        edges.append({"source": "root", "target": "fundamentals"})
        
        # Add fundamental metrics
        fund_metrics = [
            ("pe_ratio", "P/E Ratio", fundamentals.get("pe_ratio")),
            ("roe", "ROE", f"{fundamentals.get('roe', 0)*100:.1f}%" if fundamentals.get('roe') else None),
            ("profit_margin", "Profit Margin", f"{fundamentals.get('profit_margin', 0)*100:.1f}%" if fundamentals.get('profit_margin') else None),
            ("debt_to_equity", "Debt/Equity", fundamentals.get("debt_to_equity")),
        ]
        
        for metric_id, label, value in fund_metrics:
            if value is not None:
                node = {
                    "id": f"fund_{metric_id}",
                    "label": label,
                    "type": "metric",
                    "parent": "fundamentals",
                    "data": {"value": value}
                }
                nodes.append(node)
                edges.append({"source": "fundamentals", "target": f"fund_{metric_id}"})
        
        # Industry branch
        industry_node = {
            "id": "industry",
            "label": "Industry",
            "type": "category",
            "parent": "root",
            "data": {
                "sector": stock_info.get("sector"),
                "industry": stock_info.get("industry"),
            }
        }
        nodes.append(industry_node)
        edges.append({"source": "root", "target": "industry"})
        
        # Risks branch
        risk_node = {
            "id": "risks",
            "label": "Risks",
            "type": "category",
            "parent": "root",
        }
        nodes.append(risk_node)
        edges.append({"source": "root", "target": "risks"})
        
        # Add risk indicators
        risks = self._identify_risks(fundamentals)
        for i, risk in enumerate(risks):
            node = {
                "id": f"risk_{i}",
                "label": risk["label"],
                "type": "risk",
                "parent": "risks",
                "data": {"severity": risk["severity"], "description": risk["description"]}
            }
            nodes.append(node)
            edges.append({"source": "risks", "target": f"risk_{i}"})
        
        # Score summary branch
        score_node = {
            "id": "score",
            "label": f"Score: {score_data.get('overall_score', 0)}",
            "type": "category",
            "parent": "root",
            "data": {
                "overall_score": score_data.get("overall_score"),
                "rating": score_data.get("rating"),
            }
        }
        nodes.append(score_node)
        edges.append({"source": "root", "target": "score"})
        
        # Add category scores
        for category, cat_score in score_data.get("category_scores", {}).items():
            node = {
                "id": f"score_{category}",
                "label": f"{category.replace('_', ' ').title()}: {cat_score}",
                "type": "score",
                "parent": "score",
                "data": {"score": cat_score}
            }
            nodes.append(node)
            edges.append({"source": "score", "target": f"score_{category}"})
        
        return {
            "symbol": symbol.upper(),
            "nodes": nodes,
            "edges": edges,
            "layout": "radial",  # Suggested layout
        }
    
    def _identify_risks(self, fundamentals: Dict) -> List[Dict]:
        """Identify potential risks from fundamentals."""
        risks = []
        
        debt_equity = fundamentals.get("debt_to_equity")
        if debt_equity and debt_equity > 2:
            risks.append({
                "label": "High Debt",
                "severity": "high",
                "description": f"Debt/Equity ratio of {debt_equity:.2f} indicates high leverage"
            })
        
        pe = fundamentals.get("pe_ratio")
        if pe and pe < 0:
            risks.append({
                "label": "Negative Earnings",
                "severity": "high",
                "description": "Company is currently losing money"
            })
        elif pe and pe > 50:
            risks.append({
                "label": "High Valuation",
                "severity": "medium",
                "description": f"P/E of {pe:.1f} suggests premium pricing"
            })
        
        current = fundamentals.get("current_ratio")
        if current and current < 1:
            risks.append({
                "label": "Liquidity Risk",
                "severity": "medium",
                "description": "Current ratio below 1 indicates potential short-term obligations risk"
            })
        
        if not risks:
            risks.append({
                "label": "No Major Risks",
                "severity": "low",
                "description": "No significant red flags identified"
            })
        
        return risks


# Singleton
mindmap_generator = MindMapGenerator()

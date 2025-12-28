"""
Risk Engine
Pre-trade validation, position sizing, and risk management rules.
"""

from typing import Optional, Dict, Any
from pydantic import BaseModel
from uuid import UUID
import logging

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.trading import PaperAccount, PaperPosition

logger = logging.getLogger(__name__)


class RiskLimits(BaseModel):
    """Risk limit configuration."""
    max_position_percent: float = 25.0  # Max 25% of portfolio in single position
    max_order_percent: float = 10.0  # Max 10% of portfolio per order
    max_daily_loss_percent: float = 5.0  # Max 5% daily loss limit
    max_total_positions: int = 20  # Max 20 different positions
    min_cash_reserve_percent: float = 5.0  # Keep 5% cash reserve


class RiskCheckResult(BaseModel):
    """Result of a risk check."""
    allowed: bool
    reason: Optional[str] = None
    warnings: list = []
    suggested_quantity: Optional[float] = None


class RiskEngine:
    """
    Risk management engine for pre-trade validation and position sizing.
    """
    
    def __init__(self, limits: Optional[RiskLimits] = None):
        self.limits = limits or RiskLimits()
    
    async def validate_order(
        self,
        db: AsyncSession,
        user_id: UUID,
        symbol: str,
        side: str,
        quantity: float,
        price: float,
    ) -> RiskCheckResult:
        """
        Validate an order against risk rules.
        Returns whether the order should be allowed and any warnings.
        """
        warnings = []
        
        # Get account
        acc_query = select(PaperAccount).where(PaperAccount.user_id == user_id)
        acc_result = await db.execute(acc_query)
        account = acc_result.scalar_one_or_none()
        
        if not account:
            return RiskCheckResult(allowed=False, reason="No trading account found")
        
        # Get all positions
        pos_query = select(PaperPosition).where(PaperPosition.user_id == user_id)
        pos_result = await db.execute(pos_query)
        positions = pos_result.scalars().all()
        
        # Calculate portfolio value
        positions_value = sum(p.quantity * (p.current_price or p.average_cost) for p in positions)
        total_portfolio = account.cash_balance + positions_value
        
        order_value = quantity * price
        
        # Check 1: Order size limit
        order_percent = (order_value / total_portfolio) * 100 if total_portfolio > 0 else 100
        if order_percent > self.limits.max_order_percent:
            return RiskCheckResult(
                allowed=False,
                reason=f"Order exceeds max order size ({self.limits.max_order_percent}% of portfolio)",
                suggested_quantity=int((total_portfolio * self.limits.max_order_percent / 100) / price)
            )
        
        if side.lower() == 'buy':
            # Check 2: Cash available (with reserve)
            min_cash = total_portfolio * (self.limits.min_cash_reserve_percent / 100)
            available_cash = account.cash_balance - min_cash
            
            if order_value > available_cash:
                if order_value > account.cash_balance:
                    return RiskCheckResult(
                        allowed=False,
                        reason="Insufficient cash balance",
                        suggested_quantity=int(account.cash_balance / price)
                    )
                else:
                    warnings.append(f"Warning: Order will use cash below {self.limits.min_cash_reserve_percent}% reserve")
            
            # Check 3: Position concentration
            existing_position = next((p for p in positions if p.symbol == symbol), None)
            existing_value = existing_position.quantity * price if existing_position else 0
            new_position_value = existing_value + order_value
            new_position_percent = (new_position_value / (total_portfolio + order_value)) * 100
            
            if new_position_percent > self.limits.max_position_percent:
                return RiskCheckResult(
                    allowed=False,
                    reason=f"Position would exceed {self.limits.max_position_percent}% concentration limit",
                    suggested_quantity=int(((total_portfolio * self.limits.max_position_percent / 100) - existing_value) / price)
                )
            
            # Check 4: Max positions
            if not existing_position and len(positions) >= self.limits.max_total_positions:
                return RiskCheckResult(
                    allowed=False,
                    reason=f"Maximum {self.limits.max_total_positions} positions reached"
                )
            
            if new_position_percent > 15:
                warnings.append(f"Note: Position will be {new_position_percent:.1f}% of portfolio")
        
        else:  # sell
            # Check: Position exists and has enough shares
            position = next((p for p in positions if p.symbol == symbol), None)
            if not position:
                return RiskCheckResult(allowed=False, reason=f"No position in {symbol}")
            if position.quantity < quantity:
                return RiskCheckResult(
                    allowed=False,
                    reason=f"Only {position.quantity} shares available",
                    suggested_quantity=position.quantity
                )
        
        return RiskCheckResult(allowed=True, warnings=warnings)
    
    def calculate_position_size(
        self,
        portfolio_value: float,
        entry_price: float,
        stop_loss_price: float,
        risk_percent: float = 2.0,
    ) -> Dict[str, Any]:
        """
        Calculate optimal position size based on risk parameters.
        
        Args:
            portfolio_value: Total portfolio value
            entry_price: Entry price for the trade
            stop_loss_price: Stop-loss price
            risk_percent: Percentage of portfolio to risk (default 2%)
        
        Returns:
            Position sizing recommendations
        """
        if entry_price <= 0 or stop_loss_price <= 0:
            return {"error": "Invalid prices"}
        
        # Risk per share
        risk_per_share = abs(entry_price - stop_loss_price)
        
        if risk_per_share <= 0:
            return {"error": "Stop loss must be different from entry price"}
        
        # Dollar amount to risk
        risk_amount = portfolio_value * (risk_percent / 100)
        
        # Position size
        position_size = int(risk_amount / risk_per_share)
        
        # Position value
        position_value = position_size * entry_price
        position_percent = (position_value / portfolio_value) * 100
        
        # Check against max position limit
        if position_percent > self.limits.max_position_percent:
            position_size = int((portfolio_value * self.limits.max_position_percent / 100) / entry_price)
            position_value = position_size * entry_price
            position_percent = (position_value / portfolio_value) * 100
        
        # Calculate potential loss and reward
        potential_loss = position_size * risk_per_share
        
        return {
            "recommended_shares": position_size,
            "position_value": round(position_value, 2),
            "position_percent": round(position_percent, 2),
            "risk_per_share": round(risk_per_share, 2),
            "potential_loss": round(potential_loss, 2),
            "risk_percent_actual": round((potential_loss / portfolio_value) * 100, 2),
        }
    
    def calculate_risk_reward(
        self,
        entry_price: float,
        target_price: float,
        stop_loss_price: float,
    ) -> Dict[str, Any]:
        """Calculate risk/reward ratio for a trade."""
        if entry_price <= 0:
            return {"error": "Invalid entry price"}
        
        risk = abs(entry_price - stop_loss_price)
        reward = abs(target_price - entry_price)
        
        if risk <= 0:
            return {"error": "Invalid stop loss"}
        
        ratio = reward / risk
        
        return {
            "risk": round(risk, 2),
            "reward": round(reward, 2),
            "ratio": round(ratio, 2),
            "ratio_display": f"{ratio:.1f}:1",
            "is_favorable": ratio >= 2.0,  # 2:1 or better is generally considered good
        }


# Global risk engine instance
risk_engine = RiskEngine()

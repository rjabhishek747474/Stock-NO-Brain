"""
Order Executor Service
Monitors and executes pending limit/stop orders when price conditions are met.
"""

import asyncio
import logging
from datetime import datetime
from typing import List, Optional
from uuid import UUID
import httpx

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.core.database import async_session_maker
from app.models.trading import PaperOrder, PaperAccount, PaperPosition, PaperTrade, OrderStatus, OrderType, OrderSide

logger = logging.getLogger(__name__)


class OrderExecutor:
    """
    Background service that monitors pending orders and executes them
    when price conditions are met.
    """
    
    def __init__(self):
        self.running = False
        self.check_interval = 5  # seconds
    
    async def start(self):
        """Start the order executor background task."""
        self.running = True
        logger.info("Order executor started")
        
        while self.running:
            try:
                await self._check_pending_orders()
            except Exception as e:
                logger.error(f"Order executor error: {e}")
            
            await asyncio.sleep(self.check_interval)
    
    def stop(self):
        """Stop the order executor."""
        self.running = False
        logger.info("Order executor stopped")
    
    async def _check_pending_orders(self):
        """Check all pending orders and execute if conditions met."""
        async with async_session_maker() as db:
            # Get all pending/open orders
            query = select(PaperOrder).where(
                PaperOrder.status.in_([OrderStatus.PENDING, OrderStatus.OPEN])
            )
            result = await db.execute(query)
            orders = result.scalars().all()
            
            if not orders:
                return
            
            # Group by symbol to minimize API calls
            symbols = set(order.symbol for order in orders)
            prices = await self._get_current_prices(symbols)
            
            for order in orders:
                current_price = prices.get(order.symbol)
                if current_price is None:
                    continue
                
                should_execute = self._check_order_conditions(order, current_price)
                
                if should_execute:
                    await self._execute_order(db, order, current_price)
            
            await db.commit()
    
    async def _get_current_prices(self, symbols: set) -> dict:
        """Fetch current prices for symbols."""
        prices = {}
        
        async with httpx.AsyncClient() as client:
            for symbol in symbols:
                try:
                    response = await client.get(
                        f"{settings.MARKET_SERVICE_URL}/api/market/stocks/{symbol}/quote",
                        timeout=10.0
                    )
                    if response.status_code == 200:
                        quote = response.json()
                        prices[symbol] = quote.get("price")
                except Exception as e:
                    logger.error(f"Error fetching price for {symbol}: {e}")
        
        return prices
    
    def _check_order_conditions(self, order: PaperOrder, current_price: float) -> bool:
        """Check if order conditions are met for execution."""
        
        if order.order_type == OrderType.MARKET:
            # Market orders execute immediately (should already be filled)
            return order.status == OrderStatus.PENDING
        
        elif order.order_type == OrderType.LIMIT:
            # Limit buy: execute when price <= limit price
            # Limit sell: execute when price >= limit price
            if order.side == OrderSide.BUY:
                return current_price <= order.price
            else:  # SELL
                return current_price >= order.price
        
        elif order.order_type == OrderType.STOP:
            # Stop buy: execute when price >= stop price (breakout)
            # Stop sell: execute when price <= stop price (stop-loss)
            if order.side == OrderSide.BUY:
                return current_price >= order.stop_price
            else:  # SELL
                return current_price <= order.stop_price
        
        elif order.order_type == OrderType.STOP_LIMIT:
            # First check stop trigger, then limit condition
            if order.side == OrderSide.BUY:
                # Stop triggered when price >= stop_price
                # Then fill at limit price or better
                return current_price >= order.stop_price and current_price <= order.price
            else:  # SELL
                # Stop triggered when price <= stop_price
                # Then fill at limit price or better
                return current_price <= order.stop_price and current_price >= order.price
        
        return False
    
    async def _execute_order(self, db: AsyncSession, order: PaperOrder, execution_price: float):
        """Execute the order at the given price."""
        logger.info(f"Executing order {order.id}: {order.side.value} {order.quantity} {order.symbol} @ ${execution_price}")
        
        # Get account
        acc_query = select(PaperAccount).where(PaperAccount.id == order.account_id)
        acc_result = await db.execute(acc_query)
        account = acc_result.scalar_one_or_none()
        
        if not account:
            order.status = OrderStatus.REJECTED
            return
        
        total_value = order.quantity * execution_price
        
        if order.side == OrderSide.BUY:
            # Check if enough cash
            if account.cash_balance < total_value:
                order.status = OrderStatus.REJECTED
                logger.warning(f"Order {order.id} rejected: insufficient funds")
                return
            
            # Deduct cash
            account.cash_balance -= total_value
            
            # Update or create position
            await self._update_position_buy(db, order, execution_price)
        
        else:  # SELL
            # Update position (reduce or close)
            success = await self._update_position_sell(db, order, execution_price)
            
            if not success:
                order.status = OrderStatus.REJECTED
                logger.warning(f"Order {order.id} rejected: no position to sell")
                return
            
            # Add cash
            account.cash_balance += total_value
        
        # Update order status
        order.status = OrderStatus.FILLED
        order.filled_quantity = order.quantity
        order.filled_price = execution_price
        order.filled_at = datetime.utcnow()
        
        # Create trade record
        trade = PaperTrade(
            account_id=order.account_id,
            order_id=order.id,
            user_id=order.user_id,
            symbol=order.symbol,
            side=order.side,
            quantity=order.quantity,
            price=execution_price,
            total_value=total_value,
        )
        db.add(trade)
        
        logger.info(f"Order {order.id} filled: {order.side.value} {order.quantity} {order.symbol} @ ${execution_price}")
    
    async def _update_position_buy(self, db: AsyncSession, order: PaperOrder, execution_price: float):
        """Update position for a buy order."""
        pos_query = select(PaperPosition).where(
            PaperPosition.user_id == order.user_id,
            PaperPosition.symbol == order.symbol
        )
        pos_result = await db.execute(pos_query)
        position = pos_result.scalar_one_or_none()
        
        if position:
            # Average up/down
            new_quantity = position.quantity + order.quantity
            new_cost = ((position.quantity * position.average_cost) + 
                       (order.quantity * execution_price)) / new_quantity
            position.quantity = new_quantity
            position.average_cost = new_cost
            position.current_price = execution_price
            position.market_value = new_quantity * execution_price
        else:
            # Create new position
            position = PaperPosition(
                account_id=order.account_id,
                user_id=order.user_id,
                symbol=order.symbol,
                quantity=order.quantity,
                average_cost=execution_price,
                current_price=execution_price,
                market_value=order.quantity * execution_price,
            )
            db.add(position)
    
    async def _update_position_sell(self, db: AsyncSession, order: PaperOrder, execution_price: float) -> bool:
        """Update position for a sell order. Returns False if no position."""
        pos_query = select(PaperPosition).where(
            PaperPosition.user_id == order.user_id,
            PaperPosition.symbol == order.symbol
        )
        pos_result = await db.execute(pos_query)
        position = pos_result.scalar_one_or_none()
        
        if not position or position.quantity < order.quantity:
            return False
        
        position.quantity -= order.quantity
        
        if position.quantity <= 0:
            await db.delete(position)
        else:
            position.current_price = execution_price
            position.market_value = position.quantity * execution_price
        
        return True


# Global executor instance
order_executor = OrderExecutor()

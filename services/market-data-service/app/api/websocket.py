"""
WebSocket endpoint for real-time price streaming.
"""

from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from typing import List, Dict, Set
import asyncio
import json
import logging

from app.services.yahoo_finance import yahoo_finance_service

router = APIRouter()
logger = logging.getLogger(__name__)


class ConnectionManager:
    """Manage WebSocket connections."""
    
    def __init__(self):
        self.active_connections: Dict[str, List[WebSocket]] = {}
        self._lock = asyncio.Lock()
    
    async def connect(self, websocket: WebSocket, symbols: Set[str]):
        await websocket.accept()
        async with self._lock:
            for symbol in symbols:
                if symbol not in self.active_connections:
                    self.active_connections[symbol] = []
                self.active_connections[symbol].append(websocket)
        logger.info(f"WebSocket connected for symbols: {symbols}")
    
    async def disconnect(self, websocket: WebSocket, symbols: Set[str]):
        async with self._lock:
            for symbol in symbols:
                if symbol in self.active_connections:
                    if websocket in self.active_connections[symbol]:
                        self.active_connections[symbol].remove(websocket)
                    if not self.active_connections[symbol]:
                        del self.active_connections[symbol]
        logger.info(f"WebSocket disconnected for symbols: {symbols}")
    
    async def broadcast(self, symbol: str, data: dict):
        """Broadcast data to all clients subscribed to a symbol."""
        if symbol in self.active_connections:
            message = json.dumps(data)
            for connection in self.active_connections[symbol]:
                try:
                    await connection.send_text(message)
                except Exception as e:
                    logger.error(f"Error sending to WebSocket: {e}")


manager = ConnectionManager()


@router.websocket("/ws/quotes/{symbols}")
async def websocket_quotes(websocket: WebSocket, symbols: str):
    """
    WebSocket endpoint for real-time quote streaming.
    
    Connect with comma-separated symbols: /ws/quotes/AAPL,MSFT,GOOGL
    
    Messages received:
    - {"type": "quote", "symbol": "AAPL", "price": 173.50, ...}
    - {"type": "heartbeat", "timestamp": "..."}
    """
    symbol_set = set(s.strip().upper() for s in symbols.split(",") if s.strip())
    
    if not symbol_set:
        await websocket.close(code=4000, reason="No valid symbols provided")
        return
    
    await manager.connect(websocket, symbol_set)
    
    try:
        # Start streaming task
        streaming_task = asyncio.create_task(
            stream_quotes(websocket, symbol_set)
        )
        
        # Listen for client messages (subscribe/unsubscribe)
        while True:
            try:
                data = await asyncio.wait_for(
                    websocket.receive_text(),
                    timeout=30.0  # Heartbeat timeout
                )
                
                # Handle client commands
                try:
                    msg = json.loads(data)
                    if msg.get("type") == "ping":
                        await websocket.send_json({"type": "pong"})
                    elif msg.get("type") == "subscribe":
                        new_symbols = set(s.upper() for s in msg.get("symbols", []))
                        symbol_set.update(new_symbols)
                    elif msg.get("type") == "unsubscribe":
                        remove_symbols = set(s.upper() for s in msg.get("symbols", []))
                        symbol_set -= remove_symbols
                except json.JSONDecodeError:
                    pass
                    
            except asyncio.TimeoutError:
                # Send heartbeat
                await websocket.send_json({
                    "type": "heartbeat",
                    "timestamp": asyncio.get_event_loop().time()
                })
                
    except WebSocketDisconnect:
        logger.info(f"WebSocket disconnected: {symbols}")
    except Exception as e:
        logger.error(f"WebSocket error: {e}")
    finally:
        streaming_task.cancel()
        await manager.disconnect(websocket, symbol_set)


async def stream_quotes(websocket: WebSocket, symbols: Set[str]):
    """Stream quotes to a websocket connection."""
    update_interval = 5  # seconds
    
    while True:
        try:
            for symbol in list(symbols):
                try:
                    quote = await yahoo_finance_service.get_quote(symbol)
                    
                    if quote:
                        # Calculate change
                        if quote.get("price") and quote.get("previous_close"):
                            quote["change"] = round(quote["price"] - quote["previous_close"], 2)
                            quote["change_percent"] = round(
                                (quote["change"] / quote["previous_close"]) * 100, 2
                            )
                        
                        await websocket.send_json({
                            "type": "quote",
                            "symbol": symbol,
                            "data": quote
                        })
                except Exception as e:
                    logger.error(f"Error fetching quote for {symbol}: {e}")
            
            await asyncio.sleep(update_interval)
            
        except asyncio.CancelledError:
            break
        except Exception as e:
            logger.error(f"Stream error: {e}")
            await asyncio.sleep(update_interval)


@router.websocket("/ws/market")
async def websocket_market(websocket: WebSocket):
    """WebSocket for market-wide updates (indices, news alerts)."""
    await websocket.accept()
    
    try:
        while True:
            # Stream market summary
            summary = {
                "type": "market_summary",
                "indices": {
                    "SP500": {"value": 4567.23, "change": 12.45, "change_percent": 0.27},
                    "NASDAQ": {"value": 14234.56, "change": 45.67, "change_percent": 0.32},
                    "DOW": {"value": 34567.89, "change": -23.45, "change_percent": -0.07},
                },
                "market_status": "open" if is_market_open() else "closed",
            }
            
            await websocket.send_json(summary)
            await asyncio.sleep(30)  # Update every 30 seconds
            
    except WebSocketDisconnect:
        logger.info("Market WebSocket disconnected")
    except Exception as e:
        logger.error(f"Market WebSocket error: {e}")


def is_market_open() -> bool:
    """Check if US market is currently open."""
    from datetime import datetime
    import pytz
    
    try:
        eastern = pytz.timezone('US/Eastern')
        now = datetime.now(eastern)
        
        # Check weekday (0=Monday, 6=Sunday)
        if now.weekday() >= 5:
            return False
        
        # Market hours: 9:30 AM - 4:00 PM ET
        market_open = now.replace(hour=9, minute=30, second=0)
        market_close = now.replace(hour=16, minute=0, second=0)
        
        return market_open <= now <= market_close
    except Exception:
        return False

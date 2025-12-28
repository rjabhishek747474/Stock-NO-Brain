# Market Data Service - API Reference

Complete API documentation for the Market Data Service.

## Base URL
```
http://localhost:8003/api/market
```

## Authentication
Currently no authentication required for market data endpoints.

---

## Stocks

### Get Stock Info
```http
GET /stocks/{symbol}
```
Returns basic information about a stock.

**Response:**
```json
{
  "symbol": "AAPL",
  "name": "Apple Inc.",
  "exchange": "NASDAQ",
  "currency": "USD",
  "market_cap": 2850000000000,
  "sector": "Technology"
}
```

### Get Real-Time Quote
```http
GET /stocks/{symbol}/quote
```
Returns the current price and trading data.

**Response:**
```json
{
  "symbol": "AAPL",
  "price": 173.50,
  "previous_close": 172.25,
  "change": 1.25,
  "change_percent": 0.73,
  "volume": 45678900,
  "open": 172.80,
  "high": 174.20,
  "low": 172.10
}
```

### Get Historical Prices
```http
GET /stocks/{symbol}/prices?period=1y&interval=1d
```

**Parameters:**
| Param | Options | Default |
|-------|---------|---------|
| period | 1d, 5d, 1mo, 3mo, 6mo, 1y, 2y, 5y, max | 1y |
| interval | 1m, 5m, 15m, 30m, 1h, 1d, 1wk, 1mo | 1d |

**Response:**
```json
{
  "symbol": "AAPL",
  "period": "1y",
  "interval": "1d",
  "count": 252,
  "prices": [
    {"date": "2024-01-02", "open": 150.2, "high": 152.3, "low": 149.8, "close": 151.5, "volume": 34567890}
  ]
}
```

### Get Stock News
```http
GET /stocks/{symbol}/news
```

### Get Recommendations
```http
GET /stocks/{symbol}/recommendations
```

---

## Fundamentals

### Get Fundamentals
```http
GET /stocks/{symbol}/fundamentals
```

**Response:**
```json
{
  "symbol": "AAPL",
  "pe_ratio": 28.5,
  "forward_pe": 26.2,
  "eps": 6.05,
  "market_cap": 2850000000000,
  "dividend_yield": 0.005,
  "52_week_high": 198.23,
  "52_week_low": 143.90
}
```

---

## Market Indices

### Get All Indices
```http
GET /indices
```

**Response:**
```json
{
  "indices": [
    {"symbol": "SPY", "name": "S&P 500", "value": 456.78, "change": 2.34, "change_percent": 0.52}
  ],
  "market_breadth": {"advancing": 3, "declining": 1}
}
```

### Get Market Status
```http
GET /status
```

**Response:**
```json
{
  "status": "open",
  "session": "regular",
  "is_open": true,
  "timezone": "US/Eastern",
  "current_time": "2024-01-15T10:30:00",
  "sessions": {
    "pre_market": {"start": "04:00", "end": "09:30"},
    "regular": {"start": "09:30", "end": "16:00"},
    "after_hours": {"start": "16:00", "end": "20:00"}
  }
}
```

### Get Trending Stocks
```http
GET /trending
```

### Batch Quotes
```http
POST /quotes/batch
Content-Type: application/json

["AAPL", "MSFT", "GOOGL"]
```

---

## Sectors

### Get All Sectors
```http
GET /sectors
```

**Response:**
```json
{
  "sectors": [
    {"id": "technology", "name": "Technology", "etf": "XLK", "change_percent": 1.5, "ytd_percent": 15.2}
  ],
  "summary": {
    "average_change": 0.8,
    "best_sector": {"name": "Technology", "change": 1.5},
    "worst_sector": {"name": "Energy", "change": -0.3}
  }
}
```

### Get Sector Heatmap
```http
GET /sectors/heatmap
```

### Get Sector Details
```http
GET /sectors/{sector_id}
```

---

## Earnings

### Get Earnings Calendar
```http
GET /earnings/calendar?days_ahead=7&days_behind=7
```

### Get Upcoming Earnings
```http
GET /earnings/upcoming?limit=10
```

### Get Recent Earnings
```http
GET /earnings/recent?limit=10
```

### Get Stock Earnings History
```http
GET /earnings/{symbol}
```

---

## Search

### Search Stocks
```http
GET /search?query=apple
```

---

## WebSocket Streaming

### Real-Time Quote Stream
```
ws://localhost:8003/ws/quotes/{symbols}
```

**Example:**
```javascript
const ws = new WebSocket('ws://localhost:8003/ws/quotes/AAPL,MSFT,GOOGL');

ws.onmessage = (event) => {
  const data = JSON.parse(event.data);
  if (data.type === 'quote') {
    console.log(`${data.symbol}: $${data.data.price}`);
  }
};

// Send ping to keep alive
ws.send(JSON.stringify({type: 'ping'}));

// Subscribe to more symbols
ws.send(JSON.stringify({type: 'subscribe', symbols: ['TSLA']}));
```

**Message Types:**
| Type | Description |
|------|-------------|
| `quote` | Price update for a symbol |
| `heartbeat` | Keep-alive message (every 30s) |
| `pong` | Response to ping |

### Market WebSocket
```
ws://localhost:8003/ws/market
```
Streams market-wide updates including indices and status.

---

## Error Responses

All errors follow this format:
```json
{
  "error": {
    "code": "NOT_FOUND",
    "message": "Stock INVALID not found"
  }
}
```

| Status Code | Description |
|-------------|-------------|
| 400 | Bad Request - Invalid parameters |
| 404 | Not Found - Symbol doesn't exist |
| 500 | Internal Server Error |
| 503 | Service Unavailable |

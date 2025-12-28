# Stockless - AI-Powered Stock Market Learning & Paper Trading Platform

<div align="center">

![Stockless Banner](https://img.shields.io/badge/Stockless-Stock%20Market%20Learning-4F46E5?style=for-the-badge&logo=chartmogul&logoColor=white)

**Master the Stock Market Without Risking Real Money**

[![React](https://img.shields.io/badge/React-18.x-61DAFB?logo=react)](https://reactjs.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.104+-009688?logo=fastapi)](https://fastapi.tiangolo.com/)
[![TypeScript](https://img.shields.io/badge/TypeScript-5.x-3178C6?logo=typescript)](https://www.typescriptlang.org/)
[![Python](https://img.shields.io/badge/Python-3.12-3776AB?logo=python)](https://python.org/)

</div>

---

## 🎯 Problem Statement

**The Challenge:** Millions of people want to learn stock market investing but face critical barriers:

1. **Fear of Losing Money** - New investors are terrified of making expensive mistakes with real capital
2. **No Safe Practice Environment** - Unlike other skills, there's no "practice mode" for trading
3. **Information Overload** - Financial concepts are scattered across books, videos, and courses with no structured path
4. **Analysis Paralysis** - Too many stocks, indicators, and strategies without guidance on where to start
5. **Lack of Accountability** - No way to track decisions, learn from mistakes, or measure improvement
6. **Market Access Barriers** - Indian and international markets have different symbols, timings, and data sources

---

## 💡 Our Solution

**Stockless** is an all-in-one platform that transforms how people learn investing through:

| Problem | Solution |
|---------|----------|
| Fear of losing money | **Paper Trading** with $100,000 virtual capital |
| No practice environment | **Real-time market simulation** with actual stock prices |
| Information overload | **Structured learning modules** from basics to advanced strategies |
| Analysis paralysis | **Stock screeners** and **AI-powered scoring** to find opportunities |
| Lack of accountability | **Trading journal**, **performance analytics**, and **gamification** |
| Market access barriers | **Unified support** for NSE (India) and US markets |

---

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────────────────┐
│                          FRONTEND (React + Vite)                        │
│    Dashboard │ Learning │ Screener │ Paper Trading │ Stock Analysis     │
└─────────────────────────────────────────────────────────────────────────┘
                                    │
                                    ▼
┌─────────────────────────────────────────────────────────────────────────┐
│                         MICROSERVICES (FastAPI)                         │
├─────────────────┬─────────────────┬─────────────────┬──────────────────┤
│  User Service   │ Trading Service │ Market Service  │ Learning Service │
│   (Port 8001)   │   (Port 8002)   │   (Port 8003)   │   (Port 8004)    │
├─────────────────┼─────────────────┼─────────────────┼──────────────────┤
│ • Authentication│ • Paper Trading │ • Real-time     │ • Courses        │
│ • User Profiles │ • Order Mgmt    │   Quotes        │ • Modules        │
│ • Sessions      │ • Positions     │ • Historical    │ • Progress       │
│                 │ • Risk Mgmt     │   Data          │ • Quizzes        │
│                 │ • Gamification  │ • Search        │                  │
│                 │ • Leaderboards  │ • India/US      │                  │
└─────────────────┴─────────────────┴─────────────────┴──────────────────┘
                                    │
                    ┌───────────────┼───────────────┐
                    ▼               ▼               ▼
              PostgreSQL        Redis        Yahoo Finance
              (Database)       (Cache)          (API)
```

---

## ✨ Features (Chronological Development)

### Phase 1: Core Infrastructure

#### 1. User Authentication & Management
- Email/password registration with validation
- JWT-based authentication with refresh tokens
- Password strength indicator
- Session management with Redis

#### 2. Market Data Service
- **Real-time stock quotes** via Yahoo Finance integration
- Support for **NSE/BSE (Indian)** and **US stocks**
- Historical OHLCV data for charting
- Stock fundamentals (P/E, EPS, market cap, etc.)
- Sector performance tracking
- Stock search by name or symbol

#### 3. Interactive Stock Charts
- Candlestick charts with TradingView-style UI
- Multiple timeframes (1D, 1W, 1M, 3M, 1Y, 5Y)
- Volume indicators
- 52-week high/low markers

---

### Phase 2: Learning Platform

#### 4. Structured Learning Modules
- **Module 1:** Stock Market Basics
- **Module 2:** Fundamental Analysis
- **Module 3:** Technical Analysis
- **Module 4:** Options Trading
- Interactive lessons with markdown content
- Progress tracking per user
- Quiz system with scoring

#### 5. Stock Screener
- Pre-built screeners (Value Stocks, Growth Stocks, Dividend Plays)
- AI-powered stock scoring (0-100)
- Multi-factor analysis (Value, Growth, Momentum, Quality)
- Sector-based filtering

---

### Phase 3: Paper Trading MVP

#### 6. Virtual Trading Account
- $100,000 starting virtual capital
- Auto-creation on first visit
- Real-time portfolio valuation

#### 7. Order Management
- Market orders with instant execution
- Limit orders with price triggers
- Stop-loss order support
- Order history and status tracking

#### 8. Position Tracking
- Real-time P&L calculation
- Average cost basis tracking
- Unrealized/realized gains
- Multi-stock portfolio view

#### 9. Risk Management
- Pre-trade order validation
- Position sizing calculator
- Risk/reward ratio analysis
- Daily loss limits

#### 10. Trading Journal
- Log trades with notes
- Tag entries (Setup, Mistake, Win, Loss)
- Search and filter entries
- Performance statistics

#### 11. Historical Replay
- Simulate trading on past dates
- Time controls (advance, pause, jump)
- Practice with historical data

---

### Phase 4: Social & Gamification

#### 12. Leaderboards
- Rankings by return, win rate, Sharpe ratio
- Percentile ranking (Top X%)
- Shareable performance cards
- Top performers showcase

#### 13. Gamification System
**15 Badges:**
| Badge | Requirement |
|-------|-------------|
| 🎯 First Steps | Complete first trade |
| 📈 Active Trader | 50+ trades |
| 👑 Trading Legend | 500+ trades |
| 💰 Money Doubler | 100%+ returns |
| 🔥 On Fire | 5 consecutive winning trades |
| 📝 Journal Keeper | 10+ journal entries |

**10 Levels:**
Newbie → Apprentice → Trader → Investor → Pro Trader → Expert → Master → Elite → Legend → Trading God

#### 14. API Access for Bots
- Generate API keys for automated trading
- Permission-based access (read, trade, account)
- Rate limiting and usage tracking
- Sandbox environment for algo testing

---

### Phase 5: Advanced Features

#### 15. Options Simulator
- **Black-Scholes pricing model**
- Full **Greeks calculation** (Delta, Gamma, Theta, Vega, Rho)
- Option chain generation
- Strategy analysis:
  - Covered Call
  - Protective Put
  - Straddle
  - Bull Call Spread

#### 16. Multi-Asset Support (Crypto)
- 10 popular cryptocurrencies (BTC, ETH, SOL, etc.)
- 24/7 trading simulation
- Fractional quantities
- Crypto-specific charts

#### 17. Push Notifications
- Price alert triggers
- Order fill notifications
- Achievement unlocks
- Subscription preferences

#### 18. Stock Search Autocomplete
- Search by company name or symbol
- Dropdown with matching results
- Auto-fill from stock detail page
- Support for Indian (.NS) and US stocks

---

## 🚀 Quick Start

### Prerequisites
- **Node.js** 18+
- **Python** 3.12+
- **PostgreSQL** 15+
- **Redis** 7+

### Installation

```bash
# Clone the repository
git clone https://github.com/yourusername/StockMarket-No-Brain.git
cd StockMarket-No-Brain

# Install frontend dependencies
cd frontend
npm install

# Install backend dependencies (for each service)
cd ../services/user-service
pip install -r requirements.txt

cd ../trading-service
pip install -r requirements.txt

cd ../market-data-service
pip install -r requirements.txt

cd ../learning-service
pip install -r requirements.txt
```

### Environment Setup

Create `.env` files for each service with:

```env
# Database
DATABASE_URL=postgresql+asyncpg://postgres:postgres@localhost:5432/stockless

# Redis
REDIS_URL=redis://localhost:6379

# JWT
JWT_SECRET_KEY=your-secret-key

# Service URLs
USER_SERVICE_URL=http://localhost:8001
MARKET_SERVICE_URL=http://localhost:8003
```

### Running the Application

```bash
# Terminal 1: Frontend
cd frontend
npm run dev

# Terminal 2: User Service
cd services/user-service
python -m uvicorn app.main:app --host 0.0.0.0 --port 8001 --reload

# Terminal 3: Trading Service
cd services/trading-service
python -m uvicorn app.main:app --host 0.0.0.0 --port 8002 --reload

# Terminal 4: Market Data Service
cd services/market-data-service
python -m uvicorn app.main:app --host 0.0.0.0 --port 8003 --reload

# Terminal 5: Learning Service
cd services/learning-service
python -m uvicorn app.main:app --host 0.0.0.0 --port 8004 --reload
```

### Access Points

| Service | URL |
|---------|-----|
| Frontend | http://localhost:3000 |
| Trading API Docs | http://localhost:8002/docs |
| Market API Docs | http://localhost:8003/docs |
| Learning API Docs | http://localhost:8004/docs |

---

## 📁 Project Structure

```
StockMarket-No-Brain/
├── frontend/                     # React + Vite + TypeScript
│   ├── src/
│   │   ├── components/          # Reusable UI components
│   │   ├── pages/               # Route pages
│   │   ├── services/            # API clients
│   │   ├── stores/              # Zustand state management
│   │   └── styles/              # CSS and Tailwind
│   └── package.json
│
├── services/
│   ├── user-service/            # Authentication & user management
│   │   ├── app/
│   │   │   ├── api/             # API routes
│   │   │   ├── core/            # Config, database, security
│   │   │   └── models/          # SQLAlchemy models
│   │   └── requirements.txt
│   │
│   ├── trading-service/         # Paper trading engine
│   │   ├── app/
│   │   │   ├── api/             # Trading, positions, orders, etc.
│   │   │   ├── models/          # Trading, gamification, notifications
│   │   │   └── services/        # Order executor, risk engine
│   │   └── requirements.txt
│   │
│   ├── market-data-service/     # Stock data & quotes
│   │   ├── app/
│   │   │   ├── api/             # Stocks, search, fundamentals
│   │   │   └── services/        # Yahoo Finance integration
│   │   └── requirements.txt
│   │
│   └── learning-service/        # Educational content
│       ├── app/
│       │   ├── api/             # Courses, modules, progress
│       │   └── content/         # Course markdown files
│       └── requirements.txt
│
└── docker-compose.yml           # Container orchestration
```

---

## 🛠️ Tech Stack

### Frontend
- **React 18** - UI components
- **TypeScript** - Type safety
- **Vite** - Fast bundling
- **Tailwind CSS** - Styling
- **TanStack Query** - Data fetching
- **Zustand** - State management
- **Recharts** - Charting

### Backend
- **FastAPI** - High-performance Python API
- **SQLAlchemy** - ORM
- **PostgreSQL** - Primary database
- **Redis** - Caching & sessions
- **Pydantic** - Data validation
- **yfinance** - Market data
- **SciPy** - Options pricing

---

## 📊 API Endpoints Summary

### Trading Service (v2.0.0)

| Category | Endpoint | Description |
|----------|----------|-------------|
| **Core** | `POST /api/simulator/orders` | Place an order |
| | `GET /api/simulator/positions` | List positions |
| | `GET /api/simulator/pnl` | Get P&L summary |
| **Risk** | `POST /api/risk/validate` | Pre-trade validation |
| | `POST /api/risk/position-size` | Calculate position size |
| **Journal** | `POST /api/journal` | Create journal entry |
| | `GET /api/journal` | List entries |
| **Social** | `GET /api/leaderboard/rankings` | Get leaderboard |
| | `GET /api/gamification/profile` | User XP & badges |
| **Options** | `POST /api/options/chain` | Generate option chain |
| | `POST /api/options/strategy` | Analyze strategy |
| **Crypto** | `GET /api/assets/crypto/list` | List cryptocurrencies |

---

## 🎓 Learning Path

1. **Getting Started**
   - Create an account
   - Complete "Stock Market Basics" module
   - Start with paper trading

2. **Practice Trading**
   - Search for stocks by company name
   - Place your first trade
   - Track your positions

3. **Improve Skills**
   - Study fundamental analysis
   - Learn technical patterns
   - Use the trading journal

4. **Compete & Achieve**
   - Earn badges for milestones
   - Climb the leaderboard
   - Share your performance

---

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

---

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

---

## 🙏 Acknowledgments

- [Yahoo Finance](https://finance.yahoo.com/) for market data
- [TradingView](https://www.tradingview.com/) for charting inspiration
- [FastAPI](https://fastapi.tiangolo.com/) for the amazing framework
- All contributors and testers

---

<div align="center">

**Made with ❤️ for aspiring investors**

[Report Bug](https://github.com/yourusername/StockMarket-No-Brain/issues) · [Request Feature](https://github.com/yourusername/StockMarket-No-Brain/issues)

</div>

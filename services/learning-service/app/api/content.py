"""
Static learning content API with curated resources from:
- Zerodha Varsity
- Investopedia
- StockCharts ChartSchool
- NSE India & NISM
"""

from fastapi import APIRouter, Query
from typing import Optional, List, Dict, Any
from datetime import datetime

router = APIRouter(prefix="/content", tags=["Learning Content"])


# =====================================
# COMPREHENSIVE LEARNING CONTENT
# =====================================

LEARNING_MODULES = {
    "basics": {
        "id": "basics",
        "title": "Market Basics",
        "subtitle": "Start Your Investment Journey",
        "description": "Learn the fundamentals of stock markets, including how they work, key terminology, and essential concepts for beginners.",
        "icon": "BookOpen",
        "color": "from-blue-500 to-cyan-500",
        "source": "Zerodha Varsity",
        "source_url": "https://zerodha.com/varsity/module/introduction-to-stock-markets/",
        "chapters": [
            {
                "id": "b1",
                "title": "The Stock Market Ecosystem",
                "duration": 15,
                "lessons": [
                    {
                        "id": "b1-1",
                        "title": "What is a Stock?",
                        "content": """
## What is a Stock?

A **stock** (also called equity or share) represents ownership in a company. When you buy a stock, you become a partial owner of that company.

### Key Points:
- **Ownership**: Stocks give you a claim on the company's assets and earnings
- **Voting Rights**: Common stockholders can vote on corporate decisions
- **Dividends**: Companies may share profits with shareholders
- **Capital Gains**: Profit from selling stocks at a higher price

### Example:
If a company has 1,000 shares and you own 100, you own 10% of the company.

### Why Companies Issue Stocks?
1. Raise capital for expansion
2. Pay off debt
3. Fund new projects
4. Allow early investors to exit

> 💡 **Source**: [Zerodha Varsity - Introduction to Stock Markets](https://zerodha.com/varsity/chapter/the-stock-market/)
                        """,
                        "quiz": [
                            {
                                "question": "What does owning a stock represent?",
                                "options": ["A loan to the company", "Partial ownership in the company", "A guarantee of profits", "Employment with the company"],
                                "correct": 1,
                                "explanation": "Stocks represent partial ownership in a company, making you a shareholder."
                            }
                        ]
                    },
                    {
                        "id": "b1-2",
                        "title": "Stock Exchanges (NSE & BSE)",
                        "content": """
## Stock Exchanges in India

Stock exchanges are marketplaces where buyers and sellers trade securities.

### National Stock Exchange (NSE)
- **Established**: 1992
- **Index**: NIFTY 50
- **Type**: Electronic trading
- **Website**: [nseindia.com](https://www.nseindia.com/)

### Bombay Stock Exchange (BSE)
- **Established**: 1875 (Asia's oldest)
- **Index**: SENSEX (30 stocks)
- **Located**: Dalal Street, Mumbai

### How Trading Works:
1. **Market Hours**: 9:15 AM - 3:30 PM (Monday-Friday)
2. **Pre-Open Session**: 9:00 AM - 9:15 AM
3. **Closing Session**: 3:40 PM - 4:00 PM

### Order Types:
- **Market Order**: Buy/sell at current price
- **Limit Order**: Buy/sell at specified price
- **Stop Loss**: Automatic sell if price falls

> 📚 **Learn More**: [NSE Courses](https://www.nseindia.com/learn)
                        """,
                        "quiz": [
                            {
                                "question": "Which is Asia's oldest stock exchange?",
                                "options": ["NSE", "BSE", "Shanghai Stock Exchange", "Tokyo Stock Exchange"],
                                "correct": 1,
                                "explanation": "BSE (Bombay Stock Exchange) was established in 1875, making it Asia's oldest."
                            }
                        ]
                    },
                    {
                        "id": "b1-3",
                        "title": "SEBI - The Market Regulator",
                        "content": """
## Securities and Exchange Board of India (SEBI)

SEBI is the regulatory body that oversees the Indian securities market.

### Key Functions:
1. **Investor Protection**: Ensures fair practices
2. **Market Development**: Creates new products
3. **Regulation**: Sets rules for participants
4. **Enforcement**: Takes action against violations

### SEBI Regulates:
- Stock exchanges (NSE, BSE)
- Brokers and sub-brokers
- Mutual funds
- Foreign Institutional Investors (FIIs)
- Credit rating agencies

### Important Rules:
- KYC mandatory for all investors
- Insider trading is illegal
- Companies must disclose material information
- Minimum public shareholding: 25%

> 🔗 **Official Website**: [sebi.gov.in](https://www.sebi.gov.in/)
                        """,
                        "quiz": [
                            {
                                "question": "What is SEBI's primary role?",
                                "options": ["Set interest rates", "Regulate securities markets", "Print currency", "Manage banks"],
                                "correct": 1,
                                "explanation": "SEBI regulates and develops the securities market while protecting investor interests."
                            }
                        ]
                    }
                ]
            },
            {
                "id": "b2",
                "title": "Understanding IPOs & Secondary Markets",
                "duration": 20,
                "lessons": [
                    {
                        "id": "b2-1",
                        "title": "Initial Public Offering (IPO)",
                        "content": """
## What is an IPO?

An **IPO (Initial Public Offering)** is when a private company offers its shares to the public for the first time.

### Why Companies Go Public:
- Raise capital for expansion
- Increase visibility and credibility
- Allow early investors to exit
- Employee stock options liquidity

### IPO Process:
1. **Hire Investment Bankers** - Underwriters manage the IPO
2. **Due Diligence** - Audits and documentation
3. **DRHP Filing** - Draft Red Herring Prospectus to SEBI
4. **Roadshows** - Marketing to institutional investors
5. **Pricing** - Book building or fixed price
6. **Allotment** - Shares allocated to bidders
7. **Listing** - Trading begins on exchange

### Key Terms:
- **Face Value**: Base price of the share (often ₹10)
- **Issue Price**: Price at which shares are offered
- **Lot Size**: Minimum shares you can apply for
- **Grey Market Premium (GMP)**: Unofficial pre-listing price

> 📖 **Source**: [Zerodha Varsity - IPO](https://zerodha.com/varsity/chapter/ipo/)
                        """,
                        "quiz": [
                            {
                                "question": "What does IPO stand for?",
                                "options": ["Internal Price Offering", "Initial Public Offering", "Indian Private Organization", "Investment Portfolio Option"],
                                "correct": 1,
                                "explanation": "IPO stands for Initial Public Offering - when a company first sells shares to the public."
                            }
                        ]
                    },
                    {
                        "id": "b2-2",
                        "title": "Primary vs Secondary Markets",
                        "content": """
## Primary vs Secondary Markets

### Primary Market
Where new securities are created and sold for the first time.

**Characteristics:**
- Companies sell directly to investors
- Money goes to the company
- IPOs happen here
- Fixed pricing

### Secondary Market
Where existing securities are traded between investors.

**Characteristics:**
- NSE and BSE are secondary markets
- Trading happens between investors
- Company doesn't receive money
- Prices determined by supply/demand

### Key Differences:
| Feature | Primary | Secondary |
|---------|---------|-----------|
| Seller | Company | Investor |
| Buyer | Investor | Investor |
| Price | Fixed/Book-built | Market-driven |
| Frequency | One-time | Continuous |

> 🎓 **Practice**: [Investopedia Simulator](https://www.investopedia.com/simulator/)
                        """,
                        "quiz": [
                            {
                                "question": "In which market does an IPO take place?",
                                "options": ["Secondary Market", "Primary Market", "Money Market", "Derivatives Market"],
                                "correct": 1,
                                "explanation": "IPOs happen in the Primary Market where new securities are first issued."
                            }
                        ]
                    }
                ]
            }
        ],
        "external_resources": [
            {"title": "Zerodha Varsity - Introduction Module", "url": "https://zerodha.com/varsity/module/introduction-to-stock-markets/", "type": "course"},
            {"title": "NSE Investor Education", "url": "https://www.nseindia.com/learn", "type": "course"},
            {"title": "Investopedia Stock Basics", "url": "https://www.investopedia.com/stocks-4427785", "type": "article"},
        ]
    },
    
    "technical": {
        "id": "technical",
        "title": "Technical Analysis",
        "subtitle": "Master Chart Reading",
        "description": "Learn to analyze price charts, identify patterns, and use technical indicators to make trading decisions.",
        "icon": "LineChart",
        "color": "from-purple-500 to-pink-500",
        "source": "StockCharts ChartSchool + Zerodha Varsity",
        "source_url": "https://chartschool.stockcharts.com/",
        "chapters": [
            {
                "id": "t1",
                "title": "Candlestick Charting",
                "duration": 25,
                "lessons": [
                    {
                        "id": "t1-1",
                        "title": "Introduction to Candlesticks",
                        "content": """
## Japanese Candlestick Charts

Candlesticks are the most popular way to visualize price movements. Each candle shows 4 prices for a time period.

### Anatomy of a Candlestick:
```
      │  ← Upper Shadow (Wick)
    ┌─┴─┐
    │   │ ← Body (Open to Close)
    └─┬─┘
      │  ← Lower Shadow (Wick)
```

### The 4 Components:
1. **Open**: Price at start of period
2. **High**: Highest price reached
3. **Low**: Lowest price reached
4. **Close**: Price at end of period

### Colors:
- **Green/White**: Close > Open (Bullish)
- **Red/Black**: Close < Open (Bearish)

### Why Candlesticks?
- Visual representation of market psychology
- Show supply/demand battles
- Pattern recognition for predictions

> 📊 **Learn More**: [StockCharts ChartSchool](https://chartschool.stockcharts.com/table-of-contents/chart-analysis/chart-types/candlestick-chart)
                        """,
                        "quiz": [
                            {
                                "question": "What does a green candlestick indicate?",
                                "options": ["Price went down", "Price went up (Close > Open)", "No price change", "High volume"],
                                "correct": 1,
                                "explanation": "A green candlestick means the closing price was higher than the opening price."
                            }
                        ]
                    },
                    {
                        "id": "t1-2",
                        "title": "Single Candlestick Patterns",
                        "content": """
## Key Single Candlestick Patterns

### 1. Doji
```
    │
   ─┼─   Open ≈ Close
    │
```
**Meaning**: Indecision in the market. Neither bulls nor bears won.

### 2. Hammer (Bullish)
```
    ┌─┐
    └─┘
     │
     │
```
**Found at**: Bottom of downtrend
**Signal**: Potential reversal upward

### 3. Shooting Star (Bearish)
```
     │
     │
    ┌─┐
    └─┘
```
**Found at**: Top of uptrend
**Signal**: Potential reversal downward

### 4. Marubozu
```
    ┌───┐
    │   │  No shadows
    └───┘
```
**Meaning**: Strong conviction (bullish if green, bearish if red)

### Trading Tip:
Never trade on a single candle. Always look for confirmation!

> 📖 **Source**: [Zerodha Varsity - Single Candlestick Patterns](https://zerodha.com/varsity/chapter/single-candlestick-patterns-part-1/)
                        """,
                        "quiz": [
                            {
                                "question": "A Hammer pattern at the bottom of a downtrend signals?",
                                "options": ["Continue selling", "Potential bullish reversal", "More downtrend", "No signal"],
                                "correct": 1,
                                "explanation": "A Hammer at the bottom suggests buyers are stepping in, potentially reversing the downtrend."
                            }
                        ]
                    }
                ]
            },
            {
                "id": "t2",
                "title": "Technical Indicators",
                "duration": 30,
                "lessons": [
                    {
                        "id": "t2-1",
                        "title": "Moving Averages",
                        "content": """
## Moving Averages (MA)

Moving averages smooth out price data to identify trends.

### Types:
1. **Simple Moving Average (SMA)**: Average of prices over N periods
2. **Exponential Moving Average (EMA)**: Gives more weight to recent prices

### Popular Settings:
- **20 EMA**: Short-term trend
- **50 SMA**: Medium-term trend  
- **200 SMA**: Long-term trend

### Trading Strategies:
1. **Trend Following**: Price above MA = uptrend, below = downtrend
2. **Golden Cross**: 50 SMA crosses above 200 SMA (bullish)
3. **Death Cross**: 50 SMA crosses below 200 SMA (bearish)
4. **Support/Resistance**: MAs often act as dynamic support/resistance

### Formula:
```
SMA = (P1 + P2 + ... + Pn) / n

EMA = Price(t) × k + EMA(y) × (1 − k)
where k = 2 / (N + 1)
```

> 📊 **Chart Tool**: [StockCharts](https://stockcharts.com/freecharts/)
                        """,
                        "quiz": [
                            {
                                "question": "What is a Golden Cross?",
                                "options": ["Price making new high", "50 SMA crossing above 200 SMA", "High trading volume", "Stock split"],
                                "correct": 1,
                                "explanation": "A Golden Cross is when the 50-day SMA crosses above the 200-day SMA, a bullish signal."
                            }
                        ]
                    },
                    {
                        "id": "t2-2",
                        "title": "RSI - Relative Strength Index",
                        "content": """
## RSI (Relative Strength Index)

RSI is a momentum oscillator that measures speed and change of price movements.

### Key Levels:
- **0-30**: Oversold (potential buy zone)
- **30-70**: Neutral zone
- **70-100**: Overbought (potential sell zone)

### RSI Formula:
```
RSI = 100 - [100 / (1 + RS)]

RS = Average Gain / Average Loss (over 14 periods)
```

### Trading Signals:
1. **Oversold Bounce**: Buy when RSI goes below 30, then rises back above
2. **Overbought Rejection**: Sell when RSI goes above 70, then falls back below
3. **Divergence**: Price makes new high but RSI doesn't = bearish divergence

### RSI Divergence Example:
```
Price:  Higher High ↗
RSI:    Lower High ↘
Signal: Bearish Divergence - potential reversal
```

⚠️ **Warning**: Don't use RSI alone. Combine with price action.

> 📖 **Source**: [Zerodha Varsity - RSI](https://zerodha.com/varsity/chapter/indicators-part-i/)
                        """,
                        "quiz": [
                            {
                                "question": "An RSI reading of 25 indicates the stock is:",
                                "options": ["Overbought", "Oversold", "Neutral", "Trending sideways"],
                                "correct": 1,
                                "explanation": "RSI below 30 indicates oversold conditions, suggesting the stock may be due for a bounce."
                            }
                        ]
                    },
                    {
                        "id": "t2-3",
                        "title": "MACD - Moving Average Convergence Divergence",
                        "content": """
## MACD Indicator

MACD shows the relationship between two moving averages of a price.

### Components:
1. **MACD Line**: 12 EMA - 26 EMA
2. **Signal Line**: 9 EMA of MACD Line
3. **Histogram**: MACD Line - Signal Line

### Trading Signals:
1. **Bullish Crossover**: MACD crosses above Signal Line
2. **Bearish Crossover**: MACD crosses below Signal Line
3. **Zero Line Cross**: Strong trend confirmation
4. **Divergence**: Price vs MACD direction mismatch

### Visual:
```
        MACD Line ───
        Signal Line - - -
        
           ▲    
          ███   Histogram (Green = Bullish)
         █████  
━━━━━━━━━█████━━━━━━ Zero Line
            ▓▓▓ 
             ▓  Histogram (Red = Bearish)
```

### Best Practices:
- Use MACD for trend direction
- Combine with support/resistance
- Works best in trending markets

> 📊 **Practice**: [ChartSchool MACD Guide](https://chartschool.stockcharts.com/table-of-contents/technical-indicators-and-overlays/technical-indicators/moving-average-convergence-divergence-macd)
                        """,
                        "quiz": [
                            {
                                "question": "What creates a bullish MACD signal?",
                                "options": ["MACD line crossing below signal line", "MACD line crossing above signal line", "Both lines touching zero", "Histogram turning red"],
                                "correct": 1,
                                "explanation": "A bullish signal occurs when the MACD line crosses above the signal line."
                            }
                        ]
                    }
                ]
            },
            {
                "id": "t3",
                "title": "Chart Patterns",
                "duration": 25,
                "lessons": [
                    {
                        "id": "t3-1",
                        "title": "Support and Resistance",
                        "content": """
## Support and Resistance Levels

These are price levels where buying or selling pressure tends to emerge.

### Support
A price level where buying interest is strong enough to overcome selling pressure.
```
Price  │     
       │   ↘ ↘ ↘
       │━━━━━━━━━━━ Support Level
       │   ↗ ↗ ↗
```

### Resistance
A price level where selling interest is strong enough to overcome buying pressure.
```
Price  │   ↘ ↘ ↘
       │━━━━━━━━━━━ Resistance Level
       │   ↗ ↗ ↗
       │
```

### Key Concepts:
1. **Role Reversal**: Broken support becomes resistance (and vice versa)
2. **Strength**: More touches = stronger level
3. **Round Numbers**: ₹100, ₹500, ₹1000 are psychological levels

### How to Trade:
- **Buy near support** with stop below
- **Sell near resistance** with stop above
- **Breakout trades** when levels break with volume

> 📖 **Deep Dive**: [Zerodha Varsity - Support & Resistance](https://zerodha.com/varsity/chapter/support-resistance/)
                        """,
                        "quiz": [
                            {
                                "question": "When a support level is broken, it often becomes:",
                                "options": ["Stronger support", "Resistance", "Neutral zone", "Fibonacci level"],
                                "correct": 1,
                                "explanation": "This is called role reversal - broken support becomes new resistance."
                            }
                        ]
                    }
                ]
            }
        ],
        "external_resources": [
            {"title": "StockCharts ChartSchool", "url": "https://chartschool.stockcharts.com/", "type": "course"},
            {"title": "Zerodha Varsity - Technical Analysis", "url": "https://zerodha.com/varsity/module/technical-analysis/", "type": "course"},
            {"title": "TradingView - Practice Charting", "url": "https://www.tradingview.com/chart/", "type": "tool"},
        ]
    },
    
    "fundamental": {
        "id": "fundamental",
        "title": "Fundamental Analysis",
        "subtitle": "Evaluate Companies Like a Pro",
        "description": "Learn to analyze financial statements, calculate key ratios, and determine the intrinsic value of stocks.",
        "icon": "Calculator",
        "color": "from-green-500 to-emerald-500",
        "source": "Zerodha Varsity",
        "source_url": "https://zerodha.com/varsity/module/fundamental-analysis/",
        "chapters": [
            {
                "id": "f1",
                "title": "Financial Statements",
                "duration": 30,
                "lessons": [
                    {
                        "id": "f1-1",
                        "title": "Reading an Annual Report",
                        "content": """
## Understanding Annual Reports

An annual report contains everything about a company's performance.

### Key Sections:
1. **Director's Letter**: Management's view of the business
2. **Management Discussion (MD&A)**: Detailed analysis of performance
3. **Financial Statements**: Numbers that matter
4. **Auditor's Report**: Independent verification
5. **Notes to Accounts**: Fine print details

### The Three Financial Statements:
1. **Income Statement (P&L)**: Revenue, expenses, profit
2. **Balance Sheet**: Assets, liabilities, equity
3. **Cash Flow Statement**: Actual cash movements

### Red Flags to Watch:
⚠️ Qualified auditor opinion
⚠️ Related party transactions
⚠️ Frequent changes in accounting policies
⚠️ Large contingent liabilities

> 📖 **Source**: [Zerodha Varsity - Understanding Annual Reports](https://zerodha.com/varsity/chapter/understanding-the-annual-report-of-a-company/)
                        """,
                        "quiz": [
                            {
                                "question": "Which financial statement shows a company's profitability?",
                                "options": ["Balance Sheet", "Cash Flow Statement", "Income Statement (P&L)", "Notes to Accounts"],
                                "correct": 2,
                                "explanation": "The Income Statement (Profit & Loss) shows revenue, expenses, and profit over a period."
                            }
                        ]
                    },
                    {
                        "id": "f1-2",
                        "title": "Balance Sheet Analysis",
                        "content": """
## The Balance Sheet

Shows what a company owns (assets) and owes (liabilities) at a point in time.

### The Accounting Equation:
```
Assets = Liabilities + Shareholders' Equity
```

### Key Components:

**ASSETS (What company owns)**
- Current Assets: Cash, receivables, inventory
- Non-current Assets: Property, equipment, intangibles

**LIABILITIES (What company owes)**
- Current Liabilities: Payables, short-term debt
- Non-current Liabilities: Long-term debt, deferred taxes

**EQUITY (Shareholders' stake)**
- Share Capital
- Retained Earnings
- Reserves

### Important Ratios:
| Ratio | Formula | Ideal |
|-------|---------|-------|
| Current Ratio | Current Assets / Current Liabilities | > 1.5 |
| Debt-to-Equity | Total Debt / Equity | < 1 |
| Quick Ratio | (Current Assets - Inventory) / Current Liabilities | > 1 |

> 📊 **Practice**: Analyze any company on [Screener.in](https://www.screener.in/)
                        """,
                        "quiz": [
                            {
                                "question": "A Current Ratio of 0.5 indicates:",
                                "options": ["Strong liquidity", "Weak liquidity - may struggle to pay short-term debts", "Good profitability", "High growth"],
                                "correct": 1,
                                "explanation": "A current ratio below 1 means the company has more short-term liabilities than assets to cover them."
                            }
                        ]
                    }
                ]
            },
            {
                "id": "f2",
                "title": "Valuation Ratios",
                "duration": 25,
                "lessons": [
                    {
                        "id": "f2-1",
                        "title": "P/E Ratio & Earnings",
                        "content": """
## Price-to-Earnings (P/E) Ratio

The most commonly used valuation metric.

### Formula:
```
P/E Ratio = Market Price per Share / Earnings per Share (EPS)

EPS = Net Profit / Total Shares Outstanding
```

### How to Interpret:
- **Low P/E (< 15)**: Undervalued OR company has problems
- **Medium P/E (15-25)**: Fairly valued
- **High P/E (> 25)**: Overvalued OR high growth expected

### P/E Types:
1. **Trailing P/E**: Based on last 12 months earnings
2. **Forward P/E**: Based on expected future earnings

### Sector Comparison:
| Sector | Typical P/E Range |
|--------|-------------------|
| IT/Tech | 25-40 |
| Banking | 8-15 |
| FMCG | 30-50 |
| Pharma | 20-35 |

### PEG Ratio:
```
PEG = P/E Ratio / Expected Growth Rate

PEG < 1 = Undervalued for its growth
```

> 📖 **Source**: [Zerodha Varsity - PE Ratio](https://zerodha.com/varsity/chapter/the-pe-ratio/)
                        """,
                        "quiz": [
                            {
                                "question": "A stock with P/E of 10 and expected growth of 20% has a PEG of:",
                                "options": ["2", "0.5", "200", "10"],
                                "correct": 1,
                                "explanation": "PEG = P/E / Growth Rate = 10 / 20 = 0.5 (undervalued for its growth)"
                            }
                        ]
                    },
                    {
                        "id": "f2-2",
                        "title": "ROE & ROCE",
                        "content": """
## Return Ratios

These measure how efficiently a company uses capital.

### Return on Equity (ROE)
How much profit a company generates with shareholders' money.
```
ROE = Net Profit / Shareholders' Equity × 100

Good ROE: > 15%
Excellent ROE: > 20%
```

### Return on Capital Employed (ROCE)
Shows efficiency of all capital (debt + equity).
```
ROCE = EBIT / Capital Employed × 100

Capital Employed = Total Assets - Current Liabilities
```

### DuPont Analysis:
Breaks down ROE into three components:
```
ROE = Net Margin × Asset Turnover × Financial Leverage
    = (Net Income/Sales) × (Sales/Assets) × (Assets/Equity)
```

### Example:
Company A: ROE 20%, Debt/Equity 0.5 (Good!)
Company B: ROE 20%, Debt/Equity 3 (Risky - high leverage)

> 🔍 Look for companies with high ROCE and low debt!
                        """,
                        "quiz": [
                            {
                                "question": "An ROE of 25% means:",
                                "options": ["25% of revenue is profit", "Company generates ₹25 for every ₹100 of shareholder equity", "Stock price is ₹25", "Company pays 25% dividend"],
                                "correct": 1,
                                "explanation": "ROE of 25% means the company earns ₹25 profit for every ₹100 of shareholders' money invested."
                            }
                        ]
                    }
                ]
            }
        ],
        "external_resources": [
            {"title": "Zerodha Varsity - Fundamental Analysis", "url": "https://zerodha.com/varsity/module/fundamental-analysis/", "type": "course"},
            {"title": "Screener.in - Stock Analysis", "url": "https://www.screener.in/", "type": "tool"},
            {"title": "NISM Certifications", "url": "https://www.nism.ac.in/", "type": "certification"},
        ]
    },
    
    "strategies": {
        "id": "strategies",
        "title": "Trading Strategies",
        "subtitle": "Build Your Trading System",
        "description": "Learn proven trading strategies for different market conditions, including position sizing and risk management.",
        "icon": "Target",
        "color": "from-orange-500 to-red-500",
        "source": "Zerodha Varsity + NSE India",
        "source_url": "https://zerodha.com/varsity/module/trading-systems/",
        "chapters": [
            {
                "id": "s1",
                "title": "Trading Styles",
                "duration": 20,
                "lessons": [
                    {
                        "id": "s1-1",
                        "title": "Intraday vs Positional Trading",
                        "content": """
## Trading Timeframes

### Intraday Trading (Day Trading)
All positions closed before market closes.

**Pros:**
- No overnight risk
- Quick profits possible
- Leverage available (5x-20x)

**Cons:**
- High stress and time commitment
- Transaction costs add up
- Requires quick decision-making

### Swing Trading (Days to Weeks)
Hold positions for short-term moves.

**Pros:**
- Doesn't need constant monitoring
- Captures larger moves
- Lower transaction costs

**Cons:**
- Overnight/weekend risk
- Capital blocked longer

### Position Trading (Weeks to Months)
Based on longer-term trends.

**Pros:**
- Lower stress
- Big moves, big profits
- Fewer decisions needed

**Cons:**
- Capital locked longer
- Patience required

### Which is Right for You?
| Factor | Intraday | Swing | Position |
|--------|----------|-------|----------|
| Time Required | 4-6 hrs/day | 1-2 hrs/day | 1 hr/week |
| Capital | ₹50K+ | ₹1L+ | ₹2L+ |
| Best For | Active traders | Working professionals | Long-term investors |

> 📖 **Practice First**: [Investopedia Simulator](https://www.investopedia.com/simulator/)
                        """,
                        "quiz": [
                            {
                                "question": "Which trading style requires the least daily time commitment?",
                                "options": ["Intraday Trading", "Swing Trading", "Position Trading", "All require equal time"],
                                "correct": 2,
                                "explanation": "Position trading requires the least time as it focuses on longer-term trends with fewer trades."
                            }
                        ]
                    }
                ]
            },
            {
                "id": "s2",
                "title": "Risk Management",
                "duration": 25,
                "lessons": [
                    {
                        "id": "s2-1",
                        "title": "Position Sizing",
                        "content": """
## Position Sizing - The Key to Survival

### The 1-2% Rule
Never risk more than 1-2% of your capital on a single trade.

**Example:**
- Capital: ₹1,00,000
- Max risk per trade: ₹1,000-2,000

### Calculating Position Size:
```
Position Size = Risk Amount / Stop Loss Distance

Example:
Capital: ₹1,00,000
Risk: 1% = ₹1,000
Stop Loss: 5% from entry

Stock Price: ₹100
Stop Loss at: ₹95 (₹5 risk per share)

Position Size = ₹1,000 / ₹5 = 200 shares
Investment = 200 × ₹100 = ₹20,000
```

### Risk-Reward Ratio
Only take trades where potential reward > potential risk
```
Minimum R:R = 1:2 (Risk ₹1 to make ₹2)
Better R:R = 1:3 (Risk ₹1 to make ₹3)
```

### The Math of Recovery:
| Loss | Required Gain to Recover |
|------|--------------------------|
| 10% | 11% |
| 20% | 25% |
| 50% | 100% |
| 80% | 400% |

⚠️ **Protect your capital!** A 50% loss needs 100% gain to recover.

> 📖 **Source**: [Zerodha Varsity - Risk Management](https://zerodha.com/varsity/chapter/risk-part-1-beta-value-at-risk/)
                        """,
                        "quiz": [
                            {
                                "question": "If you lose 50% of your capital, how much must you gain to recover?",
                                "options": ["50%", "75%", "100%", "150%"],
                                "correct": 2,
                                "explanation": "After losing 50%, you're at ₹50k. To get back to ₹100k, you need ₹50k gain = 100% of ₹50k."
                            }
                        ]
                    },
                    {
                        "id": "s2-2",
                        "title": "Stop Loss Strategies",
                        "content": """
## Stop Loss - Your Safety Net

### Types of Stop Loss:

**1. Fixed Percentage Stop**
Exit if position loses X% (e.g., 5-8%)

**2. Technical Stop**
Place below support level or moving average

**3. Volatility-Based Stop (ATR)**
```
Stop = Entry Price - (ATR × Multiplier)
Example: Entry ₹100, ATR ₹5, Multiplier 2
Stop = ₹100 - (₹5 × 2) = ₹90
```

**4. Trailing Stop**
Moves up with price, locks in profits
```
Entry: ₹100
Price moves to: ₹120
Trailing Stop (10%): ₹108
```

### Common Mistakes:
❌ Moving stop loss to avoid losses
❌ No stop loss at all
❌ Stop too tight (whipsawed often)
❌ Stop too wide (large losses)

### Golden Rule:
> "Decide your stop loss BEFORE entering the trade"

> 📊 **Practice**: Paper trade with stops on [Investopedia Simulator](https://www.investopedia.com/simulator/)
                        """,
                        "quiz": [
                            {
                                "question": "What is a trailing stop?",
                                "options": ["Fixed stop that never moves", "Stop that moves in the direction of profit", "Stop placed after market close", "Stop for intraday only"],
                                "correct": 1,
                                "explanation": "A trailing stop moves up as the price increases, helping lock in profits while allowing the trade to run."
                            }
                        ]
                    }
                ]
            }
        ],
        "external_resources": [
            {"title": "Zerodha Varsity - Trading Systems", "url": "https://zerodha.com/varsity/module/trading-systems/", "type": "course"},
            {"title": "Investopedia Stock Simulator", "url": "https://www.investopedia.com/simulator/", "type": "tool"},
            {"title": "NSE - Courses on Derivatives", "url": "https://www.nseindia.com/learn/content/nism-nse-certifications", "type": "certification"},
        ]
    }
}


# =====================================
# API ENDPOINTS
# =====================================

@router.get("/modules")
async def get_learning_modules():
    """Get all learning modules overview."""
    modules = []
    for key, module in LEARNING_MODULES.items():
        total_lessons = sum(len(ch["lessons"]) for ch in module["chapters"])
        total_duration = sum(ch["duration"] for ch in module["chapters"])
        
        modules.append({
            "id": module["id"],
            "title": module["title"],
            "subtitle": module["subtitle"],
            "description": module["description"],
            "icon": module["icon"],
            "color": module["color"],
            "source": module["source"],
            "source_url": module["source_url"],
            "chapters_count": len(module["chapters"]),
            "lessons_count": total_lessons,
            "total_duration": total_duration,
        })
    
    return {"modules": modules}


@router.get("/modules/{module_id}")
async def get_module_detail(module_id: str):
    """Get detailed module with all chapters and lessons."""
    if module_id not in LEARNING_MODULES:
        return {"error": "Module not found"}, 404
    
    module = LEARNING_MODULES[module_id]
    
    chapters = []
    for chapter in module["chapters"]:
        chapters.append({
            "id": chapter["id"],
            "title": chapter["title"],
            "duration": chapter["duration"],
            "lessons": [
                {
                    "id": lesson["id"],
                    "title": lesson["title"],
                    "has_quiz": bool(lesson.get("quiz")),
                }
                for lesson in chapter["lessons"]
            ]
        })
    
    return {
        **{k: v for k, v in module.items() if k != "chapters"},
        "chapters": chapters,
    }


@router.get("/modules/{module_id}/chapters/{chapter_id}/lessons/{lesson_id}")
async def get_lesson_content(module_id: str, chapter_id: str, lesson_id: str):
    """Get full lesson content with quiz."""
    if module_id not in LEARNING_MODULES:
        return {"error": "Module not found"}, 404
    
    module = LEARNING_MODULES[module_id]
    
    for chapter in module["chapters"]:
        if chapter["id"] == chapter_id:
            for lesson in chapter["lessons"]:
                if lesson["id"] == lesson_id:
                    return {
                        "module_id": module_id,
                        "module_title": module["title"],
                        "chapter_id": chapter_id,
                        "chapter_title": chapter["title"],
                        "lesson": lesson,
                    }
    
    return {"error": "Lesson not found"}, 404


@router.get("/resources")
async def get_external_resources():
    """Get all external learning resources."""
    all_resources = {
        "primary_sources": [
            {
                "name": "Zerodha Varsity",
                "url": "https://zerodha.com/varsity/",
                "description": "Complete stock market education covering basics to advanced trading. Best free resource for Indian markets.",
                "type": "course_platform",
                "recommended_for": ["beginners", "intermediate"],
            },
            {
                "name": "StockCharts ChartSchool",
                "url": "https://chartschool.stockcharts.com/",
                "description": "Comprehensive technical analysis education with detailed chart pattern guides.",
                "type": "course_platform",
                "recommended_for": ["technical_analysis"],
            },
            {
                "name": "Investopedia Simulator",
                "url": "https://www.investopedia.com/simulator/",
                "description": "Practice trading with virtual money. Perfect for beginners to learn without risk.",
                "type": "simulator",
                "recommended_for": ["beginners", "practice"],
            },
            {
                "name": "NSE India Learn",
                "url": "https://www.nseindia.com/learn",
                "description": "Official courses from National Stock Exchange on derivatives, technical analysis, and certifications.",
                "type": "certification",
                "recommended_for": ["advanced", "certification"],
            },
        ],
        "tools": [
            {"name": "Screener.in", "url": "https://www.screener.in/", "purpose": "Stock screening & fundamental analysis"},
            {"name": "TradingView", "url": "https://www.tradingview.com/", "purpose": "Advanced charting"},
            {"name": "Tickertape", "url": "https://www.tickertape.in/", "purpose": "Stock research"},
            {"name": "Trendlyne", "url": "https://trendlyne.com/", "purpose": "Stock alerts & screening"},
        ],
        "certifications": [
            {"name": "NISM Series VIII - Equity Derivatives", "provider": "NISM", "url": "https://www.nism.ac.in/"},
            {"name": "NSE Academy - Technical Analysis", "provider": "NSE", "url": "https://www.nseindia.com/learn"},
            {"name": "CFA (Chartered Financial Analyst)", "provider": "CFA Institute", "url": "https://www.cfainstitute.org/"},
        ]
    }
    
    return all_resources


@router.post("/quiz/submit")
async def submit_quiz_answer(
    module_id: str,
    lesson_id: str,
    question_index: int,
    answer: int
):
    """Submit a quiz answer and get feedback."""
    if module_id not in LEARNING_MODULES:
        return {"error": "Module not found"}
    
    module = LEARNING_MODULES[module_id]
    
    for chapter in module["chapters"]:
        for lesson in chapter["lessons"]:
            if lesson["id"] == lesson_id:
                quiz = lesson.get("quiz", [])
                if question_index < len(quiz):
                    question = quiz[question_index]
                    is_correct = answer == question["correct"]
                    
                    return {
                        "is_correct": is_correct,
                        "correct_answer": question["correct"],
                        "explanation": question["explanation"],
                    }
    
    return {"error": "Quiz not found"}

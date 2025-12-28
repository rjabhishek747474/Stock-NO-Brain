import { useParams, Link } from 'react-router-dom'
import { useQuery } from '@tanstack/react-query'
import {
    TrendingUp,
    TrendingDown,
    ArrowLeft,
    DollarSign,
    BarChart3,
    FileText
} from 'lucide-react'
import { marketApi, researchApi } from '../services/api'
import { StockChart } from '../components/StockChart'

export function StockDetail() {
    const { symbol } = useParams<{ symbol: string }>()
    const isIndian = symbol?.includes('.NS') || symbol?.includes('.BO')
    const currencySymbol = isIndian ? '₹' : '$'

    const { data: stock, isLoading } = useQuery({
        queryKey: ['stock', symbol],
        queryFn: () => marketApi.getStock(symbol!).then((res) => res.data),
        enabled: !!symbol,
    })

    const { data: quote } = useQuery({
        queryKey: ['quote', symbol],
        queryFn: () => marketApi.getQuote(symbol!).then((res) => res.data),
        enabled: !!symbol,
    })

    const { data: fundamentals } = useQuery({
        queryKey: ['fundamentals', symbol],
        queryFn: () => marketApi.getFundamentals(symbol!).then((res) => res.data),
        enabled: !!symbol,
    })

    const { data: score } = useQuery({
        queryKey: ['score', symbol],
        queryFn: () => researchApi.getScore(symbol!).then((res) => res.data),
        enabled: !!symbol,
    })

    // Price data is now handled by StockChart component

    if (isLoading) {
        return (
            <div className="max-w-7xl mx-auto px-4 py-8">
                <div className="animate-pulse space-y-6">
                    <div className="h-8 bg-dark-700 rounded w-48" />
                    <div className="h-64 bg-dark-700 rounded-2xl" />
                </div>
            </div>
        )
    }

    const isPositive = (quote?.change_percent || 0) >= 0

    // Format large numbers (for Indian stocks in Crores/Lakhs)
    const formatMarketCap = (value: number) => {
        if (!value) return '—'
        if (isIndian) {
            if (value >= 1e12) return `₹${(value / 1e12).toFixed(2)}L Cr`
            if (value >= 1e7) return `₹${(value / 1e7).toFixed(2)} Cr`
            return `₹${value.toLocaleString('en-IN')}`
        }
        if (value >= 1e12) return `$${(value / 1e12).toFixed(2)}T`
        if (value >= 1e9) return `$${(value / 1e9).toFixed(2)}B`
        return `$${(value / 1e6).toFixed(2)}M`
    }

    return (
        <div className="max-w-7xl mx-auto px-4 py-8 animate-fade-in">
            {/* Back Button */}
            <Link
                to="/screener"
                className="inline-flex items-center space-x-2 text-dark-400 hover:text-white mb-6 transition-colors"
            >
                <ArrowLeft className="w-5 h-5" />
                <span>Back to Screener</span>
            </Link>

            {/* Header */}
            <div className="glass-card mb-6">
                <div className="flex flex-col lg:flex-row lg:items-start lg:justify-between gap-6">
                    <div>
                        <div className="flex items-center space-x-4 mb-2">
                            <h1 className="text-3xl font-bold text-white">{symbol?.toUpperCase()}</h1>
                            {symbol?.includes('.NS') && (
                                <span className="px-2 py-1 text-xs bg-orange-500/20 text-orange-400 rounded-lg">NSE</span>
                            )}
                            {score && (
                                <div className={`px-3 py-1 rounded-full text-sm font-medium ${score.overall_score >= 60 ? 'bg-green-500/20 text-green-400' :
                                    score.overall_score >= 40 ? 'bg-yellow-500/20 text-yellow-400' :
                                        'bg-red-500/20 text-red-400'
                                    }`}>
                                    Score: {score.overall_score}
                                </div>
                            )}
                        </div>
                        <p className="text-dark-400 text-lg">{stock?.name}</p>
                        <p className="text-dark-500">{stock?.sector} • {stock?.industry}</p>
                    </div>

                    <div className="text-right">
                        <div className="text-4xl font-bold text-white mb-2">
                            {symbol?.includes('.NS') ? '₹' : '$'}{quote?.price?.toFixed(2) || '—'}
                        </div>
                        <div className={`flex items-center justify-end space-x-2 ${isPositive ? 'text-green-400' : 'text-red-400'
                            }`}>
                            {isPositive ? (
                                <TrendingUp className="w-5 h-5" />
                            ) : (
                                <TrendingDown className="w-5 h-5" />
                            )}
                            <span className="font-semibold">
                                {isPositive ? '+' : ''}{quote?.change?.toFixed(2)} ({quote?.change_percent?.toFixed(2)}%)
                            </span>
                        </div>
                    </div>
                </div>

                {/* Quick Actions */}
                <div className="flex flex-wrap gap-4 mt-6 pt-6 border-t border-dark-700">
                    <Link
                        to={`/trading?symbol=${symbol}`}
                        className="btn-primary flex items-center space-x-2"
                    >
                        <DollarSign className="w-5 h-5" />
                        <span>Paper Trade</span>
                    </Link>
                    <Link
                        to={`/thesis?symbol=${symbol}`}
                        className="btn-secondary flex items-center space-x-2"
                    >
                        <FileText className="w-5 h-5" />
                        <span>Create Thesis</span>
                    </Link>
                </div>
            </div>

            {/* Content Grid */}
            <div className="grid lg:grid-cols-3 gap-6">
                {/* Main Content */}
                <div className="lg:col-span-2 space-y-6">
                    {/* Price Chart */}
                    <div className="glass-card">
                        <StockChart symbol={symbol!} isIndian={isIndian} />
                    </div>

                    {/* Quick Stats - Google Finance Style */}
                    <div className="glass-card">
                        <div className="grid grid-cols-3 md:grid-cols-6 gap-4">
                            <div>
                                <p className="text-dark-500 text-xs mb-1">Open</p>
                                <p className="text-white font-medium">{currencySymbol}{quote?.open?.toFixed(2) || '—'}</p>
                            </div>
                            <div>
                                <p className="text-dark-500 text-xs mb-1">High</p>
                                <p className="text-white font-medium">{currencySymbol}{quote?.high?.toFixed(2) || '—'}</p>
                            </div>
                            <div>
                                <p className="text-dark-500 text-xs mb-1">Low</p>
                                <p className="text-white font-medium">{currencySymbol}{quote?.low?.toFixed(2) || '—'}</p>
                            </div>
                            <div>
                                <p className="text-dark-500 text-xs mb-1">Mkt cap</p>
                                <p className="text-white font-medium">{formatMarketCap(fundamentals?.market_cap)}</p>
                            </div>
                            <div>
                                <p className="text-dark-500 text-xs mb-1">P/E ratio</p>
                                <p className="text-white font-medium">{fundamentals?.pe_ratio?.toFixed(2) || '—'}</p>
                            </div>
                            <div>
                                <p className="text-dark-500 text-xs mb-1">Div yield</p>
                                <p className="text-white font-medium">{fundamentals?.dividend_yield ? `${(fundamentals.dividend_yield * 100).toFixed(2)}%` : '—'}</p>
                            </div>
                            <div>
                                <p className="text-dark-500 text-xs mb-1">52-wk high</p>
                                <p className="text-white font-medium">{currencySymbol}{quote?.fifty_two_week_high?.toFixed(2) || '—'}</p>
                            </div>
                            <div>
                                <p className="text-dark-500 text-xs mb-1">52-wk low</p>
                                <p className="text-white font-medium">{currencySymbol}{quote?.fifty_two_week_low?.toFixed(2) || '—'}</p>
                            </div>
                            <div>
                                <p className="text-dark-500 text-xs mb-1">Prev close</p>
                                <p className="text-white font-medium">{currencySymbol}{quote?.previous_close?.toFixed(2) || '—'}</p>
                            </div>
                        </div>
                    </div>

                    {/* About */}
                    <div className="glass-card">
                        <h2 className="text-xl font-semibold text-white mb-4">About</h2>
                        <p className="text-dark-300 leading-relaxed">
                            {stock?.description || 'No description available.'}
                        </p>
                    </div>

                    {/* Key Stats */}
                    <div className="glass-card">
                        <h2 className="text-xl font-semibold text-white mb-4">Key Statistics</h2>
                        <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
                            {[
                                { label: 'Market Cap', value: formatMarketCap(fundamentals?.market_cap) },
                                { label: 'P/E Ratio', value: fundamentals?.pe_ratio?.toFixed(2) || '—' },
                                { label: 'EPS', value: fundamentals?.eps ? `${currencySymbol}${fundamentals.eps.toFixed(2)}` : '—' },
                                { label: 'Dividend Yield', value: fundamentals?.dividend_yield ? `${(fundamentals.dividend_yield * 100).toFixed(2)}%` : '—' },
                                { label: 'ROE', value: fundamentals?.roe ? `${(fundamentals.roe * 100).toFixed(2)}%` : '—' },
                                { label: 'Debt/Equity', value: fundamentals?.debt_to_equity?.toFixed(2) || '—' },
                                { label: '52W High', value: quote?.fifty_two_week_high ? `${currencySymbol}${quote.fifty_two_week_high.toFixed(2)}` : '—' },
                                { label: '52W Low', value: quote?.fifty_two_week_low ? `${currencySymbol}${quote.fifty_two_week_low.toFixed(2)}` : '—' },
                            ].map((stat, index) => (
                                <div key={index} className="p-4 bg-dark-800 rounded-xl">
                                    <p className="text-dark-500 text-sm mb-1">{stat.label}</p>
                                    <p className="text-white font-semibold">{stat.value}</p>
                                </div>
                            ))}
                        </div>
                    </div>
                </div>

                {/* Sidebar */}
                <div className="space-y-6">
                    {/* Score Card */}
                    {score && (
                        <div className="glass-card">
                            <div className="flex items-center space-x-2 mb-4">
                                <BarChart3 className="w-5 h-5 text-primary-400" />
                                <h2 className="text-xl font-semibold text-white">Score Analysis</h2>
                            </div>

                            <div className="text-center mb-6">
                                <div className="text-5xl font-bold text-white mb-2">{score.overall_score}</div>
                                <div className={`inline-block px-3 py-1 rounded-full text-sm font-medium ${score.rating === 'Strong Buy' || score.rating === 'Buy' ? 'bg-green-500/20 text-green-400' :
                                    score.rating === 'Hold' ? 'bg-yellow-500/20 text-yellow-400' :
                                        'bg-red-500/20 text-red-400'
                                    }`}>
                                    {score.rating}
                                </div>
                            </div>

                            <div className="space-y-3">
                                {Object.entries(score.category_scores || {}).map(([category, value]) => (
                                    <div key={category}>
                                        <div className="flex justify-between text-sm mb-1">
                                            <span className="text-dark-400 capitalize">{category.replace('_', ' ')}</span>
                                            <span className="text-white">{value as number}</span>
                                        </div>
                                        <div className="h-2 bg-dark-700 rounded-full overflow-hidden">
                                            <div
                                                className="h-full bg-gradient-to-r from-primary-500 to-accent-500 rounded-full"
                                                style={{ width: `${value as number}%` }}
                                            />
                                        </div>
                                    </div>
                                ))}
                            </div>
                        </div>
                    )}

                    {/* Quick Info */}
                    <div className="glass-card">
                        <h2 className="text-lg font-semibold text-white mb-4">Quick Info</h2>
                        <div className="space-y-3">
                            <div className="flex justify-between">
                                <span className="text-dark-400">Volume</span>
                                <span className="text-white">{quote?.volume?.toLocaleString() || '—'}</span>
                            </div>
                            <div className="flex justify-between">
                                <span className="text-dark-400">Avg Volume</span>
                                <span className="text-white">{quote?.avg_volume?.toLocaleString() || '—'}</span>
                            </div>
                            <div className="flex justify-between">
                                <span className="text-dark-400">Open</span>
                                <span className="text-white">{currencySymbol}{quote?.open?.toFixed(2) || '—'}</span>
                            </div>
                            <div className="flex justify-between">
                                <span className="text-dark-400">Previous Close</span>
                                <span className="text-white">{currencySymbol}{quote?.previous_close?.toFixed(2) || '—'}</span>
                            </div>
                        </div>
                    </div>
                </div>
            </div>
        </div>
    )
}

import { useState } from 'react'
import { useQuery } from '@tanstack/react-query'
import { Link } from 'react-router-dom'
import { Search, TrendingUp, TrendingDown, Filter, Star, Globe } from 'lucide-react'
import { researchApi, marketApi } from '../services/api'

export function Screener() {
    const [searchQuery, setSearchQuery] = useState('')
    const [activeScreener, setActiveScreener] = useState<string | null>(null)
    const [market, setMarket] = useState<'india' | 'us' | undefined>(undefined)

    const { data: screeners } = useQuery({
        queryKey: ['screeners'],
        queryFn: () => researchApi.getScreeners().then((res) => res.data),
    })

    const { data: trending } = useQuery({
        queryKey: ['trending'],
        queryFn: () => marketApi.getTrending().then((res) => res.data),
    })

    const { data: searchResults, isLoading: searching } = useQuery({
        queryKey: ['search', searchQuery, market],
        queryFn: () => marketApi.search(searchQuery, market).then((res) => res.data),
        enabled: searchQuery.length >= 2,
    })

    const { data: screenerResults } = useQuery({
        queryKey: ['screener', activeScreener],
        queryFn: () => researchApi.runScreener(activeScreener!).then((res) => res.data),
        enabled: !!activeScreener,
    })

    return (
        <div className="max-w-7xl mx-auto px-4 py-8 animate-fade-in">
            {/* Header */}
            <div className="mb-8">
                <h1 className="text-3xl font-bold text-white mb-2">Stock Screener</h1>
                <p className="text-dark-400">Find stocks that match your investment criteria</p>
            </div>

            {/* Search */}
            <div className="glass-card mb-8">
                {/* Market Filter */}
                <div className="flex items-center gap-2 mb-4">
                    <Globe className="w-5 h-5 text-primary-400" />
                    <span className="text-dark-400 text-sm">Market:</span>
                    <button
                        onClick={() => setMarket(undefined)}
                        className={`px-3 py-1 rounded-lg text-sm transition-colors ${market === undefined ? 'bg-primary-500 text-white' : 'bg-dark-700 text-dark-400 hover:bg-dark-600'
                            }`}
                    >
                        All
                    </button>
                    <button
                        onClick={() => setMarket('india')}
                        className={`px-3 py-1 rounded-lg text-sm transition-colors ${market === 'india' ? 'bg-orange-500 text-white' : 'bg-dark-700 text-dark-400 hover:bg-dark-600'
                            }`}
                    >
                        🇮🇳 India
                    </button>
                    <button
                        onClick={() => setMarket('us')}
                        className={`px-3 py-1 rounded-lg text-sm transition-colors ${market === 'us' ? 'bg-blue-500 text-white' : 'bg-dark-700 text-dark-400 hover:bg-dark-600'
                            }`}
                    >
                        🇺🇸 US
                    </button>
                </div>

                <div className="relative">
                    <Search className="absolute left-4 top-1/2 -translate-y-1/2 w-5 h-5 text-dark-500" />
                    <input
                        type="text"
                        value={searchQuery}
                        onChange={(e) => setSearchQuery(e.target.value)}
                        placeholder={market === 'india' ? "Search Indian stocks (e.g., RELIANCE, TCS, INFY)..." : "Search stocks by name or symbol..."}
                        className="input-field pl-12 text-lg"
                    />
                </div>

                {/* Search Results */}
                {searchQuery.length >= 2 && (
                    <div className="mt-4 border-t border-dark-700 pt-4">
                        {searching ? (
                            <p className="text-dark-400">Searching...</p>
                        ) : searchResults?.results?.length ? (
                            <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-4">
                                {searchResults.results.slice(0, 6).map((stock: Record<string, unknown>) => (
                                    <Link
                                        key={(stock.yahoo_symbol || stock.symbol) as string}
                                        to={`/stock/${stock.yahoo_symbol || stock.symbol}`}
                                        className="flex items-center justify-between p-4 bg-dark-800 rounded-xl hover:bg-dark-700 transition-colors"
                                    >
                                        <div>
                                            <div className="flex items-center gap-2">
                                                <p className="font-semibold text-white">{stock.symbol as string}</p>
                                                {stock.market === 'india' && (
                                                    <span className="px-1.5 py-0.5 text-xs bg-orange-500/20 text-orange-400 rounded">NSE</span>
                                                )}
                                            </div>
                                            <p className="text-sm text-dark-400 truncate max-w-[200px]">{stock.name as string}</p>
                                        </div>
                                        <TrendingUp className="w-5 h-5 text-primary-400" />
                                    </Link>
                                ))}
                            </div>
                        ) : (
                            <p className="text-dark-400">No results found</p>
                        )}
                    </div>
                )}
            </div>

            {/* Prebuilt Screeners */}
            <div className="mb-8">
                <div className="flex items-center space-x-2 mb-4">
                    <Filter className="w-5 h-5 text-primary-400" />
                    <h2 className="text-xl font-semibold text-white">Quick Screeners</h2>
                </div>
                <div className="grid md:grid-cols-2 lg:grid-cols-4 gap-4">
                    {screeners?.screeners?.map((screener: Record<string, unknown>) => (
                        <button
                            key={screener.id as string}
                            onClick={() => setActiveScreener(screener.id as string)}
                            className={`glass-card text-left transition-all ${activeScreener === screener.id
                                ? 'ring-2 ring-primary-500 bg-primary-500/10'
                                : 'card-hover'
                                }`}
                        >
                            <h3 className="font-semibold text-white mb-1">{screener.name as string}</h3>
                            <p className="text-sm text-dark-400">{screener.description as string}</p>
                        </button>
                    ))}
                </div>
            </div>

            {/* Screener Results */}
            {activeScreener && screenerResults && (
                <div className="glass-card mb-8">
                    <h2 className="text-xl font-semibold text-white mb-4">
                        {screenerResults.name} Results
                    </h2>
                    <div className="grid md:grid-cols-2 lg:grid-cols-5 gap-4">
                        {screenerResults.stocks?.map((symbol: string) => (
                            <Link
                                key={symbol}
                                to={`/stock/${symbol}`}
                                className="flex items-center justify-between p-4 bg-dark-800 rounded-xl hover:bg-dark-700 transition-colors"
                            >
                                <span className="font-semibold text-white">{symbol}</span>
                                <TrendingUp className="w-5 h-5 text-green-400" />
                            </Link>
                        ))}
                    </div>
                </div>
            )}

            {/* Trending Stocks */}
            <div>
                <div className="flex items-center space-x-2 mb-4">
                    <Star className="w-5 h-5 text-yellow-400" />
                    <h2 className="text-xl font-semibold text-white">Trending Stocks</h2>
                </div>
                <div className="grid md:grid-cols-2 lg:grid-cols-4 gap-4">
                    {trending?.stocks?.map((stock: Record<string, unknown>) => (
                        <Link
                            key={stock.symbol as string}
                            to={`/stock/${stock.symbol}`}
                            className="glass-card card-hover"
                        >
                            <div className="flex items-center justify-between mb-2">
                                <span className="font-bold text-white text-lg">{stock.symbol as string}</span>
                                {(stock.change_percent as number) >= 0 ? (
                                    <TrendingUp className="w-5 h-5 text-green-400" />
                                ) : (
                                    <TrendingDown className="w-5 h-5 text-red-400" />
                                )}
                            </div>
                            <p className="text-sm text-dark-400 truncate mb-2">{stock.name as string}</p>
                            <div className="flex items-center justify-between">
                                <span className="text-white font-semibold">${(stock.price as number)?.toFixed(2)}</span>
                                <span className={`text-sm font-medium ${(stock.change_percent as number) >= 0 ? 'text-green-400' : 'text-red-400'
                                    }`}>
                                    {(stock.change_percent as number) >= 0 ? '+' : ''}{(stock.change_percent as number)?.toFixed(2)}%
                                </span>
                            </div>
                        </Link>
                    ))}
                </div>
            </div>
        </div>
    )
}

import { useState, useEffect, useRef } from 'react'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { useSearchParams } from 'react-router-dom'
import { DollarSign, TrendingUp, TrendingDown, ShoppingCart, AlertCircle, Loader2, Search } from 'lucide-react'
import { tradingApi, marketApi } from '../services/api'

export function Trading() {
    const [searchParams] = useSearchParams()
    const [symbol, setSymbol] = useState('')
    const [symbolSearch, setSymbolSearch] = useState('')
    const [searchResults, setSearchResults] = useState<Array<{ symbol: string; name: string; exchange?: string; yahoo_symbol?: string }>>([]);
    const [showDropdown, setShowDropdown] = useState(false)
    const [quantity, setQuantity] = useState('')
    const [side, setSide] = useState<'buy' | 'sell'>('buy')
    const [error, setError] = useState('')
    const [isCreatingAccount, setIsCreatingAccount] = useState(false)
    const [isSearching, setIsSearching] = useState(false)
    const searchRef = useRef<HTMLDivElement>(null)
    const queryClient = useQueryClient()

    // Auto-fill symbol from URL parameter (from screener or stock detail page)
    useEffect(() => {
        const urlSymbol = searchParams.get('symbol')
        if (urlSymbol) {
            setSymbol(urlSymbol.toUpperCase())
            setSymbolSearch(urlSymbol.toUpperCase())
        }
    }, [searchParams])

    // Close dropdown when clicking outside
    useEffect(() => {
        const handleClickOutside = (event: MouseEvent) => {
            if (searchRef.current && !searchRef.current.contains(event.target as Node)) {
                setShowDropdown(false)
            }
        }
        document.addEventListener('mousedown', handleClickOutside)
        return () => document.removeEventListener('mousedown', handleClickOutside)
    }, [])

    // Search for stocks by name or symbol
    useEffect(() => {
        const searchStocks = async () => {
            if (!symbolSearch || symbolSearch.length < 2) {
                setSearchResults([])
                return
            }

            setIsSearching(true)
            try {
                const response = await marketApi.searchStocks(symbolSearch)
                const results = response.data?.results || []
                setSearchResults(results.slice(0, 8))
                setShowDropdown(results.length > 0)
            } catch (e) {
                console.error('Search failed:', e)
                setSearchResults([])
            } finally {
                setIsSearching(false)
            }
        }

        const debounceTimeout = setTimeout(searchStocks, 300)
        return () => clearTimeout(debounceTimeout)
    }, [symbolSearch])

    const { data: account, isLoading: accountLoading, error: accountError } = useQuery({
        queryKey: ['account'],
        queryFn: () => tradingApi.getAccount().then((res) => res.data),
        retry: false,
    })

    // Auto-create account if it doesn't exist
    useEffect(() => {
        const createAccountIfNeeded = async () => {
            if (accountError && !isCreatingAccount) {
                const err = accountError as { response?: { status?: number } }
                if (err.response?.status === 404) {
                    setIsCreatingAccount(true)
                    try {
                        await tradingApi.createAccount()
                        queryClient.invalidateQueries({ queryKey: ['account'] })
                    } catch (e) {
                        setError('Failed to create trading account')
                    } finally {
                        setIsCreatingAccount(false)
                    }
                }
            }
        }
        createAccountIfNeeded()
    }, [accountError, isCreatingAccount, queryClient])

    const { data: positions } = useQuery({
        queryKey: ['positions'],
        queryFn: () => tradingApi.getPositions().then((res) => res.data),
        enabled: !!account,
        refetchInterval: 30000, // Refresh every 30 seconds
    })

    const { data: orders } = useQuery({
        queryKey: ['orders'],
        queryFn: () => tradingApi.getOrders().then((res) => res.data),
        enabled: !!account,
    })

    const placeOrder = useMutation({
        mutationFn: (data: { symbol: string; side: 'buy' | 'sell'; quantity: number }) =>
            tradingApi.placeOrder(data),
        onSuccess: () => {
            queryClient.invalidateQueries({ queryKey: ['account'] })
            queryClient.invalidateQueries({ queryKey: ['positions'] })
            queryClient.invalidateQueries({ queryKey: ['orders'] })
            setSymbol('')
            setSymbolSearch('')
            setQuantity('')
            setError('')
        },
        onError: (err: unknown) => {
            const error = err as { response?: { data?: { detail?: string } } }
            setError(error.response?.data?.detail || 'Order failed')
        },
    })

    const handleSymbolSelect = (stock: { symbol: string; name?: string; yahoo_symbol?: string }) => {
        // Use yahoo_symbol for trading (it includes .NS for Indian stocks)
        const tradingSymbol = stock.yahoo_symbol || stock.symbol
        setSymbol(tradingSymbol)
        setSymbolSearch(stock.name ? `${stock.symbol} - ${stock.name}` : stock.symbol)
        setShowDropdown(false)
    }

    const handleSubmit = (e: React.FormEvent) => {
        e.preventDefault()
        if (!symbol || !quantity) return
        placeOrder.mutate({
            symbol: symbol.toUpperCase(),
            side,
            quantity: parseFloat(quantity),
        })
    }

    const pnl = account ? account.total_value - account.initial_balance : 0
    const pnlPercent = account ? (pnl / account.initial_balance) * 100 : 0

    // Show loading while account is being created
    if (accountLoading || isCreatingAccount) {
        return (
            <div className="max-w-7xl mx-auto px-4 py-8 animate-fade-in">
                <div className="flex flex-col items-center justify-center min-h-[400px]">
                    <Loader2 className="w-12 h-12 text-primary-400 animate-spin mb-4" />
                    <p className="text-dark-400">
                        {isCreatingAccount ? 'Setting up your trading account...' : 'Loading account...'}
                    </p>
                </div>
            </div>
        )
    }

    return (
        <div className="max-w-7xl mx-auto px-4 py-8 animate-fade-in">
            {/* Header */}
            <div className="mb-8">
                <h1 className="text-3xl font-bold text-white mb-2">Paper Trading</h1>
                <p className="text-dark-400">Practice trading with $100,000 virtual money</p>
            </div>

            {/* Account Summary */}
            <div className="grid md:grid-cols-4 gap-4 mb-8">
                <div className="glass-card">
                    <p className="text-dark-400 text-sm mb-1">Cash Balance</p>
                    <p className="text-2xl font-bold text-white">
                        ${account?.cash_balance?.toLocaleString() || '100,000'}
                    </p>
                </div>
                <div className="glass-card">
                    <p className="text-dark-400 text-sm mb-1">Portfolio Value</p>
                    <p className="text-2xl font-bold text-white">
                        ${account?.total_value?.toLocaleString() || '100,000'}
                    </p>
                </div>
                <div className="glass-card">
                    <p className="text-dark-400 text-sm mb-1">Total P&L</p>
                    <p className={`text-2xl font-bold ${pnl >= 0 ? 'text-green-400' : 'text-red-400'}`}>
                        {pnl >= 0 ? '+' : ''}${pnl.toFixed(2)}
                    </p>
                </div>
                <div className="glass-card">
                    <p className="text-dark-400 text-sm mb-1">Return</p>
                    <p className={`text-2xl font-bold ${pnlPercent >= 0 ? 'text-green-400' : 'text-red-400'}`}>
                        {pnlPercent >= 0 ? '+' : ''}{pnlPercent.toFixed(2)}%
                    </p>
                </div>
            </div>

            <div className="grid lg:grid-cols-3 gap-6">
                {/* Order Form */}
                <div className="glass-card">
                    <div className="flex items-center space-x-2 mb-6">
                        <ShoppingCart className="w-5 h-5 text-primary-400" />
                        <h2 className="text-xl font-semibold text-white">Place Order</h2>
                    </div>

                    {error && (
                        <div className="flex items-center space-x-2 bg-red-500/10 text-red-400 px-4 py-3 rounded-xl mb-4">
                            <AlertCircle className="w-5 h-5" />
                            <span>{error}</span>
                        </div>
                    )}

                    <form onSubmit={handleSubmit} className="space-y-4">
                        <div ref={searchRef} className="relative">
                            <label className="block text-dark-300 text-sm font-medium mb-2">
                                Search Stock
                            </label>
                            <div className="relative">
                                <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 w-4 h-4 text-dark-400" />
                                <input
                                    type="text"
                                    value={symbolSearch}
                                    onChange={(e) => {
                                        setSymbolSearch(e.target.value.toUpperCase())
                                        setSymbol(e.target.value.toUpperCase().split(' ')[0])
                                        setShowDropdown(true)
                                    }}
                                    onFocus={() => symbolSearch.length >= 2 && setShowDropdown(true)}
                                    placeholder="Search by name or symbol (e.g., Apple, AAPL)"
                                    className="input-field pl-10"
                                    required
                                />
                                {isSearching && (
                                    <Loader2 className="absolute right-3 top-1/2 transform -translate-y-1/2 w-4 h-4 text-primary-400 animate-spin" />
                                )}
                            </div>

                            {/* Search Results Dropdown */}
                            {showDropdown && searchResults.length > 0 && (
                                <div className="absolute z-50 w-full mt-1 bg-dark-800 border border-dark-600 rounded-xl shadow-xl max-h-64 overflow-y-auto">
                                    {searchResults.map((stock) => (
                                        <button
                                            key={stock.symbol}
                                            type="button"
                                            onClick={() => handleSymbolSelect(stock)}
                                            className="w-full px-4 py-3 text-left hover:bg-dark-700 transition-colors border-b border-dark-700 last:border-0"
                                        >
                                            <div className="flex items-center justify-between">
                                                <div>
                                                    <p className="font-semibold text-white">{stock.symbol}</p>
                                                    <p className="text-sm text-dark-400 truncate">{stock.name}</p>
                                                </div>
                                                {stock.exchange && (
                                                    <span className="text-xs text-dark-500 bg-dark-600 px-2 py-1 rounded">
                                                        {stock.exchange}
                                                    </span>
                                                )}
                                            </div>
                                        </button>
                                    ))}
                                </div>
                            )}
                        </div>

                        {symbol && (
                            <div className="text-sm text-primary-400 bg-primary-500/10 px-3 py-2 rounded-lg">
                                Selected: <span className="font-semibold">{symbol}</span>
                            </div>
                        )}

                        <div>
                            <label className="block text-dark-300 text-sm font-medium mb-2">Quantity</label>
                            <input
                                type="number"
                                value={quantity}
                                onChange={(e) => setQuantity(e.target.value)}
                                placeholder="10"
                                className="input-field"
                                min="1"
                                required
                            />
                        </div>

                        <div>
                            <label className="block text-dark-300 text-sm font-medium mb-2">Side</label>
                            <div className="grid grid-cols-2 gap-2">
                                <button
                                    type="button"
                                    onClick={() => setSide('buy')}
                                    className={`py-3 rounded-xl font-semibold transition-all ${side === 'buy'
                                        ? 'bg-green-500 text-white'
                                        : 'bg-dark-800 text-dark-300 hover:bg-dark-700'
                                        }`}
                                >
                                    Buy
                                </button>
                                <button
                                    type="button"
                                    onClick={() => setSide('sell')}
                                    className={`py-3 rounded-xl font-semibold transition-all ${side === 'sell'
                                        ? 'bg-red-500 text-white'
                                        : 'bg-dark-800 text-dark-300 hover:bg-dark-700'
                                        }`}
                                >
                                    Sell
                                </button>
                            </div>
                        </div>

                        <button
                            type="submit"
                            disabled={placeOrder.isPending || !symbol}
                            className={`w-full py-3 rounded-xl font-semibold transition-all ${side === 'buy'
                                ? 'bg-green-500 hover:bg-green-600 text-white'
                                : 'bg-red-500 hover:bg-red-600 text-white'
                                } disabled:opacity-50`}
                        >
                            {placeOrder.isPending ? 'Placing Order...' : `${side === 'buy' ? 'Buy' : 'Sell'} ${symbol || 'Stock'}`}
                        </button>
                    </form>
                </div>

                {/* Positions */}
                <div className="lg:col-span-2">
                    <div className="glass-card">
                        <h2 className="text-xl font-semibold text-white mb-4">Positions</h2>
                        {positions?.positions?.length ? (
                            <div className="overflow-x-auto">
                                <table className="w-full">
                                    <thead>
                                        <tr className="text-dark-400 text-sm">
                                            <th className="text-left pb-4">Symbol</th>
                                            <th className="text-right pb-4">Qty</th>
                                            <th className="text-right pb-4">Avg Cost</th>
                                            <th className="text-right pb-4">Current</th>
                                            <th className="text-right pb-4">P&L</th>
                                        </tr>
                                    </thead>
                                    <tbody className="divide-y divide-dark-700">
                                        {positions.positions.map((pos: Record<string, unknown>) => {
                                            const positionPnl = pos.unrealized_pnl as number
                                            return (
                                                <tr key={pos.symbol as string}>
                                                    <td className="py-4 font-semibold text-white">{pos.symbol as string}</td>
                                                    <td className="py-4 text-right text-dark-300">{pos.quantity as number}</td>
                                                    <td className="py-4 text-right text-dark-300">${(pos.average_cost as number)?.toFixed(2)}</td>
                                                    <td className="py-4 text-right text-white">${(pos.current_price as number)?.toFixed(2)}</td>
                                                    <td className={`py-4 text-right font-semibold ${positionPnl >= 0 ? 'text-green-400' : 'text-red-400'}`}>
                                                        {positionPnl >= 0 ? '+' : ''}${positionPnl?.toFixed(2)}
                                                    </td>
                                                </tr>
                                            )
                                        })}
                                    </tbody>
                                </table>
                            </div>
                        ) : (
                            <div className="text-center py-8 text-dark-400">
                                <DollarSign className="w-12 h-12 mx-auto mb-4 opacity-50" />
                                <p>No positions yet. Place your first trade!</p>
                            </div>
                        )}
                    </div>

                    {/* Recent Orders */}
                    <div className="glass-card mt-6">
                        <h2 className="text-xl font-semibold text-white mb-4">Recent Orders</h2>
                        {orders?.orders?.length ? (
                            <div className="space-y-2">
                                {orders.orders.slice(0, 5).map((order: Record<string, unknown>) => (
                                    <div
                                        key={order.id as string}
                                        className="flex items-center justify-between p-4 bg-dark-800 rounded-xl"
                                    >
                                        <div className="flex items-center space-x-3">
                                            {(order.side as string) === 'buy' ? (
                                                <TrendingUp className="w-5 h-5 text-green-400" />
                                            ) : (
                                                <TrendingDown className="w-5 h-5 text-red-400" />
                                            )}
                                            <div>
                                                <p className="font-semibold text-white">
                                                    {(order.side as string)?.toUpperCase()} {order.quantity as number} {order.symbol as string}
                                                </p>
                                                <p className="text-sm text-dark-400">
                                                    @ ${(order.filled_price as number)?.toFixed(2)}
                                                </p>
                                            </div>
                                        </div>
                                        <span className={`px-2 py-1 rounded text-xs font-medium ${order.status === 'filled' ? 'bg-green-500/20 text-green-400' :
                                            order.status === 'cancelled' ? 'bg-red-500/20 text-red-400' :
                                                'bg-yellow-500/20 text-yellow-400'
                                            }`}>
                                            {(order.status as string)?.toUpperCase()}
                                        </span>
                                    </div>
                                ))}
                            </div>
                        ) : (
                            <p className="text-dark-400 text-center py-4">No orders yet</p>
                        )}
                    </div>
                </div>
            </div>
        </div>
    )
}


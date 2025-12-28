import { useState } from 'react'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { Link } from 'react-router-dom'
import { Eye, Plus, Trash2, Star } from 'lucide-react'
import { api } from '../services/api'

// Add watchlist API endpoints
const watchlistApi = {
    getAll: () => api.get('/users/watchlists').then(r => r.data),
    create: (data: { name: string; description?: string }) =>
        api.post('/users/watchlists', data).then(r => r.data),
    addStock: (id: string, symbol: string) =>
        api.post(`/users/watchlists/${id}/stocks`, { symbol }).then(r => r.data),
    removeStock: (id: string, symbol: string) =>
        api.delete(`/users/watchlists/${id}/stocks/${symbol}`).then(r => r.data),
    delete: (id: string) =>
        api.delete(`/users/watchlists/${id}`).then(r => r.data),
}

export function Watchlist() {
    const [newName, setNewName] = useState('')
    const [newSymbol, setNewSymbol] = useState('')
    const [activeWatchlist, setActiveWatchlist] = useState<string | null>(null)
    const [creating, setCreating] = useState(false)
    const queryClient = useQueryClient()

    const { data, isLoading } = useQuery({
        queryKey: ['watchlists'],
        queryFn: watchlistApi.getAll,
    })

    const createWatchlist = useMutation({
        mutationFn: (name: string) => watchlistApi.create({ name }),
        onSuccess: () => {
            queryClient.invalidateQueries({ queryKey: ['watchlists'] })
            setNewName('')
            setCreating(false)
        },
    })

    const addStock = useMutation({
        mutationFn: ({ id, symbol }: { id: string; symbol: string }) =>
            watchlistApi.addStock(id, symbol),
        onSuccess: () => {
            queryClient.invalidateQueries({ queryKey: ['watchlists'] })
            setNewSymbol('')
        },
    })

    const removeStock = useMutation({
        mutationFn: ({ id, symbol }: { id: string; symbol: string }) =>
            watchlistApi.removeStock(id, symbol),
        onSuccess: () => queryClient.invalidateQueries({ queryKey: ['watchlists'] }),
    })

    const deleteWatchlist = useMutation({
        mutationFn: (id: string) => watchlistApi.delete(id),
        onSuccess: () => {
            queryClient.invalidateQueries({ queryKey: ['watchlists'] })
            setActiveWatchlist(null)
        },
    })

    const handleCreateWatchlist = (e: React.FormEvent) => {
        e.preventDefault()
        if (newName.trim()) {
            createWatchlist.mutate(newName.trim())
        }
    }

    const handleAddStock = (e: React.FormEvent) => {
        e.preventDefault()
        if (newSymbol.trim() && activeWatchlist) {
            addStock.mutate({ id: activeWatchlist, symbol: newSymbol.trim().toUpperCase() })
        }
    }

    return (
        <div className="max-w-7xl mx-auto px-4 py-8 animate-fade-in">
            {/* Header */}
            <div className="flex items-center justify-between mb-8">
                <div>
                    <h1 className="text-3xl font-bold text-white mb-2">Watchlists</h1>
                    <p className="text-dark-400">Track your favorite stocks</p>
                </div>
                <button
                    onClick={() => setCreating(true)}
                    className="btn-primary flex items-center space-x-2"
                >
                    <Plus className="w-5 h-5" />
                    <span>New Watchlist</span>
                </button>
            </div>

            {/* Create Form */}
            {creating && (
                <div className="glass-card mb-6">
                    <form onSubmit={handleCreateWatchlist} className="flex gap-4">
                        <input
                            type="text"
                            value={newName}
                            onChange={(e) => setNewName(e.target.value)}
                            placeholder="Watchlist name..."
                            className="input-field flex-1"
                            autoFocus
                        />
                        <button type="submit" className="btn-primary">Create</button>
                        <button type="button" onClick={() => setCreating(false)} className="btn-secondary">Cancel</button>
                    </form>
                </div>
            )}

            <div className="grid lg:grid-cols-3 gap-6">
                {/* Watchlist Sidebar */}
                <div className="space-y-4">
                    {isLoading ? (
                        <div className="glass-card animate-pulse h-32" />
                    ) : data?.watchlists?.length ? (
                        data.watchlists.map((watchlist: Record<string, unknown>) => (
                            <button
                                key={watchlist.id as string}
                                onClick={() => setActiveWatchlist(watchlist.id as string)}
                                className={`w-full glass-card text-left transition-all ${activeWatchlist === watchlist.id
                                    ? 'ring-2 ring-primary-500 bg-primary-500/10'
                                    : 'hover:bg-dark-800'
                                    }`}
                            >
                                <div className="flex items-center justify-between">
                                    <div className="flex items-center space-x-3">
                                        <Star className={`w-5 h-5 ${activeWatchlist === watchlist.id ? 'text-primary-400' : 'text-dark-500'}`} />
                                        <div>
                                            <h3 className="font-semibold text-white">{watchlist.name as string}</h3>
                                            <p className="text-sm text-dark-400">
                                                {(watchlist.stocks as unknown[])?.length || 0} stocks
                                            </p>
                                        </div>
                                    </div>
                                </div>
                            </button>
                        ))
                    ) : (
                        <div className="glass-card text-center py-8">
                            <Star className="w-12 h-12 text-dark-600 mx-auto mb-4" />
                            <p className="text-dark-400">No watchlists yet</p>
                        </div>
                    )}
                </div>

                {/* Watchlist Details */}
                <div className="lg:col-span-2">
                    {activeWatchlist ? (
                        <div className="glass-card">
                            {data?.watchlists?.map((w: Record<string, unknown>) =>
                                w.id === activeWatchlist ? (
                                    <div key={w.id as string}>
                                        <div className="flex items-center justify-between mb-6">
                                            <h2 className="text-xl font-semibold text-white">{w.name as string}</h2>
                                            <button
                                                onClick={() => deleteWatchlist.mutate(activeWatchlist)}
                                                className="text-red-400 hover:text-red-300 p-2"
                                            >
                                                <Trash2 className="w-5 h-5" />
                                            </button>
                                        </div>

                                        {/* Add Stock Form */}
                                        <form onSubmit={handleAddStock} className="flex gap-4 mb-6">
                                            <input
                                                type="text"
                                                value={newSymbol}
                                                onChange={(e) => setNewSymbol(e.target.value.toUpperCase())}
                                                placeholder="Add stock symbol (e.g., AAPL)"
                                                className="input-field flex-1"
                                            />
                                            <button type="submit" className="btn-primary">Add</button>
                                        </form>

                                        {/* Stock List */}
                                        {(w.stocks as Array<Record<string, unknown>>)?.length ? (
                                            <div className="space-y-2">
                                                {(w.stocks as Array<Record<string, unknown>>).map((stock) => (
                                                    <div
                                                        key={stock.symbol as string}
                                                        className="flex items-center justify-between p-4 bg-dark-800 rounded-xl"
                                                    >
                                                        <Link
                                                            to={`/stock/${stock.symbol}`}
                                                            className="flex items-center space-x-4 flex-1"
                                                        >
                                                            <div className="w-10 h-10 bg-gradient-to-br from-primary-500 to-accent-500 rounded-xl flex items-center justify-center">
                                                                <span className="text-white font-bold text-sm">
                                                                    {(stock.symbol as string)?.charAt(0)}
                                                                </span>
                                                            </div>
                                                            <div>
                                                                <p className="font-semibold text-white">{stock.symbol as string}</p>
                                                                <p className="text-sm text-dark-400">Added {new Date(stock.added_at as string).toLocaleDateString()}</p>
                                                            </div>
                                                        </Link>
                                                        <button
                                                            onClick={() => removeStock.mutate({
                                                                id: activeWatchlist,
                                                                symbol: stock.symbol as string
                                                            })}
                                                            className="text-dark-500 hover:text-red-400 p-2"
                                                        >
                                                            <Trash2 className="w-4 h-4" />
                                                        </button>
                                                    </div>
                                                ))}
                                            </div>
                                        ) : (
                                            <p className="text-dark-400 text-center py-8">
                                                No stocks in this watchlist yet
                                            </p>
                                        )}
                                    </div>
                                ) : null
                            )}
                        </div>
                    ) : (
                        <div className="glass-card text-center py-16">
                            <Eye className="w-16 h-16 text-dark-600 mx-auto mb-4" />
                            <h3 className="text-xl font-semibold text-white mb-2">Select a Watchlist</h3>
                            <p className="text-dark-400">Choose a watchlist to view its stocks</p>
                        </div>
                    )}
                </div>
            </div>
        </div>
    )
}

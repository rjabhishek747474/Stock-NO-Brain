import { useState } from 'react'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { Link } from 'react-router-dom'
import { FileText, Plus, Target, AlertCircle, Trash2 } from 'lucide-react'
import { thesisApi } from '../services/api'

export function Thesis() {
    const [symbol, setSymbol] = useState('')
    const [creating, setCreating] = useState(false)
    const queryClient = useQueryClient()

    const { data: theses, isLoading } = useQuery({
        queryKey: ['theses'],
        queryFn: () => thesisApi.getTheses().then((res) => res.data),
    })

    const createThesis = useMutation({
        mutationFn: (data: { symbol: string; auto_generate?: boolean }) =>
            thesisApi.createThesis(data),
        onSuccess: () => {
            queryClient.invalidateQueries({ queryKey: ['theses'] })
            setSymbol('')
            setCreating(false)
        },
    })

    const handleCreate = (e: React.FormEvent) => {
        e.preventDefault()
        if (!symbol) return
        createThesis.mutate({ symbol: symbol.toUpperCase(), auto_generate: true })
    }

    return (
        <div className="max-w-7xl mx-auto px-4 py-8 animate-fade-in">
            {/* Header */}
            <div className="flex items-center justify-between mb-8">
                <div>
                    <h1 className="text-3xl font-bold text-white mb-2">Investment Thesis</h1>
                    <p className="text-dark-400">Build structured investment cases for your picks</p>
                </div>
                <button
                    onClick={() => setCreating(true)}
                    className="btn-primary flex items-center space-x-2"
                >
                    <Plus className="w-5 h-5" />
                    <span>New Thesis</span>
                </button>
            </div>

            {/* Create Thesis Modal/Form */}
            {creating && (
                <div className="glass-card mb-8">
                    <h2 className="text-xl font-semibold text-white mb-4">Create New Thesis</h2>
                    <form onSubmit={handleCreate} className="flex gap-4">
                        <input
                            type="text"
                            value={symbol}
                            onChange={(e) => setSymbol(e.target.value.toUpperCase())}
                            placeholder="Enter stock symbol (e.g., AAPL)"
                            className="input-field flex-1"
                            required
                        />
                        <button
                            type="submit"
                            disabled={createThesis.isPending}
                            className="btn-primary disabled:opacity-50"
                        >
                            {createThesis.isPending ? 'Creating...' : 'Create Thesis'}
                        </button>
                        <button
                            type="button"
                            onClick={() => setCreating(false)}
                            className="btn-secondary"
                        >
                            Cancel
                        </button>
                    </form>
                    <p className="text-dark-500 text-sm mt-2">
                        We'll auto-generate key information from market data
                    </p>
                </div>
            )}

            {/* Thesis List */}
            {isLoading ? (
                <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-6">
                    {[1, 2, 3].map((i) => (
                        <div key={i} className="glass-card animate-pulse">
                            <div className="h-6 bg-dark-700 rounded w-20 mb-4" />
                            <div className="h-4 bg-dark-700 rounded w-full mb-2" />
                            <div className="h-4 bg-dark-700 rounded w-3/4" />
                        </div>
                    ))}
                </div>
            ) : theses?.theses?.length ? (
                <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-6">
                    {theses.theses.map((thesis: Record<string, unknown>) => (
                        <div key={thesis.id as string} className="glass-card card-hover group">
                            <div className="flex items-center justify-between mb-4">
                                <div className="flex items-center space-x-3">
                                    <div className="w-12 h-12 bg-gradient-to-br from-primary-500 to-accent-500 rounded-xl flex items-center justify-center">
                                        <span className="text-white font-bold">{(thesis.symbol as string)?.charAt(0)}</span>
                                    </div>
                                    <div>
                                        <h3 className="text-lg font-semibold text-white">{thesis.symbol as string}</h3>
                                        <span className={`text-xs px-2 py-0.5 rounded ${thesis.status === 'active' ? 'bg-green-500/20 text-green-400' :
                                                thesis.status === 'draft' ? 'bg-yellow-500/20 text-yellow-400' :
                                                    'bg-dark-700 text-dark-400'
                                            }`}>
                                            {(thesis.status as string)?.toUpperCase()}
                                        </span>
                                    </div>
                                </div>
                                {thesis.research_score && (
                                    <div className={`text-2xl font-bold ${(thesis.research_score as number) >= 60 ? 'text-green-400' :
                                            (thesis.research_score as number) >= 40 ? 'text-yellow-400' :
                                                'text-red-400'
                                        }`}>
                                        {thesis.research_score as number}
                                    </div>
                                )}
                            </div>

                            <h4 className="text-white font-medium mb-2 line-clamp-2">
                                {thesis.title as string}
                            </h4>

                            <p className="text-dark-400 text-sm mb-4 line-clamp-2">
                                {(thesis.summary as string) || 'No summary yet. Click to add your investment thesis.'}
                            </p>

                            <div className="flex items-center justify-between pt-4 border-t border-dark-700">
                                <Link
                                    to={`/stock/${thesis.symbol}`}
                                    className="text-primary-400 text-sm hover:underline flex items-center space-x-1"
                                >
                                    <Target className="w-4 h-4" />
                                    <span>View Stock</span>
                                </Link>
                                <span className="text-dark-500 text-xs">
                                    Updated {new Date(thesis.updated_at as string).toLocaleDateString()}
                                </span>
                            </div>
                        </div>
                    ))}
                </div>
            ) : (
                <div className="glass-card text-center py-16">
                    <FileText className="w-16 h-16 text-dark-600 mx-auto mb-4" />
                    <h3 className="text-xl font-semibold text-white mb-2">No Theses Yet</h3>
                    <p className="text-dark-400 mb-6">
                        Create your first investment thesis to start building your investment case
                    </p>
                    <button
                        onClick={() => setCreating(true)}
                        className="btn-primary inline-flex items-center space-x-2"
                    >
                        <Plus className="w-5 h-5" />
                        <span>Create Your First Thesis</span>
                    </button>
                </div>
            )}

            {/* Tips Section */}
            <div className="glass-card mt-8">
                <div className="flex items-start space-x-3">
                    <AlertCircle className="w-5 h-5 text-primary-400 mt-0.5" />
                    <div>
                        <h3 className="font-semibold text-white mb-1">Pro Tip: Building a Strong Thesis</h3>
                        <p className="text-dark-400 text-sm">
                            A good investment thesis includes: company overview, investment rationale (why buy),
                            key risks (why not), valuation assessment, and potential catalysts.
                            Always define your entry, target, and stop-loss prices.
                        </p>
                    </div>
                </div>
            </div>
        </div>
    )
}

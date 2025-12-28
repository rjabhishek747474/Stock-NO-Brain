import { useQuery } from '@tanstack/react-query'
import {
    BarChart3,
    PieChart,
    TrendingUp,
    TrendingDown,
    Activity,
    Shield,
    Target
} from 'lucide-react'
import { api } from '../services/api'

const analyticsApi = {
    getSummary: () => api.get('/simulator/analytics/summary').then(r => r.data),
    getRisk: () => api.get('/simulator/analytics/risk').then(r => r.data),
    getDiversification: () => api.get('/simulator/analytics/diversification').then(r => r.data),
    getPerformance: (period: string) =>
        api.get(`/simulator/analytics/performance?period=${period}`).then(r => r.data),
    getComparison: (benchmark: string) =>
        api.get(`/simulator/analytics/comparison?benchmark=${benchmark}`).then(r => r.data),
}

export function Analytics() {
    const { data: summary } = useQuery({
        queryKey: ['analytics', 'summary'],
        queryFn: analyticsApi.getSummary,
    })

    const { data: risk } = useQuery({
        queryKey: ['analytics', 'risk'],
        queryFn: analyticsApi.getRisk,
    })

    const { data: diversification } = useQuery({
        queryKey: ['analytics', 'diversification'],
        queryFn: analyticsApi.getDiversification,
    })

    const { data: comparison } = useQuery({
        queryKey: ['analytics', 'comparison'],
        queryFn: () => analyticsApi.getComparison('SPY'),
    })

    return (
        <div className="max-w-7xl mx-auto px-4 py-8 animate-fade-in">
            {/* Header */}
            <div className="mb-8">
                <h1 className="text-3xl font-bold text-white mb-2">Portfolio Analytics</h1>
                <p className="text-dark-400">Deep dive into your portfolio performance</p>
            </div>

            {/* Summary Cards */}
            <div className="grid md:grid-cols-4 gap-4 mb-8">
                <div className="glass-card">
                    <p className="text-dark-400 text-sm mb-1">Total Value</p>
                    <p className="text-2xl font-bold text-white">
                        ${summary?.total_value?.toLocaleString() || '—'}
                    </p>
                </div>
                <div className="glass-card">
                    <p className="text-dark-400 text-sm mb-1">Total Return</p>
                    <p className={`text-2xl font-bold ${(summary?.total_return || 0) >= 0 ? 'text-green-400' : 'text-red-400'}`}>
                        {summary?.total_return >= 0 ? '+' : ''}${summary?.total_return?.toFixed(2) || '0'}
                    </p>
                </div>
                <div className="glass-card">
                    <p className="text-dark-400 text-sm mb-1">Return %</p>
                    <p className={`text-2xl font-bold ${(summary?.total_return_percent || 0) >= 0 ? 'text-green-400' : 'text-red-400'}`}>
                        {summary?.total_return_percent >= 0 ? '+' : ''}{summary?.total_return_percent?.toFixed(2) || '0'}%
                    </p>
                </div>
                <div className="glass-card">
                    <p className="text-dark-400 text-sm mb-1">Day Change</p>
                    <p className={`text-2xl font-bold ${(summary?.day_change || 0) >= 0 ? 'text-green-400' : 'text-red-400'}`}>
                        {summary?.day_change >= 0 ? '+' : ''}{summary?.day_change_percent?.toFixed(2) || '0'}%
                    </p>
                </div>
            </div>

            <div className="grid lg:grid-cols-2 gap-6">
                {/* Risk Metrics */}
                <div className="glass-card">
                    <div className="flex items-center space-x-2 mb-6">
                        <Shield className="w-5 h-5 text-blue-400" />
                        <h2 className="text-xl font-semibold text-white">Risk Metrics</h2>
                    </div>

                    <div className="grid grid-cols-2 gap-4">
                        <div className="p-4 bg-dark-800 rounded-xl">
                            <p className="text-dark-400 text-sm">Beta</p>
                            <p className="text-xl font-bold text-white">{risk?.portfolio_beta?.toFixed(2) || '—'}</p>
                        </div>
                        <div className="p-4 bg-dark-800 rounded-xl">
                            <p className="text-dark-400 text-sm">Sharpe Ratio</p>
                            <p className="text-xl font-bold text-white">{risk?.sharpe_ratio?.toFixed(2) || '—'}</p>
                        </div>
                        <div className="p-4 bg-dark-800 rounded-xl">
                            <p className="text-dark-400 text-sm">Max Drawdown</p>
                            <p className="text-xl font-bold text-red-400">-{risk?.max_drawdown?.toFixed(2) || '—'}%</p>
                        </div>
                        <div className="p-4 bg-dark-800 rounded-xl">
                            <p className="text-dark-400 text-sm">Volatility</p>
                            <p className="text-xl font-bold text-white">{risk?.volatility?.toFixed(2) || '—'}%</p>
                        </div>
                        <div className="p-4 bg-dark-800 rounded-xl col-span-2">
                            <p className="text-dark-400 text-sm">Value at Risk (95%)</p>
                            <p className="text-xl font-bold text-yellow-400">${risk?.var_95?.toLocaleString() || '—'}</p>
                            <p className="text-xs text-dark-500 mt-1">Max expected loss in a day (95% confidence)</p>
                        </div>
                    </div>
                </div>

                {/* Diversification */}
                <div className="glass-card">
                    <div className="flex items-center space-x-2 mb-6">
                        <PieChart className="w-5 h-5 text-purple-400" />
                        <h2 className="text-xl font-semibold text-white">Sector Allocation</h2>
                    </div>

                    {diversification?.sector_allocation && (
                        <div className="space-y-4">
                            {Object.entries(diversification.sector_allocation).map(([sector, percent]) => (
                                <div key={sector}>
                                    <div className="flex justify-between text-sm mb-1">
                                        <span className="text-dark-300">{sector}</span>
                                        <span className="text-white font-medium">{percent as number}%</span>
                                    </div>
                                    <div className="h-2 bg-dark-700 rounded-full overflow-hidden">
                                        <div
                                            className="h-full bg-gradient-to-r from-primary-500 to-accent-500 rounded-full"
                                            style={{ width: `${percent as number}%` }}
                                        />
                                    </div>
                                </div>
                            ))}
                        </div>
                    )}

                    <div className="mt-6 pt-6 border-t border-dark-700">
                        <p className="text-dark-400 text-sm">Concentration (Top 5)</p>
                        <p className="text-xl font-bold text-white">{diversification?.concentration_ratio || '—'}%</p>
                    </div>
                </div>

                {/* Benchmark Comparison */}
                <div className="glass-card lg:col-span-2">
                    <div className="flex items-center space-x-2 mb-6">
                        <Activity className="w-5 h-5 text-green-400" />
                        <h2 className="text-xl font-semibold text-white">vs S&P 500 (SPY)</h2>
                    </div>

                    <div className="grid md:grid-cols-4 gap-4">
                        <div className="p-4 bg-dark-800 rounded-xl text-center">
                            <p className="text-dark-400 text-sm mb-1">Your Portfolio</p>
                            <p className={`text-2xl font-bold ${(comparison?.portfolio_return || 0) >= 0 ? 'text-green-400' : 'text-red-400'}`}>
                                {comparison?.portfolio_return >= 0 ? '+' : ''}{comparison?.portfolio_return?.toFixed(2) || '0'}%
                            </p>
                        </div>
                        <div className="p-4 bg-dark-800 rounded-xl text-center">
                            <p className="text-dark-400 text-sm mb-1">S&P 500</p>
                            <p className={`text-2xl font-bold ${(comparison?.benchmark_return || 0) >= 0 ? 'text-green-400' : 'text-red-400'}`}>
                                {comparison?.benchmark_return >= 0 ? '+' : ''}{comparison?.benchmark_return?.toFixed(2) || '0'}%
                            </p>
                        </div>
                        <div className="p-4 bg-dark-800 rounded-xl text-center">
                            <p className="text-dark-400 text-sm mb-1">Alpha</p>
                            <p className={`text-2xl font-bold ${(comparison?.alpha || 0) >= 0 ? 'text-green-400' : 'text-red-400'}`}>
                                {comparison?.alpha >= 0 ? '+' : ''}{comparison?.alpha?.toFixed(2) || '0'}%
                            </p>
                        </div>
                        <div className="p-4 bg-dark-800 rounded-xl text-center">
                            <p className="text-dark-400 text-sm mb-1">Correlation</p>
                            <p className="text-2xl font-bold text-white">
                                {comparison?.correlation?.toFixed(3) || '—'}
                            </p>
                        </div>
                    </div>

                    {(comparison?.alpha || 0) > 0 ? (
                        <div className="flex items-center space-x-2 mt-4 p-3 bg-green-500/10 rounded-xl">
                            <TrendingUp className="w-5 h-5 text-green-400" />
                            <p className="text-green-400">You're outperforming the market! 🎉</p>
                        </div>
                    ) : comparison?.alpha !== undefined && (
                        <div className="flex items-center space-x-2 mt-4 p-3 bg-yellow-500/10 rounded-xl">
                            <TrendingDown className="w-5 h-5 text-yellow-400" />
                            <p className="text-yellow-400">Consider reviewing your strategy to beat the market</p>
                        </div>
                    )}
                </div>
            </div>
        </div>
    )
}
